USE CoffeeShopAnalytics;
GO

WITH checks (check_id, check_name, expected_value, actual_value) AS
(
    -- 1. Total row count matches audited baseline
    SELECT 'QC01', 'FactSales Total Rows', 149116.0, CAST(COUNT(*) AS DECIMAL(18,2))
    FROM dbo.FactSales

    UNION ALL
    -- 2. Uniqueness of transaction IDs
    SELECT 'QC02', 'Distinct Transactions', 149116.0, CAST(COUNT(DISTINCT transaction_id) AS DECIMAL(18,2))
    FROM dbo.FactSales

    UNION ALL
    -- 3. Total units sold
    SELECT 'QC03', 'Total Units Sold', 214470.0, CAST(SUM(transaction_qty) AS DECIMAL(18,2))
    FROM dbo.FactSales

    UNION ALL
    -- 4. Total revenue amount
    SELECT 'QC04', 'Total Sales Amount', 698812.33, CAST(SUM(sales_amount) AS DECIMAL(18,2))
    FROM dbo.FactSales

    UNION ALL
    -- 5. Referential integrity across all 4 dimensions (Orphan Keys)
    SELECT 'QC05', 'Orphan Keys Across Dimensions', 0.0, CAST(COUNT(*) AS DECIMAL(18,2))
    FROM dbo.FactSales f
    LEFT JOIN dbo.DimDate d ON d.date_key = f.date_key
    LEFT JOIN dbo.DimTime t ON t.time_key = f.time_key
    LEFT JOIN dbo.DimStore s ON s.store_key = f.store_key
    LEFT JOIN dbo.DimProduct p ON p.product_key = f.product_key
    WHERE d.date_key IS NULL OR t.time_key IS NULL OR s.store_key IS NULL OR p.product_key IS NULL

    UNION ALL
    -- 6. Dimension entity counts (3 Stores + 80 Products = 83)
    SELECT 'QC06', 'Unique Stores and Products', 83.0, CAST(COUNT(DISTINCT store_key) + COUNT(DISTINCT product_key) AS DECIMAL(18,2))
    FROM dbo.FactSales

    UNION ALL
    -- 7. DimDate continuity (no missing calendar days)
    SELECT 'QC07', 'DimDate Missing Days', 0.0, CAST(DATEDIFF(DAY, MIN(full_date), MAX(full_date)) + 1 - COUNT(*) AS DECIMAL(18,2))
    FROM dbo.DimDate

    UNION ALL
    -- 8. DimTime complete 24-hour second coverage
    SELECT 'QC08', 'DimTime Total Seconds', 86400.0, CAST(COUNT(*) AS DECIMAL(18,2))
    FROM dbo.DimTime

    UNION ALL
    -- 9. FactSales amount match vs Staging (Quantity * Price)
    SELECT 'QC09', 'FactSales vs Staging Sales Diff', 0.0,
           CAST(ABS((SELECT SUM(sales_amount) FROM dbo.FactSales)
                  - (SELECT SUM(transaction_qty * unit_price) FROM stg.vCoffeeShopSalesTyped)) AS DECIMAL(18,2))

    UNION ALL
    -- 10. Store-level baseline verification (Astoria, Hell''s Kitchen, Lower Manhattan)
    SELECT 'QC10', 'Store Baseline Deviations', 0.0, CAST(COUNT(*) AS DECIMAL(18,2))
    FROM (VALUES ('Astoria', 50599, 70991, 232243.91),
                 ('Lower Manhattan', 47782, 71742, 230057.25),
                 ('Hell''s Kitchen', 50735, 71737, 236511.17)) AS b (store_location, transactions, units, sales)
    FULL OUTER JOIN
         (SELECT s.store_location, COUNT(*) AS transactions, SUM(f.transaction_qty) AS units, SUM(f.sales_amount) AS sales
          FROM dbo.FactSales AS f INNER JOIN dbo.DimStore AS s ON s.store_key = f.store_key
          GROUP BY s.store_location) AS a
      ON a.store_location = b.store_location
    WHERE a.store_location IS NULL OR b.store_location IS NULL
       OR a.transactions <> b.transactions OR a.units <> b.units OR a.sales <> b.sales
)
SELECT
    check_id,
    check_name,
    expected_value,
    actual_value,
    CASE WHEN actual_value = expected_value THEN 'PASS' ELSE 'FAIL' END AS status
FROM checks
ORDER BY check_id;
GO