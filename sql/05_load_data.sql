USE CoffeeShopAnalytics;
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

-- 1. ETL Stored Procedure: Staging -> Dimensions & Fact
CREATE OR ALTER PROCEDURE etl.usp_LoadWarehouse
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    DECLARE @batch_id    INT,
            @staged_rows INT,
            @fact_rows   INT,
            @bad_rows    INT,
            @total_sales DECIMAL(14, 2),
            @from_date   DATE,
            @to_date     DATE;

    -- Start audit log
    INSERT INTO etl.LoadAudit (status) VALUES ('RUNNING');
    SET @batch_id = SCOPE_IDENTITY();

    BEGIN TRY
        -- Validation 1: Verify Staging data and DimTime completeness
        SELECT @staged_rows = COUNT(*) FROM stg.CoffeeShopSales;
        IF @staged_rows = 0
            THROW 50001, N'stg.CoffeeShopSales is empty. Run BULK INSERT first.', 1;

        IF (SELECT COUNT(*) FROM dbo.DimTime) <> 86400
            THROW 50006, N'dbo.DimTime is incomplete (expected 86,400 rows).', 1;

        -- Validation 2: Ensure all rows convert cleanly without constraint violations
        SELECT @bad_rows = COUNT(*)
        FROM stg.vCoffeeShopSalesTyped
        WHERE transaction_id IS NULL OR sale_date IS NULL OR sale_time IS NULL 
           OR transaction_qty IS NULL OR store_id IS NULL OR product_id IS NULL 
           OR unit_price IS NULL OR transaction_qty <= 0 OR unit_price <= 0 
           OR price_has_extra_decimals = 1 OR sale_date < '2000-01-01';

        IF @bad_rows > 0
            THROW 50002, N'Data contains invalid values or broken business rules.', 1;

        -- Validation 3: Check uniqueness and attribute consistency
        IF EXISTS (SELECT 1 FROM stg.vCoffeeShopSalesTyped GROUP BY transaction_id HAVING COUNT(*) > 1)
            THROW 50003, N'Duplicate transaction_id found in staging.', 1;

        IF EXISTS (SELECT 1 FROM stg.vCoffeeShopSalesTyped GROUP BY store_id HAVING COUNT(DISTINCT store_location) > 1)
            THROW 50004, N'Inconsistent store_location per store_id.', 1;

        IF EXISTS (SELECT 1 FROM stg.vCoffeeShopSalesTyped GROUP BY product_id
                   HAVING COUNT(DISTINCT product_category) > 1 OR COUNT(DISTINCT product_type) > 1 OR COUNT(DISTINCT product_detail) > 1)
            THROW 50005, N'Inconsistent product details per product_id.', 1;

        -- Begin Atomic Load Transaction
        BEGIN TRANSACTION;

        -- A. DimStore (SCD Type 1)
        INSERT INTO dbo.DimStore (store_id, store_location)
        SELECT DISTINCT t.store_id, t.store_location
        FROM stg.vCoffeeShopSalesTyped AS t
        WHERE NOT EXISTS (SELECT 1 FROM dbo.DimStore AS d WHERE d.store_id = t.store_id);

        UPDATE d
        SET d.store_location = t.store_location
        FROM dbo.DimStore AS d
        JOIN (SELECT DISTINCT store_id, store_location FROM stg.vCoffeeShopSalesTyped) AS t
          ON d.store_id = t.store_id
        WHERE d.store_location <> t.store_location;

        -- B. DimProduct (SCD Type 1)
        INSERT INTO dbo.DimProduct (product_id, product_category, product_type, product_detail)
        SELECT DISTINCT t.product_id, t.product_category, t.product_type, t.product_detail
        FROM stg.vCoffeeShopSalesTyped AS t
        WHERE NOT EXISTS (SELECT 1 FROM dbo.DimProduct AS d WHERE d.product_id = t.product_id);

        UPDATE d
        SET d.product_category = t.product_category,
            d.product_type     = t.product_type,
            d.product_detail   = t.product_detail
        FROM dbo.DimProduct AS d
        JOIN (SELECT DISTINCT product_id, product_category, product_type, product_detail FROM stg.vCoffeeShopSalesTyped) AS t
          ON d.product_id = t.product_id
        WHERE d.product_category <> t.product_category
           OR d.product_type     <> t.product_type
           OR d.product_detail   <> t.product_detail;

        -- C. DimDate: Ensure date range exists
        SELECT @from_date = DATEFROMPARTS(YEAR(MIN(sale_date)), 1, 1),
               @to_date   = DATEFROMPARTS(YEAR(MAX(sale_date)), 12, 31)
        FROM stg.vCoffeeShopSalesTyped;
        
        EXEC etl.usp_PopulateDimDate @FromDate = @from_date, @ToDate = @to_date;

        -- D. FactSales: Reload fact records
        DELETE FROM dbo.FactSales;

        INSERT INTO dbo.FactSales
            (transaction_id, date_key, time_key, store_key, product_key, transaction_qty, unit_price, sales_amount)
        SELECT
            t.transaction_id, t.date_key, t.time_key, s.store_key, p.product_key,
            t.transaction_qty, t.unit_price,
            CAST(t.transaction_qty * t.unit_price AS DECIMAL(10, 2))
        FROM stg.vCoffeeShopSalesTyped AS t
        INNER JOIN dbo.DimStore   AS s ON s.store_id   = t.store_id
        INNER JOIN dbo.DimProduct AS p ON p.product_id = t.product_id;

        SET @fact_rows = @@ROWCOUNT;

        -- Integrity assertion
        IF @fact_rows <> @staged_rows
            THROW 50007, N'FactSales row count mismatch with staging. Rolled back.', 1;

        SELECT @total_sales = SUM(sales_amount) FROM dbo.FactSales;

        COMMIT TRANSACTION;

        -- Log success
        UPDATE etl.LoadAudit
        SET status       = 'SUCCEEDED', 
            finished_at  = SYSUTCDATETIME(),
            staged_rows  = @staged_rows, 
            fact_rows    = @fact_rows, 
            total_sales  = @total_sales
        WHERE batch_id   = @batch_id;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;

        UPDATE etl.LoadAudit
        SET status      = 'FAILED', 
            finished_at = SYSUTCDATETIME(), 
            staged_rows = @staged_rows,
            message     = LEFT(ERROR_MESSAGE(), 2000)
        WHERE batch_id  = @batch_id;

        THROW;
    END CATCH
END;
GO
USE CoffeeShopAnalytics;
GO

EXEC etl.usp_LoadWarehouse;
GO

SELECT TOP (1) 
    batch_id, started_at, finished_at, status, 
    staged_rows, fact_rows, total_sales, message
FROM etl.LoadAudit
ORDER BY batch_id DESC;
GO