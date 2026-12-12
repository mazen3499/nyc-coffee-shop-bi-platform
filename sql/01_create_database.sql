USE master;
GO

-- 1. Create database if it does not exist
IF DB_ID(N'CoffeeShopAnalytics') IS NULL
BEGIN
    CREATE DATABASE CoffeeShopAnalytics;
    ALTER DATABASE CoffeeShopAnalytics SET RECOVERY SIMPLE;
    PRINT N'Created database CoffeeShopAnalytics.';
END
ELSE
    PRINT N'Database CoffeeShopAnalytics already exists.';
GO

-- 2. Switch context
USE CoffeeShopAnalytics;
GO

-- 3. Create staging and ETL schemas
IF SCHEMA_ID(N'stg') IS NULL EXEC (N'CREATE SCHEMA stg AUTHORIZATION dbo;');
IF SCHEMA_ID(N'etl') IS NULL EXEC (N'CREATE SCHEMA etl AUTHORIZATION dbo;');
GO

-- 4. Verification
SELECT name AS schema_name
FROM sys.schemas
WHERE name IN (N'stg', N'etl', N'dbo')
ORDER BY name;
GO