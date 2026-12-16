# NYC Coffee Shop Retail Analytics & Executive BI Platform

An end-to-end retail analytics system turning raw point-of-sale CSV transactions into an audited SQL Server Kimball Star Schema and an executive 5-page Power BI intelligence suite. Every metric reconciles to exact cent precision (`0.00` variance) across Python (`pandas`/Parquet), T-SQL (`CoffeeShopAnalytics`), and Power BI ([Coffee_Shop_Sales_Dashboard.pbix](powerbi/Coffee_Shop_Sales_Dashboard.pbix)).

> **Python EDA & Standalone Report:** Explore the clean source notebook ([Coffee_Shop_Sales_Analysis.ipynb](notebooks/Coffee_Shop_Sales_Analysis.ipynb)) or open the full-page themed HTML edition with collapsible code blocks ([Coffee_Shop_Sales_Report.html](docs/Coffee_Shop_Sales_Report.html)).

![Python](https://img.shields.io/badge/Python-3.12%2B%20%7C%20pandas%20%26%20Parquet-3776AB?style=flat-square&logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-Kimball%20Star%20Schema-CC2927?style=flat-square&logo=microsoftsqlserver&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-DAX%20%7C%2060%20Measures-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![SQL QC Gates](https://img.shields.io/badge/SQL%20QC%20Gates-10%2F10%20PASS-2EA44F?style=flat-square)
![Automated Tests](https://img.shields.io/badge/Automated%20Tests-39%2F39%20PASS-2EA44F?style=flat-square)

![Executive Overview Dashboard](assets/01_overview.png)

---

## Verified Control Totals & Commercial Findings

| Control Metric | Audited Value | Verification Scope |
| :--- | :--- | :--- |
| **Total Calculated Sales** | `698,812.33` *(currency unstated)* | Identical across raw CSV (`pandas` cents), `dbo.FactSales`, and Power BI |
| **Transactions (Product Lines)** | `149,116` | Unique `transaction_id` rows; `0` duplicates across `181` continuous days (Jan–Jun 2023) |
| **Units Sold** | `214,470` | Cross-checked in `QC03` (`SQL`), Stage 7 (`Python`), and `Key Measures` (`Power BI`) |
| **Dimensions & Referential Integrity** | `3` branches \| `80` SKUs \| `0` orphan FKs | Full `DimDate` (`181` days in scope), `DimTime` (`86,400` seconds), `DimStore`, `DimProduct` |

### Key Business Insights
- **Volume-Led 2.11x Expansion:** Daily sales more than doubled from January (`2,635`/day) to June (`5,550`/day, `+9.8%` MoM avg), driven by `2.12x` unit volume growth with virtually flat pricing (`-0.5%` price variance).
- **Morning Rush Dominance:** Hours `06:00–10:00` generate `48.9%` of total revenue, peaking sharply at `10:00` (`89K`) before dropping `-47.3%` at `11:00` (`46K`).
- **Balanced Footprint, Distinct Store Economics:** Revenue across the 3 NYC locations spans just a `2.8%` gap — `Hell's Kitchen` leads total sales (`33.8%`, `236,511`), while `Lower Manhattan` leads `Avg Ticket` (`4.81`) and `Basket Size` (`1.50` units).
- **Pareto Concentration:** `43` of `80` SKUs account for `80%` of revenue (`Top 10 SKUs` = `25.4%`), led by `Coffee` (`38.6%`) and `Tea` (`28.1%`) combining for `66.7%` of all sales.

---

## End-to-End Architecture

```mermaid
flowchart LR
    A["Raw POS CSV<br/>149,116 rows"] --> B["Python Analytics Pipeline<br/>Stats, Holm-Bonferroni & K-Means<br/>1.56 MB Parquet Handoff"]
    B --> C["SQL Server ETL (01-07)<br/>Kimball Star Schema<br/>1 Fact + 4 Dims"]
    C --> D["10 SQL QC Gates<br/>DuckDB & pandas<br/>39/39 Checks Pass"]
    C --> E["Power BI Dashboard (.pbix)<br/>60 DAX Measures<br/>5 Analytical Pages"]
```

---

## Dashboard Showcase

### Page 2 — Sales Trend Analysis
Tracks `2.11x` revenue scaling (`Daily Sales Trend` + `7D Moving Avg`), `25` complete Monday–Sunday weeks, and an indexed `Jan = 100` volume vs price decomposition isolating pure demand growth from flat price movement.
![Sales Trend Analysis Dashboard](assets/02_sales_trend.png)

### Page 3 — Branch Performance
Pairs custom multi-metric `Store Scorecard` branch tiles (`Hell's Kitchen`, `Astoria`, `Lower Manhattan`) with synchronized `Store Sales Trend` (`700–2,000` scale), revenue-ranked `Category Mix by Store` ribbon flows, and `Basket Size by Store`.
![Branch Performance Dashboard](assets/03_branch_performance.png)

### Page 4 — Product Architecture
Maps category archetypes on a log-log `Category Performance` portfolio chart (`Core Volume`, `Specialty`, `Add Ons`), ranks `Top 10 Products`, pinpoints the `43`-SKU `80%` Pareto threshold, and breaks down `Budget` (`<=3`) to `Luxury` (`>20`) price tiers.
![Product Architecture Dashboard](assets/04_product_architecture.png)

### Page 5 — Operations and Peak Hours
Pinpoints peak trading at `10:00` (`89K`), compares hourly traffic trajectories across branches (exposing Astoria's `07:00–19:00` window), and highlights weekday vs weekend demand in a full-bleed `7×15` `Traffic Heatmap`.
![Operations and Peak Hours Dashboard](assets/05_operations_peak_hours.png)

---

## Engineering Highlights & Forensic Data Audit

- **7-Stage Python Statistical & Modeling Pipeline:** [Coffee_Shop_Sales_Analysis.ipynb](notebooks/Coffee_Shop_Sales_Analysis.ipynb) isolates Python-native work—forensic schema/quality audit, distribution/outlier diagnostics, Holm-Bonferroni hypothesis testing (`scipy`), compound daily revenue trend modeling (`+0.543%/day`, `R^2 = 0.856`), K-Means++ SKU segmentation (`k = 3`, Silhouette `0.742`), and validated Parquet export (`data/processed/coffee_shop_sales_clean.parquet`) without duplicating SQL ETL or Power BI scorecards.
- **Forensic Audit Transparency ([DATA_QUALITY_REPORT.md](docs/DATA_QUALITY_REPORT.md)):** Caught and trimmed `1,952` trailing-space rows (`Scottish Cream Scone `), isolated `15` multi-price SKUs (`1,262` non-modal rows), logged `340` missing `transaction_id` values across `12` overnight gaps, and retained valid high-ticket outliers (`36` bulk orders `Qty >= 4` and `10` rows of `Civet Cat` beans at `360.00`).
- **SQL & Warehouse Hardening ([sql/](sql/)):** Atomic stored procedure `etl.usp_LoadWarehouse` enforces pre-load integrity checks, SCD Type 1 updates on `DimStore` and `DimProduct`, `etl.LoadAudit` batch logging, covering nonclustered indexes on `dbo.FactSales`, and `10/10` reconciliation checks (`QC01`–`QC10`).
- **Power BI Engineering ([ARCHITECTURE_AND_AUDIT.md](docs/ARCHITECTURE_AND_AUDIT.md)):** Parameterized Power Query (`pServerName`, `pDatabaseName`) with upstream `Category Sales Rank` sorting, `60` DAX measures in `'Key Measures'`, `NoFilter` protection on KPI cards, per-page full-state Reset bookmarks clearing both slicers and cross-filters, suppressed floating headers on legend-bearing visuals, and an interactive `Data Notes` audit reference page.

---

## Repository Structure

```text
nyc-coffee-shop-bi-platform/
├── assets/                                  # Verified 5-page dashboard screenshots
│   ├── 01_overview.png
│   ├── 02_sales_trend.png
│   ├── 03_branch_performance.png
│   ├── 04_product_architecture.png
│   └── 05_operations_peak_hours.png
├── data/
│   └── processed/
│       └── coffee_shop_sales_clean.parquet  # Compressed cleaned dataset (1.56 MB)
├── docs/
│   ├── ARCHITECTURE_AND_AUDIT.md            # System architecture, QC gates, & audit summary
│   ├── Coffee_Shop_Sales_Report.html        # Full-page Coffee Shop HTML report (collapsible code)
│   └── DATA_QUALITY_REPORT.md               # Line-by-line raw POS forensic quality audit
├── notebooks/
│   ├── coffee_theme.py                      # Editorial theme, audit helpers & statistical plot engine
│   └── Coffee_Shop_Sales_Analysis.ipynb     # 17-code-cell statistical EDA, hypothesis testing & K-Means notebook
├── powerbi/
│   └── Coffee_Shop_Sales_Dashboard.pbix     # Packaged 5-page Power BI executive workbook
├── sql/
│   ├── 01_create_database.sql               # Database & schema creation (stg, dbo, etl)
│   ├── 02_create_staging_table.sql          # Raw staging table, audit log & typed view
│   ├── 02b_bulk_insert_staging.sql          # Parameterized SQLCMD BULK INSERT loader
│   ├── 03_create_dimensions.sql             # DimDate, DimTime (86,400s), DimStore, DimProduct
│   ├── 04_create_fact_sales.sql             # Clustered FactSales, FKs, checks & indexes
│   ├── 05_load_data.sql                     # Atomic ETL stored procedure (usp_LoadWarehouse)
│   ├── 06_data_quality_checks.sql           # 10 reconciliation & integrity checks (QC01-QC10)
│   └── 07_analytical_queries.sql            # 22 executive & audit analytical queries (Q01-Q22)
├── tests/
│   ├── test_pipeline_validation.py          # Pytest wrapper for SQL & Parquet verification
│   └── validate_sql_logic.py                # T-SQL -> DuckDB engine parity suite vs pandas
├── .gitignore
├── LICENSE                                  # MIT License (Mazen Walid, 2026)
└── requirements.txt
```

---

## Quick Start

1. **Download the Raw Dataset *(optional for SQL / raw-CSV test runs)*:**
   Raw CSV files are excluded via `.gitignore` while the cleaned Parquet snapshot ([coffee_shop_sales_clean.parquet](data/processed/coffee_shop_sales_clean.parquet)) is included in the repository. To run the SQL warehouse load or T-SQL engine parity tests locally, download [Coffee Shop Sales Dataset (Kaggle)](https://www.kaggle.com/datasets/srisyra02/coffee-shop-sales-dataset) and save `Coffee Shop Sales.csv` into `data/raw/`.
2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Run automated tests** *(note: `validate_sql_logic.py` requires `data/raw/Coffee Shop Sales.csv`; `pytest` also verifies the tracked Parquet dataset out of the box)*:
   ```bash
   python tests/validate_sql_logic.py
   pytest tests -v
   ```
4. **Provision the SQL Server Star Schema:** Execute [sql/01_create_database.sql](sql/01_create_database.sql) through [sql/07_analytical_queries.sql](sql/07_analytical_queries.sql) in order (run [02b_bulk_insert_staging.sql](sql/02b_bulk_insert_staging.sql) in SQLCMD mode pointing to `data/raw/Coffee Shop Sales.csv`).
5. **Open the Executive Workbook:** Launch [powerbi/Coffee_Shop_Sales_Dashboard.pbix](powerbi/Coffee_Shop_Sales_Dashboard.pbix) in Power BI Desktop and update `pServerName` / `pDatabaseName` in Transform Data if re-pointing to your own SQL Server instance.

---

Built by [Mazen Walid | Kaggle](https://www.kaggle.com/mazenw) · Released under the [MIT License](LICENSE).
