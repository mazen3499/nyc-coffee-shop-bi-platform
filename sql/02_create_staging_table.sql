USE CoffeeShopAnalytics;
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

-- 1. Raw Staging Table (lands raw CSV data safely as text)
IF OBJECT_ID(N'stg.CoffeeShopSales', N'U') IS NULL
BEGIN
    CREATE TABLE stg.CoffeeShopSales
    (
        transaction_id    VARCHAR(20)  NULL,
        transaction_date  VARCHAR(20)  NULL,
        transaction_time  VARCHAR(20)  NULL,
        transaction_qty   VARCHAR(10)  NULL,
        store_id          VARCHAR(10)  NULL,
        store_location    VARCHAR(100) NULL,
        product_id        VARCHAR(10)  NULL,
        unit_price        VARCHAR(20)  NULL,
        product_category  VARCHAR(100) NULL,
        product_type      VARCHAR(100) NULL,
        product_detail    VARCHAR(200) NULL
    );
END
GO

-- 2. Audit Table for ETL Tracking
IF OBJECT_ID(N'etl.LoadAudit', N'U') IS NULL
BEGIN
    CREATE TABLE etl.LoadAudit
    (
        batch_id     INT IDENTITY(1, 1) NOT NULL,
        started_at   DATETIME2(0)   NOT NULL CONSTRAINT DF_LoadAudit_started_at DEFAULT SYSUTCDATETIME(),
        finished_at  DATETIME2(0)   NULL,
        status       VARCHAR(10)    NOT NULL CONSTRAINT DF_LoadAudit_status DEFAULT 'RUNNING',
        staged_rows  INT            NULL,
        fact_rows    INT            NULL,
        total_sales  DECIMAL(14, 2) NULL,
        run_by       SYSNAME        NOT NULL CONSTRAINT DF_LoadAudit_run_by DEFAULT SUSER_SNAME(),
        message      NVARCHAR(2000) NULL,
        CONSTRAINT PK_LoadAudit PRIMARY KEY CLUSTERED (batch_id),
        CONSTRAINT CK_LoadAudit_status CHECK (status IN ('RUNNING', 'SUCCEEDED', 'FAILED'))
    );
END
GO

-- 3. Typed View (casts data, handles date style 1 mm/dd/yy, and generates surrogate keys)
CREATE OR ALTER VIEW stg.vCoffeeShopSalesTyped
AS
WITH converted AS
(
    SELECT
        TRY_CONVERT(INT,           s.transaction_id)               AS transaction_id,
        TRY_CONVERT(DATE,          s.transaction_date, 1)          AS sale_date,
        TRY_CONVERT(TIME(0),       s.transaction_time)             AS sale_time,
        TRY_CONVERT(SMALLINT,      s.transaction_qty)              AS transaction_qty,
        TRY_CONVERT(INT,           s.store_id)                     AS store_id,
        NULLIF(LTRIM(RTRIM(s.store_location)), '')                AS store_location,
        TRY_CONVERT(INT,           s.product_id)                   AS product_id,
        TRY_CONVERT(DECIMAL(8, 2), s.unit_price)                   AS unit_price,
        NULLIF(LTRIM(RTRIM(s.product_category)), '')              AS product_category,
        NULLIF(LTRIM(RTRIM(s.product_type)), '')                  AS product_type,
        NULLIF(LTRIM(RTRIM(s.product_detail)), '')                AS product_detail,
        CASE
            WHEN CHARINDEX('.', LTRIM(RTRIM(s.unit_price))) > 0
             AND LEN(LTRIM(RTRIM(s.unit_price))) - CHARINDEX('.', LTRIM(RTRIM(s.unit_price))) > 2
            THEN 1 ELSE 0
        END                                                        AS price_has_extra_decimals
    FROM stg.CoffeeShopSales AS s
)
SELECT
    c.transaction_id,
    c.sale_date,
    c.sale_time,
    c.transaction_qty,
    c.store_id,
    c.store_location,
    c.product_id,
    c.unit_price,
    c.product_category,
    c.product_type,
    c.product_detail,
    c.price_has_extra_decimals,
    YEAR(c.sale_date) * 10000 + MONTH(c.sale_date) * 100 + DAY(c.sale_date) AS date_key,
    DATEPART(HOUR, c.sale_time) * 10000 + DATEPART(MINUTE, c.sale_time) * 100 + DATEPART(SECOND, c.sale_time) AS time_key
FROM converted AS c;
GO

-- 4. Sample verification
SELECT TOP (5) * FROM stg.vCoffeeShopSalesTyped ORDER BY transaction_id;
GO