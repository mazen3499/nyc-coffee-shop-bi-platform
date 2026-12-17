# Architecture, Data Model & Quality Audit

Technical reference for **NYC Coffee Shop Sales Analytics** covering Python statistical validation, SQL Server Kimball star-schema modeling, Power BI semantic and visual design, raw POS data quality findings, and automated test verification.

---

## 1. End-to-End Pipeline Architecture

| Stage | Artifact | Key Engineering Decisions |
| :--- | :--- | :--- |
| **1. Raw POS Dataset** | [Coffee Shop Sales.csv](../data/raw/Coffee%20Shop%20Sales.csv) | Original `149,116`-row (`12.71 MiB`) POS export from the [Coffee Shop Sales Dataset on Kaggle](https://www.kaggle.com/datasets/srisyra02/coffee-shop-sales-dataset) (published by Srimathy Sivanessan, `CC0: Public Domain`), tracked unaltered as the immutable source of truth. |
| **2. Python Statistical & Modeling Pipeline** | [Coffee_Shop_Sales_Analysis.ipynb](../notebooks/Coffee_Shop_Sales_Analysis.ipynb) & [coffee_theme.py](../notebooks/coffee_theme.py) | 7-stage, `17`-code-cell notebook (`38` total cells) + standalone HTML report ([Coffee_Shop_Sales_Report.html](Coffee_Shop_Sales_Report.html)) covering raw quality checks, trailing-space normalization, `float64` price precision, Holm-Bonferroni hypothesis tests, OLS daily trend modeling, and K-Means++ SKU clustering. |
| **3. Cleaned Analytical Exports** | [coffee_shop_sales_clean.csv](../data/processed/coffee_shop_sales_clean.csv) & [coffee_shop_sales_clean.parquet](../data/processed/coffee_shop_sales_clean.parquet) | Ships both an Excel-ready `25.31 MiB` cleaned CSV (`26` columns) and a `1.56 MiB` typed Parquet snapshot (`93.8%` smaller) with verified cell-for-cell parity (`149,116` rows, `214,470` units, `698,812.33` sales). |
| **4. SQL Server Warehouse (`sql/01`–`07`)** | [sql/](../sql/) | Builds `CoffeeShopAnalytics` with staging (`stg.CoffeeShopSales`, `stg.vCoffeeShopSalesTyped`), ETL audit logging (`etl.LoadAudit`), Kimball dimensions (`DimDate`, `DimTime`, `DimStore`, `DimProduct`), and clustered/nonclustered indexed `dbo.FactSales`. |
| **5. Power BI Report** | [Coffee_Shop_Sales_Dashboard.pbix](../powerbi/Coffee_Shop_Sales_Dashboard.pbix) | Connects directly to SQL Server via parameterized Power Query (`pServerName`, `pDatabaseName`), computes `60` DAX measures in `'Key Measures'`, and delivers 5 analytical pages plus an internal `Data Notes` audit page. |
| **6. Automated Logic & Parity Tests** | [validate_sql_logic.py](../tests/validate_sql_logic.py) & [test_pipeline_validation.py](../tests/test_pipeline_validation.py) | Parses set-based T-SQL scripts via `sqlglot`, executes full Star Schema ETL, all `10` QC checks (`QC01`–`QC10`), and all `22` analytical queries (`Q01`–`Q22`) in DuckDB against `pandas` ground truth, and verifies CSV/Parquet control totals. |

---

## 2. Python Statistical & Modeling Pipeline

Implemented in [Coffee_Shop_Sales_Analysis.ipynb](../notebooks/Coffee_Shop_Sales_Analysis.ipynb) across `7` stages (`17` code cells, `6` diagnostic figures) with shared helpers in [coffee_theme.py](../notebooks/coffee_theme.py):
- **Type Discipline & Cleaning:** Trims stray whitespace (`1,952` rows of `Scottish Cream Scone `), downcasts integer IDs/quantities and categorical strings, and retains `unit_price` as `float64` with explicit cent-level `np.round(..., 2)` revenue math so totals match SQL `DECIMAL(12,2)` (`698,812.33`).
- **Holm-Bonferroni Hypothesis Testing (`scipy.stats`):** Runs 5 family-wise error-corrected tests (`alpha = 0.05`) confirming no weekday vs. weekend daily revenue gap (Mann-Whitney U & Welch t-test `p_adj = 1.00`), no significant daily total revenue gap across stores, significant store-level ticket-size differences, and structural Store × Day-Period dependence.
- **Trend Decomposition & Unsupervised SKU Clustering:** Compares linear OLS (`+20.84/day`, `R^2 = 0.8451`) against compound log-linear OLS (`+0.543%/day`, `R^2 = 0.8561`), and segments all `80` SKUs via multi-restart K-Means++ (`k = 3`, Silhouette `0.742`) into `Core Volume Staples` (`52` SKUs, `88.9%` of revenue), `High-Price Specialty` (`24` SKUs, `9.9%`), and `Low-Price Add-Ons` (`4` SKUs, `1.2%`).
- **Dual-Format Output:** Pairs `coffee_shop_sales_clean.parquet` (`1.56 MiB`) for fast Python reads with `coffee_shop_sales_clean.csv` (`25.31 MiB`) for direct spreadsheet inspection, standardizing `day_type` (`Weekday`/`Weekend`) across Python, SQL (`Q14`), and Power BI (`DimDate[Day Type]`).

---

## 3. SQL Server Star Schema & 10 Automated QC Gates

### Execution Sequence
1. [01_create_database.sql](../sql/01_create_database.sql) — Creates `CoffeeShopAnalytics`, configures recovery settings, and creates schemas `stg`, `dbo`, `etl`.
2. [02_create_staging_table.sql](../sql/02_create_staging_table.sql) — Defines `stg.CoffeeShopSales` (typed safely on read as `VARCHAR`), `etl.LoadAudit`, and the strongly typed cleaning view `stg.vCoffeeShopSalesTyped` (`LTRIM`/`RTRIM`, `TRY_CONVERT` date style `1`, `price_has_extra_decimals` flag, `date_key` `YYYYMMDD`, `time_key` `HHMMSS`).
3. [02b_bulk_insert_staging.sql](../sql/02b_bulk_insert_staging.sql) — Parameterized SQLCMD `BULK INSERT` script (`CODEPAGE = '65001'`, `ROWTERMINATOR = '0x0d0a'`, `FIRSTROW = 2`) with a `149,116`-row staging guard.
4. [03_create_dimensions.sql](../sql/03_create_dimensions.sql) — Builds `dbo.DimDate` (`181` continuous days populated via recursive CTE stored procedure `etl.usp_PopulateDimDate`), `dbo.DimTime` (`86,400` exact second-of-day rows with `Morning`/`Midday`/`Afternoon`/`Evening` buckets), `dbo.DimStore`, and `dbo.DimProduct`.
5. [04_create_fact_sales.sql](../sql/04_create_fact_sales.sql) — Builds `dbo.FactSales` with clustered PK (`transaction_id`), 4 foreign keys, positive quantity/price/amount `CHECK` constraints, and 4 covering nonclustered indexes (`IX_FactSales_*` with `INCLUDE (transaction_qty, sales_amount)`).
6. [05_load_data.sql](../sql/05_load_data.sql) — Atomic stored procedure `etl.usp_LoadWarehouse` performing pre-load validation, SCD Type 1 updates on `DimStore` and `DimProduct`, dynamic date calendar expansion, atomic `FactSales` reload, and `etl.LoadAudit` logging.
7. [06_data_quality_checks.sql](../sql/06_data_quality_checks.sql) — Executes the 10 automated reconciliation gates below.
8. [07_analytical_queries.sql](../sql/07_analytical_queries.sql) — 22 business, seasonality, Pareto, and anomaly audit queries (`Q01`–`Q22`).

### SQL Reconciliation Gates (`QC01`–`QC10`)

| Check ID | Gate Name | Expected Baseline | Status |
| :--- | :--- | :--- | :--- |
| `QC01` | `FactSales Total Rows` | `149,116` | **PASS** |
| `QC02` | `Distinct Transactions` | `149,116` | **PASS** |
| `QC03` | `Total Units Sold` | `214,470` | **PASS** |
| `QC04` | `Total Sales Amount` | `698,812.33` | **PASS** |
| `QC05` | `Orphan Keys Across Dimensions` | `0` | **PASS** |
| `QC06` | `Unique Stores and Products` | `83` (`3` stores + `80` SKUs) | **PASS** |
| `QC07` | `DimDate Missing Days` | `0` | **PASS** |
| `QC08` | `DimTime Total Seconds` | `86,400` | **PASS** |
| `QC09` | `FactSales vs Staging Sales Diff` | `0.00` | **PASS** |
| `QC10` | `Store Baseline Deviations` | `0` (exact match across Astoria, Hell's Kitchen, Lower Manhattan) | **PASS** |

---

## 4. Power BI Engineering (`Coffee_Shop_Sales_Dashboard.pbix`)

The packaged deliverable [Coffee_Shop_Sales_Dashboard.pbix](../powerbi/Coffee_Shop_Sales_Dashboard.pbix) implements:
- **Semantic Model Hygiene:** Auto Date/Time disabled; `60` explicit DAX measures organized inside `'Key Measures'`; surrogate keys and sort helper columns hidden with `summarizeBy: none`; decimal monetary columns (`unit_price`, `sales_amount`); and zero reserved table names (`Measures`).
- **Parameterized Power Query & Circular-Dependency-Safe Sorting:** `pServerName` and `pDatabaseName` parameters wire every import partition cleanly to SQL Server. Category sort order (`Coffee` -> `Tea` -> `Bakery` -> `Drinking Chocolate` -> `Coffee beans` -> `Branded` -> `Loose Tea` -> `Flavours` -> `Packaged Chocolate`) is powered by an upstream Power Query `Category Sales Rank` integer index on `DimProduct[product_category]`, eliminating Tabular same-table `sortByColumn` circular dependencies.
- **Explicit Visual Sort Locks & Full-State Reset Bookmarks:** All 20 analytical charts enforce explicit sort fields and directions (`isDefaultSort: false`), backed by per-page full-state Reset bookmarks that clear both slicer selections and cross-filters/cross-highlights while staying on the active page.
- **Executive Visual Design & Accessibility:** `NoFilter` protection isolates top-row KPI cards from cross-chart clicks; floating hover headers are suppressed on cards and inline-legend charts; large-magnitude sums format cleanly as integers (`#,0`) while ticket/price/index metrics retain exact decimal precision (`0.00`, `0.0`, `0.0%`); all pages stay scrollbar-free at 125% DPI; and a subtle bottom-right `Data Notes` pill links to an internal audit documentation page.

---

## 5. Data Quality Audit Findings

Full raw-file verification tables appear in [DATA_QUALITY_REPORT.md](DATA_QUALITY_REPORT.md) for the source dataset ([Coffee Shop Sales Dataset on Kaggle](https://www.kaggle.com/datasets/srisyra02/coffee-shop-sales-dataset), published by Srimathy Sivanessan under `CC0: Public Domain`). Key findings preserved transparently rather than silently dropped:
1. **Grain & Currency:** Each of the `149,116` rows represents a product line with a unique `transaction_id` (`29,260` same-store/same-second multi-item timestamp groups totaling `61,586` rows cannot be collapsed into customer baskets without an order ID). Currency is unstated in source, so monetary figures render without currency symbols.
2. **Whitespace Normalization:** `product_id = 78` (`Scottish Cream Scone `) carried a trailing space on all `1,952` rows; trimmed cleanly during Python EDA, SQL view load (`LTRIM`/`RTRIM`), and Power BI load while preserving `80` unique SKUs.
3. **Sequence Gaps:** `340` `transaction_id` values (`0.23%` of range `1..149,456`) are absent across `12` overnight gaps between trading days (zero mid-day interruptions and zero duplicate IDs).
4. **Multi-Price SKUs:** `15` of `80` products trade at more than one `unit_price` (`1,262` non-modal rows representing `0.85%` of transactions and `0.74%` of sales); `unit_price` is stored as a fact-table attribute rather than a slow-changing attribute on `DimProduct`.
5. **High-Value Outliers & Bulk Orders:** `36` orders have `transaction_qty >= 4` (`4,022.80`, `0.58%` of sales), including `10` rows of `8`-unit `Civet Cat` bean sales at `360.00` (`45.00` each) at `Hell's Kitchen`; `3,273` rows (`2.2%`, `9.1%` of sales) sit above the `10.50` Tukey fence. All represent valid retail catalog prices and are retained.
6. **Store Operating Hours:** Trading windows vary by branch (`Astoria`: `07:00–19:59`, zero sales at `06:00` and `20:00`; `Hell's Kitchen`: `06:30–20:59`; `Lower Manhattan`: `06:00–20:28`).

---

## 6. Cross-Platform Control Totals & Automated Test Results

| Store Branch | Transactions | Units Sold | Calculated Sales | Sales Share % | Avg Ticket | Basket Size | Avg Unit Price |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Hell's Kitchen** | `50,735` | `71,737` | `236,511.17` | `33.8%` | `4.66` | `1.41` | `3.30` |
| **Astoria** | `50,599` | `70,991` | `232,243.91` | `33.2%` | `4.59` | `1.40` | `3.27` |
| **Lower Manhattan** | `47,782` | `71,742` | `230,057.25` | `32.9%` | `4.81` | `1.50` | `3.21` |
| **Total Baseline** | **`149,116`** | **`214,470`** | **`698,812.33`** | **`100.0%`** | **`4.69`** | **`1.44`** | **`3.26`** |

- **`python tests/validate_sql_logic.py`:** **39 of 39 checks passed** (T-SQL syntax via `sqlglot`, DuckDB Star Schema build & SCD Type 1 load, `DimDate`/`DimTime` verification vs `pandas`, all `10/10` QC checks + planted negative check, and all `22/22` analytical queries `Q01`–`Q22`).
- **`pytest tests -v`:** **2 of 2 test suites passed** (`test_sql_logic_and_qc_gates`, `test_processed_parquet_control_totals`).
