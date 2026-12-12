-- =============================================================================
-- 02b_bulk_insert_staging.sql
-- Loads raw CSV data into stg.CoffeeShopSales prior to running 05_load_data.sql.
-- Execute in SQLCMD mode (SSMS: Query -> SQLCMD Mode, or sqlcmd CLI) after
-- 02_create_staging_table.sql. Override CsvPath if running from another host.
-- =============================================================================
:setvar CsvPath "C:\path\to\nyc-coffee-shop-bi-platform\data\raw\Coffee Shop Sales.csv"

USE CoffeeShopAnalytics;
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
SET NOCOUNT ON;
GO

IF OBJECT_ID(N'stg.CoffeeShopSales', N'U') IS NULL
    THROW 50000, N'stg.CoffeeShopSales does not exist. Run 02_create_staging_table.sql first.', 1;

TRUNCATE TABLE stg.CoffeeShopSales;

BULK INSERT stg.CoffeeShopSales
FROM '$(CsvPath)'
WITH
(
    FIRSTROW        = 2,
    FIELDTERMINATOR = ',',
    ROWTERMINATOR   = '0x0d0a',
    CODEPAGE        = '65001',
    TABLOCK
);

DECLARE @loaded_rows INT;
SELECT @loaded_rows = COUNT(*) FROM stg.CoffeeShopSales;

IF @loaded_rows <> 149116
BEGIN
    DECLARE @msg NVARCHAR(200) = CONCAT(N'Unexpected staging row count: ', @loaded_rows, N' (expected 149116).');
    THROW 50008, @msg, 1;
END

SELECT @loaded_rows AS staged_rows;
GO
