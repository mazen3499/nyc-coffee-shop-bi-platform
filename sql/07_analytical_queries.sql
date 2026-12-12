USE CoffeeShopAnalytics;
GO

-- ========================================================
-- SECTION 1: Executive KPIs & Store Performance
-- ========================================================

-- Q01: High-Level Executive KPIs
SELECT
    SUM(f.sales_amount)                                                          AS total_sales,
    SUM(f.transaction_qty)                                                       AS total_units_sold,
    COUNT(DISTINCT f.transaction_id)                                             AS total_transactions,
    CAST(SUM(f.sales_amount) / COUNT(*) AS DECIMAL(10, 4))                       AS avg_sales_per_trans,
    CAST(1.0 * SUM(f.transaction_qty) / COUNT(*) AS DECIMAL(10, 4))              AS avg_units_per_trans,
    CAST(SUM(f.sales_amount) / SUM(f.transaction_qty) AS DECIMAL(10, 4))         AS weighted_avg_price,
    CAST(AVG(f.unit_price) AS DECIMAL(10, 4))                                    AS simple_mean_price,
    COUNT(DISTINCT f.product_key)                                                AS unique_products,
    COUNT(DISTINCT f.store_key)                                                  AS unique_stores,
    COUNT(DISTINCT f.date_key)                                                   AS trading_days,
    CAST(SUM(f.sales_amount) / COUNT(DISTINCT f.date_key) AS DECIMAL(10, 2))     AS avg_daily_sales
FROM dbo.FactSales AS f;
GO

-- Q02: Store Performance & Revenue Contribution
SELECT
    s.store_location,
    COUNT(*)                                                                     AS transactions,
    SUM(f.transaction_qty)                                                       AS units,
    SUM(f.sales_amount)                                                          AS sales,
    CAST(100.0 * SUM(f.sales_amount) / SUM(SUM(f.sales_amount)) OVER () AS DECIMAL(5, 2)) AS sales_share_pct,
    CAST(SUM(f.sales_amount) / COUNT(*) AS DECIMAL(10, 4))                       AS avg_sales_per_trans,
    CAST(1.0 * SUM(f.transaction_qty) / COUNT(*) AS DECIMAL(10, 4))              AS avg_units_per_trans,
    CAST(SUM(f.sales_amount) / SUM(f.transaction_qty) AS DECIMAL(10, 4))         AS weighted_avg_price
FROM dbo.FactSales AS f
INNER JOIN dbo.DimStore AS s ON s.store_key = f.store_key
GROUP BY s.store_location
ORDER BY sales DESC;
GO

-- ========================================================
-- SECTION 2: Product Performance & Concentration (Pareto)
-- ========================================================

-- Q03: Category Performance & Dual Ranking (Sales vs Units)
SELECT
    p.product_category,
    COUNT(*)                                                                     AS transactions,
    SUM(f.transaction_qty)                                                       AS units,
    SUM(f.sales_amount)                                                          AS sales,
    CAST(100.0 * SUM(f.sales_amount) / SUM(SUM(f.sales_amount)) OVER () AS DECIMAL(5, 2)) AS sales_share_pct,
    CAST(SUM(f.sales_amount) / SUM(f.transaction_qty) AS DECIMAL(10, 4))         AS weighted_avg_price,
    RANK() OVER (ORDER BY SUM(f.sales_amount) DESC)                              AS sales_rank,
    RANK() OVER (ORDER BY SUM(f.transaction_qty) DESC)                           AS units_rank
FROM dbo.FactSales AS f
INNER JOIN dbo.DimProduct AS p ON p.product_key = f.product_key
GROUP BY p.product_category
ORDER BY sales_rank;
GO

-- Q04: Top 10 Product Types
SELECT TOP (10)
    p.product_category,
    p.product_type,
    SUM(f.transaction_qty)                                                       AS units,
    SUM(f.sales_amount)                                                          AS sales,
    CAST(100.0 * SUM(f.sales_amount) / SUM(SUM(f.sales_amount)) OVER () AS DECIMAL(5, 2)) AS sales_share_pct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimProduct AS p ON p.product_key = f.product_key
GROUP BY p.product_category, p.product_type
ORDER BY sales DESC;
GO

-- Q05: Top 10 Products by Revenue & Cumulative Share
WITH product_summary AS
(
    SELECT
        p.product_id,
        p.product_detail,
        p.product_category,
        SUM(f.transaction_qty) AS units,
        SUM(f.sales_amount)    AS sales
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimProduct AS p ON p.product_key = f.product_key
    GROUP BY p.product_id, p.product_detail, p.product_category
),
ranked_products AS
(
    SELECT
        product_id, product_detail, product_category, units, sales,
        ROW_NUMBER() OVER (ORDER BY sales DESC, product_id)                      AS sales_rank,
        RANK() OVER (ORDER BY units DESC)                                        AS units_rank,
        100.0 * SUM(sales) OVER (ORDER BY sales DESC, product_id
                                 ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
              / SUM(sales) OVER ()                                               AS cumulative_share_pct
    FROM product_summary
)
SELECT TOP (10)
    sales_rank,
    product_id,
    product_detail,
    product_category,
    units,
    sales,
    CAST(sales / units AS DECIMAL(10, 4))                                        AS weighted_avg_price,
    units_rank,
    CAST(cumulative_share_pct AS DECIMAL(5, 2))                                  AS cumulative_share_pct
FROM ranked_products
ORDER BY sales_rank;
GO

-- Q06: Pareto Analysis (Product Concentration for 50% and 80% Revenue)
WITH product_sales AS
(
    SELECT f.product_key, SUM(f.sales_amount) AS sales
    FROM dbo.FactSales AS f
    GROUP BY f.product_key
),
cumulative_calc AS
(
    SELECT
        product_key,
        ROW_NUMBER() OVER (ORDER BY sales DESC, product_key) AS sales_rank,
        100.0 * SUM(sales) OVER (ORDER BY sales DESC, product_key
                                 ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
              / SUM(sales) OVER () AS cumulative_share_pct
    FROM product_sales
)
SELECT
    COUNT(*)                                                         AS total_products,
    MIN(CASE WHEN cumulative_share_pct >= 50 THEN sales_rank END)    AS products_for_50pct_sales,
    MIN(CASE WHEN cumulative_share_pct >= 80 THEN sales_rank END)    AS products_for_80pct_sales
FROM cumulative_calc;
GO

-- ========================================================
-- SECTION 3: Time Series & Seasonality Analysis
-- ========================================================

-- Q07: Monthly Trend & Normalised Trading Day MoM Growth
WITH monthly_data AS
(
    SELECT
        d.year_month,
        COUNT(*)                    AS transactions,
        SUM(f.transaction_qty)      AS units,
        SUM(f.sales_amount)         AS sales,
        COUNT(DISTINCT f.date_key)  AS trading_days
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimDate AS d ON d.date_key = f.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    transactions,
    units,
    sales,
    trading_days,
    CAST(sales / trading_days AS DECIMAL(10, 2))                                 AS sales_per_day,
    CAST(1.0 * units / trading_days AS DECIMAL(10, 2))                           AS units_per_day,
    CAST(100.0 * (sales / trading_days
                  / NULLIF(LAG(sales / trading_days) OVER (ORDER BY year_month), 0) - 1) AS DECIMAL(6, 2)) AS mom_growth_pct
FROM monthly_data
ORDER BY year_month;
GO

-- Q08: Daily Sales with 7-Day Centred Moving Average
WITH daily_trend AS
(
    SELECT
        d.full_date,
        d.day_of_week_name,
        COUNT(*)            AS transactions,
        SUM(f.sales_amount) AS sales
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimDate AS d ON d.date_key = f.date_key
    GROUP BY d.full_date, d.day_of_week_name
)
SELECT
    full_date,
    day_of_week_name,
    transactions,
    sales,
    CASE
        WHEN COUNT(*) OVER (ORDER BY full_date ROWS BETWEEN 3 PRECEDING AND 3 FOLLOWING) = 7
        THEN CAST(AVG(sales) OVER (ORDER BY full_date ROWS BETWEEN 3 PRECEDING AND 3 FOLLOWING) AS DECIMAL(10, 2))
    END AS sales_7d_centred_avg
FROM daily_trend
ORDER BY full_date;
GO

-- Q09: Weekly Sales Aggregation
SELECT
    d.week_start_date,
    COUNT(DISTINCT f.date_key)                                  AS days_recorded,
    CASE WHEN COUNT(DISTINCT f.date_key) = 7 THEN 1 ELSE 0 END AS is_full_week,
    SUM(f.sales_amount)                                         AS total_sales
FROM dbo.FactSales AS f
INNER JOIN dbo.DimDate AS d ON d.date_key = f.date_key
GROUP BY d.week_start_date
ORDER BY d.week_start_date;
GO

-- Q10: Hourly Sales Distribution
SELECT
    t.hour_24,
    COUNT(*)                                                                     AS transactions,
    SUM(f.transaction_qty)                                                       AS units,
    SUM(f.sales_amount)                                                          AS sales,
    CAST(100.0 * SUM(f.sales_amount) / SUM(SUM(f.sales_amount)) OVER () AS DECIMAL(5, 2)) AS sales_share_pct,
    CAST(SUM(f.sales_amount) / COUNT(*) AS DECIMAL(10, 4))                       AS avg_sales_per_trans
FROM dbo.FactSales AS f
INNER JOIN dbo.DimTime AS t ON t.time_key = f.time_key
GROUP BY t.hour_24
ORDER BY t.hour_24;
GO

-- Q11: Day Period Sales Summary
SELECT
    t.day_period,
    COUNT(*)                                                                     AS transactions,
    SUM(f.sales_amount)                                                          AS sales,
    CAST(100.0 * SUM(f.sales_amount) / SUM(SUM(f.sales_amount)) OVER () AS DECIMAL(5, 2)) AS sales_share_pct,
    CAST(SUM(f.sales_amount) / COUNT(*) AS DECIMAL(10, 4))                       AS avg_sales_per_trans
FROM dbo.FactSales AS f
INNER JOIN dbo.DimTime AS t ON t.time_key = f.time_key
GROUP BY t.day_period, t.day_period_sort
ORDER BY t.day_period_sort;
GO

-- Q13: Weekday Average Sales (Normalized by Day Occurrence)
WITH daily_stats AS
(
    SELECT
        d.full_date,
        d.day_of_week_number,
        d.day_of_week_name,
        COUNT(*)            AS transactions,
        SUM(f.sales_amount) AS sales
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimDate AS d ON d.date_key = f.date_key
    GROUP BY d.full_date, d.day_of_week_number, d.day_of_week_name
)
SELECT
    day_of_week_number,
    day_of_week_name,
    COUNT(*)                                        AS day_count,
    CAST(AVG(sales) AS DECIMAL(10, 2))              AS avg_daily_sales,
    CAST(AVG(1.0 * transactions) AS DECIMAL(10, 2)) AS avg_daily_transactions
FROM daily_stats
GROUP BY day_of_week_number, day_of_week_name
ORDER BY day_of_week_number;
GO

-- Q14: Weekday vs Weekend Comparison
WITH daily_stats AS
(
    SELECT
        d.full_date,
        d.is_weekend,
        COUNT(*)            AS transactions,
        SUM(f.sales_amount) AS sales
    FROM dbo.FactSales AS f
    INNER JOIN dbo.DimDate AS d ON d.date_key = f.date_key
    GROUP BY d.full_date, d.is_weekend
)
SELECT
    CASE WHEN is_weekend = 1 THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(*)                                                   AS day_count,
    CAST(AVG(sales) AS DECIMAL(10, 2))                         AS avg_daily_sales,
    CAST(AVG(1.0 * transactions) AS DECIMAL(10, 2))            AS avg_daily_transactions
FROM daily_stats
GROUP BY is_weekend
ORDER BY is_weekend;
GO

-- ========================================================
-- SECTION 4: Cross-Dimensional Store Analyses
-- ========================================================

-- Q12: Day Period Operational Mix by Store
SELECT
    s.store_location,
    t.day_period,
    COUNT(*) AS transactions,
    CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY s.store_location) AS DECIMAL(5, 2)) AS share_of_store_trans_pct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimStore AS s ON s.store_key = f.store_key
INNER JOIN dbo.DimTime  AS t ON t.time_key  = f.time_key
GROUP BY s.store_location, t.day_period, t.day_period_sort
ORDER BY s.store_location, t.day_period_sort;
GO

-- Q15: Store Monthly Normalized Performance
SELECT
    s.store_location,
    d.year_month,
    COUNT(DISTINCT f.date_key)                                              AS trading_days,
    SUM(f.sales_amount)                                                     AS total_sales,
    CAST(SUM(f.sales_amount) / COUNT(DISTINCT f.date_key) AS DECIMAL(10, 2)) AS sales_per_day
FROM dbo.FactSales AS f
INNER JOIN dbo.DimStore AS s ON s.store_key = f.store_key
INNER JOIN dbo.DimDate  AS d ON d.date_key  = f.date_key
GROUP BY s.store_location, d.year_month
ORDER BY s.store_location, d.year_month;
GO

-- Q16: Category Revenue Contribution within Each Store
SELECT
    s.store_location,
    p.product_category,
    SUM(f.sales_amount) AS sales,
    CAST(100.0 * SUM(f.sales_amount) / SUM(SUM(f.sales_amount)) OVER (PARTITION BY s.store_location) AS DECIMAL(5, 2)) AS store_category_share_pct
FROM dbo.FactSales AS f
INNER JOIN dbo.DimStore   AS s ON s.store_key   = f.store_key
INNER JOIN dbo.DimProduct AS p ON p.product_key = f.product_key
GROUP BY s.store_location, p.product_category
ORDER BY s.store_location, sales DESC;
GO

-- ========================================================
-- SECTION 5: Basket, Pricing Anomalies & Sequence Audits
-- ========================================================

-- Q17: Transaction Basket Size Distribution
SELECT
    f.transaction_qty,
    COUNT(*)                                                                     AS transactions,
    CAST(100.0 * COUNT(*) / SUM(COUNT(*)) OVER () AS DECIMAL(5, 2))              AS share_of_trans_pct
FROM dbo.FactSales AS f
GROUP BY f.transaction_qty
ORDER BY f.transaction_qty;
GO

-- Q18: Products with Price Fluctuations (15 Audited Products)
WITH price_instances AS
(
    SELECT f.product_key, f.unit_price, COUNT(*) AS instances
    FROM dbo.FactSales AS f
    GROUP BY f.product_key, f.unit_price
),
ranked_prices AS
(
    SELECT
        product_key, unit_price, instances,
        ROW_NUMBER() OVER (PARTITION BY product_key ORDER BY instances DESC, unit_price DESC) AS price_rank
    FROM price_instances
)
SELECT
    p.product_id,
    p.product_detail,
    COUNT(*)                                                        AS price_variations,
    MAX(CASE WHEN r.price_rank = 1 THEN r.unit_price END)           AS modal_usual_price,
    SUM(CASE WHEN r.price_rank > 1 THEN r.instances ELSE 0 END)     AS non_modal_transactions
FROM ranked_prices AS r
INNER JOIN dbo.DimProduct AS p ON p.product_key = r.product_key
GROUP BY p.product_id, p.product_detail
HAVING COUNT(*) > 1
ORDER BY non_modal_transactions DESC, p.product_id;
GO

-- Q19: Top 10 High-Value Outlier Transactions
SELECT TOP (10)
    f.transaction_id,
    d.full_date,
    s.store_location,
    p.product_detail,
    f.transaction_qty,
    f.unit_price,
    f.sales_amount
FROM dbo.FactSales AS f
INNER JOIN dbo.DimDate    AS d ON d.date_key    = f.date_key
INNER JOIN dbo.DimStore   AS s ON s.store_key   = f.store_key
INNER JOIN dbo.DimProduct AS p ON p.product_key = f.product_key
ORDER BY f.sales_amount DESC, f.transaction_id;
GO

-- Q20: Impact of Bulk Orders (Quantity >= 4)
SELECT
    COUNT(*)                                                                     AS bulk_transactions,
    SUM(f.sales_amount)                                                          AS bulk_sales,
    CAST(100.0 * SUM(f.sales_amount) / (SELECT SUM(sales_amount) FROM dbo.FactSales) AS DECIMAL(5, 2)) AS bulk_sales_share_pct
FROM dbo.FactSales AS f
WHERE f.transaction_qty >= 4;
GO

-- Q21: Sequence Gap Audit (Locating Missing Transaction IDs)
WITH id_sequence AS
(
    SELECT transaction_id, LAG(transaction_id) OVER (ORDER BY transaction_id) AS prev_id
    FROM dbo.FactSales
)
SELECT
    prev_id + 1                 AS gap_start_id,
    transaction_id - 1          AS gap_end_id,
    transaction_id - prev_id - 1 AS missing_id_count
FROM id_sequence
WHERE transaction_id - prev_id > 1
ORDER BY gap_start_id;
GO

-- Q22: Warehouse Reconciliation Summary
SELECT
    (SELECT COUNT(*) FROM stg.CoffeeShopSales)                               AS stg_rows,
    (SELECT COUNT(*) FROM dbo.FactSales)                                     AS fact_rows,
    (SELECT SUM(transaction_qty * unit_price) FROM stg.vCoffeeShopSalesTyped) AS stg_sales,
    (SELECT SUM(sales_amount) FROM dbo.FactSales)                            AS fact_sales;
GO