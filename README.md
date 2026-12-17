# NYC Coffee Shop Sales Analytics — SQL Server, Python & Power BI

Six months of point-of-sale records (`149,116` product-line transactions, Jan–Jun 2023) across three New York City coffee shops — **Hell's Kitchen**, **Astoria**, and **Lower Manhattan** — modeled into an audited SQL Server star schema, tested statistically in Python, and delivered as a 5-page Power BI executive report.

The goal is practical: explain why daily sales more than doubled between January and June, compare branch unit economics beyond top-line totals, pinpoint the morning rush drop-off for barista scheduling, and identify which of the `80` menu items actually carry revenue. Every figure reconciles to the cent (`698,812.33`, `0.00` variance) across Python, T-SQL, and Power BI.

**Quick Access:** [Power BI Workbook (.pbix)](powerbi/Coffee_Shop_Sales_Dashboard.pbix) · [SQL Warehouse Scripts (01–07)](sql/) · [Python Statistical Notebook](notebooks/Coffee_Shop_Sales_Analysis.ipynb) · [Standalone HTML Report *(download to open in browser)*](docs/Coffee_Shop_Sales_Report.html) · [Raw POS CSV](data/raw/Coffee%20Shop%20Sales.csv) · [Cleaned CSV *(Excel-ready)*](data/processed/coffee_shop_sales_clean.csv)

![Overview Dashboard](assets/01_overview.png)

---

## Headline Numbers & Findings

| Metric | Verified Total | Cross-Layer Check |
| :--- | :--- | :--- |
| **Calculated Sales** | `698,812.33` *(currency unstated in source)* | Exact match across raw CSV, `dbo.FactSales` (`QC04`/`QC09`), and Power BI |
| **Transactions (Product Lines)** | `149,116` | `0` duplicate IDs across `181` continuous trading days (`2023-01-01` to `2023-06-30`) |
| **Units Sold** | `214,470` | Verified in Python Stage 7, SQL `QC03`, and Power BI `'Key Measures'` |
| **Active Footprint** | `3` NYC branches · `80` SKUs · `9` categories | `0` orphan foreign keys across `DimDate`, `DimTime` (`86,400` seconds), `DimStore`, `DimProduct` |

### What the Data Shows
- **Growth came almost entirely from customer volume, not price hikes:** Daily sales climbed `2.11x` from January (`2,635`/day) to June (`5,550`/day, `+9.8%` average MoM), driven by `2.12x` unit volume expansion while average realized unit price barely moved (`-0.5%`). A compound log-linear trend fits daily revenue at `+0.543%/day` (`R² = 0.856`).
- **Half the day's business happens before 11:00 AM:** Hours `06:00–10:00` generate `48.9%` of total revenue, peaking at `10:00` (`89K`) before dropping `-47.3%` at `11:00` (`46K`) into a flat midday plateau (`40K–42K`/hour).
- **Nearly equal store totals hide different customer behavior:** Only a `2.8%` revenue gap separates the three branches — **Hell's Kitchen** leads total sales (`236,511.17`, `33.8%`), **Astoria** follows (`232,243.91`, `33.2%`), and **Lower Manhattan** trails slightly (`230,057.25`, `32.9%`) on fewer transactions (`47,782`) while posting the highest **Avg Ticket** (`4.81`) and **Basket Size** (`1.50` units vs `1.40–1.41` uptown).
- **A tight core of drinks drives the menu:** **Coffee** (`38.6%`) and **Tea** (`28.1%`) generate `66.7%` of all sales. `43` of `80` SKUs account for `80%` of revenue (`Top 10 SKUs` = `25.4%`), and K-Means++ clustering (`k = 3`, Silhouette `0.742`) groups `52` core drink and bakery staples accounting for `88.9%` of total revenue.

---

## Operational Recommendations

1. **Front-load barista shifts for `07:00–10:00` and step down coverage right at `11:00`:** Because transaction volume drops by nearly half immediately after the `10:00` peak (`-47.3%`), prep work and restocking should finish before `07:00` or after `11:00` so every register and espresso group stays staffed through the morning rush without overpaying idle midday hours.
2. **Protect stock depth on the `43` Pareto SKUs and audit shelf space on slow retail items:** `52` core drink and bakery staples drive `88.9%` of sales, whereas `24` high-price specialty items (whole beans and branded gear averaging `15.03`) contribute `9.9%` on low daily unit counts. Guard against morning stockouts on top large-format Coffee, Tea, and Drinking Chocolate SKUs first.
3. **Evaluate an earlier `06:30` opening and full espresso-shot parity at Astoria:** Astoria records zero sales before `07:00` (while Lower Manhattan opens at `06:00` and Hell's Kitchen at `06:30`, capturing `4,594` `06:00`-hour lines) and is the only store not selling `Ouro Brasileiro shot` (`2,222` lines elsewhere), yet sits just `4,267.26` behind first-place Hell's Kitchen.
4. **Skip weekend-only discounting and focus instead on multi-item add-on prompts:** Holm-Bonferroni adjusted Mann-Whitney U and Welch t-tests show no statistically significant difference between weekday and weekend daily sales (`p_adj = 1.00`, `-1.2%` weekend difference). The real ticket upside is lifting single-unit purchases (`58.5%` of all lines) toward Lower Manhattan's `1.50`-unit average via pastry or flavor-shot pairing prompts at checkout.

---

## Inside the Power BI Report

The packaged report ([Coffee_Shop_Sales_Dashboard.pbix](powerbi/Coffee_Shop_Sales_Dashboard.pbix)) is built on `60` explicit DAX measures in `'Key Measures'`, `NoFilter`-protected top KPI cards, explicit chart sort locks, and per-page full-state Reset bookmarks.

### Page 2 — Sales Trend Analysis
Isolates the `2.11x` demand expansion across `181` daily observations (`7D Moving Avg`), `25` complete Monday–Sunday weeks, and an indexed `Jan = 100` decomposition confirming that revenue growth tracks unit volume (`2.12x`) while price stays flat (`-0.5%`).
![Sales Trend Analysis](assets/02_sales_trend.png)

### Page 3 — Branch Performance
Compares **Hell's Kitchen**, **Astoria**, and **Lower Manhattan** side by side across revenue, transaction volume, average ticket, category mix, and unit-per-line distribution — highlighting Lower Manhattan's higher multi-unit share (`43.2%` of lines at `2+` units).
![Branch Performance](assets/03_branch_performance.png)

### Page 4 — Product Architecture
Plots category unit volume against unit price on a log-log matrix (`Core Volume`, `Specialty`, `Add Ons`), ranks the `Top 10 Products`, marks the `43`-SKU `80%` Pareto cutoff, and breaks revenue across `Budget` (`<= 3`), `Standard` (`3–5`), `Premium` (`5–20`), and `Luxury` (`> 20`) price tiers.
![Product Architecture](assets/04_product_architecture.png)

### Page 5 — Operations and Peak Hours
Maps the `10:00` trading peak (`89K`), contrasts branch-level hourly traffic curves (exposing Astoria's `07:00–19:59` operating window and Lower Manhattan's early commuter surge), and lays out a `7 × 15` weekday-by-hour demand heatmap for shift planning.
![Operations and Peak Hours](assets/05_operations_peak_hours.png)

---

## Data Source, Quality Checks & Limitations

- **Original Dataset & Attribution:** Source records come from the [Coffee Shop Sales Dataset on Kaggle](https://www.kaggle.com/datasets/srisyra02/coffee-shop-sales-dataset), published by **Srimathy Sivanessan** (`@srisyra02`) under the **[CC0: Public Domain](https://creativecommons.org/publicdomain/zero/1.0/)** license. Both the unmodified raw file ([Coffee Shop Sales.csv](data/raw/Coffee%20Shop%20Sales.csv)) and the cleaned 26-column exports ([CSV](data/processed/coffee_shop_sales_clean.csv) and [Parquet](data/processed/coffee_shop_sales_clean.parquet)) are included in this repository so every figure can be inspected in Excel, SQL, or Python without extra downloads.
- **Data Quirks Handled Without Dropping Rows:**
  - *Trailing whitespace:* `product_id = 78` (`Scottish Cream Scone `) had a trailing space on all `1,952` rows; trimmed cleanly across Python, SQL (`LTRIM`/`RTRIM`), and Power Query while preserving all `80` distinct SKUs.
  - *Multi-price SKUs:* `15` of `80` products trade at more than one `unit_price` (`1,262` non-modal rows, `0.74%` of sales). `unit_price` is modeled on `dbo.FactSales` rather than forced onto `dbo.DimProduct`.
  - *Overnight ID gaps:* `340` `transaction_id` numbers (`0.23%` of `1..149,456`) are absent across `12` overnight breaks between closing and opening, with zero mid-day interruptions.
  - *Valid high-ticket orders:* `36` bulk lines (`Qty >= 4`), including `10` rows of `8`-unit `Civet Cat` bean sales at `360.00` (`45.00`/unit) in Hell's Kitchen, reflect actual catalog pricing and are retained.
- **Analytical Scope & Limitations:**
  - *Product-line grain, not customer baskets:* Each `transaction_id` records one product line (`29,260` same-store, same-second timestamp groups exist, but the source has no order ID to merge them safely into customer receipts). "Avg Ticket" (`4.69`) and "Basket Size" (`1.44` units) measure per-product-line economics.
  - *Gross sales only & unstated currency:* The dataset has no cost of goods, labor cost, discount flag, refund log, or stated currency symbol, so monetary figures represent gross calculated sales (`transaction_qty * unit_price`) without a currency prefix.
  - *Six-month window:* Coverage spans `2023-01-01` through `2023-06-30` (`181` days), which supports intra-week, hourly, and H1 trend analysis but not full-year seasonal conclusions.

Full line-by-line verification tables live in [docs/DATA_QUALITY_REPORT.md](docs/DATA_QUALITY_REPORT.md), and data-model / DAX design notes live in [docs/ARCHITECTURE_AND_AUDIT.md](docs/ARCHITECTURE_AND_AUDIT.md).

---

## Architecture & Repository Layout

```mermaid
flowchart LR
    A["Raw POS CSV<br/>149,116 rows (12.7 MB)"] --> B["Python Statistical Pipeline<br/>Holm-Bonferroni, OLS & K-Means<br/>Clean CSV (25.3 MB) + Parquet (1.6 MB)"]
    A --> C["SQL Server Warehouse (01-07)<br/>Kimball Star Schema<br/>FactSales + 4 Dimensions"]
    C --> D["Automated Parity Suite<br/>10 SQL QC Gates + 22 Queries<br/>39/39 Checks via DuckDB & pytest"]
    C --> E["Power BI Report (.pbix)<br/>60 DAX Measures<br/>5 Pages + Data Notes"]
```

```text
nyc-coffee-shop-bi-platform/
├── assets/                                  # 5-page Power BI report screenshots
│   ├── 01_overview.png
│   ├── 02_sales_trend.png
│   ├── 03_branch_performance.png
│   ├── 04_product_architecture.png
│   └── 05_operations_peak_hours.png
├── data/
│   ├── raw/
│   │   └── Coffee Shop Sales.csv            # Unmodified Kaggle CC0 source dataset (12.71 MiB)
│   └── processed/
│       ├── coffee_shop_sales_clean.csv      # Cleaned 26-column dataset for Excel/SQL (25.31 MiB)
│       └── coffee_shop_sales_clean.parquet  # Typed compressed snapshot for Python (1.56 MiB)
├── docs/
│   ├── ARCHITECTURE_AND_AUDIT.md            # Star-schema, DAX design & QC gate reference
│   ├── Coffee_Shop_Sales_Report.html        # Standalone HTML edition of the Python notebook
│   └── DATA_QUALITY_REPORT.md               # Raw POS data audit, edge cases & control totals
├── notebooks/
│   ├── Coffee_Shop_Sales_Analysis.ipynb     # 7-stage statistical analysis & SKU clustering notebook
│   └── coffee_theme.py                      # Shared chart styling, stats & audit helpers
├── powerbi/
│   └── Coffee_Shop_Sales_Dashboard.pbix     # 5-page Power BI Desktop workbook
├── sql/
│   ├── 01_create_database.sql               # Database & schema setup (stg, dbo, etl)
│   ├── 02_create_staging_table.sql          # Staging table, load audit log & typed cleaning view
│   ├── 02b_bulk_insert_staging.sql          # Parameterized SQLCMD BULK INSERT loader
│   ├── 03_create_dimensions.sql             # DimDate (181d), DimTime (86,400s), DimStore, DimProduct
│   ├── 04_create_fact_sales.sql             # FactSales table, FK/check constraints & covering indexes
│   ├── 05_load_data.sql                     # Atomic ETL procedure (etl.usp_LoadWarehouse)
│   ├── 06_data_quality_checks.sql           # 10 reconciliation & integrity checks (QC01–QC10)
│   └── 07_analytical_queries.sql            # 22 business & audit queries (Q01–Q22)
├── tests/
│   ├── test_pipeline_validation.py          # Pytest suite for SQL engine & CSV/Parquet parity
│   └── validate_sql_logic.py                # T-SQL -> DuckDB transpilation & pandas parity runner
├── .gitignore
├── LICENSE                                  # MIT License
└── requirements.txt
```

---

## Running the Project Locally

Everything needed to run the Python checks and inspect the data ships in the repository — no separate dataset download is required.

1. **Clone and install Python dependencies:**
   ```bash
   git clone https://github.com/mazen3499/nyc-coffee-shop-bi-platform.git
   cd nyc-coffee-shop-bi-platform
   pip install -r requirements.txt
   ```
2. **Run the automated SQL & data parity suite (`39/39` SQL checks + CSV/Parquet verification):**
   ```bash
   python tests/validate_sql_logic.py
   pytest tests -v
   ```
3. **Build the SQL Server warehouse *(optional, for live SQL Server instances)*:**
   Run [sql/01_create_database.sql](sql/01_create_database.sql) through [sql/07_analytical_queries.sql](sql/07_analytical_queries.sql) in order (execute [sql/02b_bulk_insert_staging.sql](sql/02b_bulk_insert_staging.sql) in SQLCMD mode with `CsvPath` pointing to `data/raw/Coffee Shop Sales.csv`).
4. **Explore the Power BI report:**
   Open [powerbi/Coffee_Shop_Sales_Dashboard.pbix](powerbi/Coffee_Shop_Sales_Dashboard.pbix) in Power BI Desktop. All cached visuals work immediately; to refresh against your own SQL Server instance, update `pServerName` and `pDatabaseName` in **Transform Data -> Edit Parameters**.

---

## Author & License

Authored by **Mazen Walid** ([Kaggle Profile](https://www.kaggle.com/mazenw)) · Code and documentation released under the [MIT License](LICENSE). Source POS dataset credited to Srimathy Sivanessan ([Coffee Shop Sales Dataset on Kaggle](https://www.kaggle.com/datasets/srisyra02/coffee-shop-sales-dataset), CC0: Public Domain).