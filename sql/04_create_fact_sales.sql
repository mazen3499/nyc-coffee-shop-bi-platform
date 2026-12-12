USE CoffeeShopAnalytics;
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

-- 1. Create FactSales Table
IF OBJECT_ID(N'dbo.FactSales', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.FactSales
    (
        transaction_id   INT            NOT NULL,
        date_key         INT            NOT NULL,
        time_key         INT            NOT NULL,
        store_key        INT            NOT NULL,
        product_key      INT            NOT NULL,
        transaction_qty  SMALLINT       NOT NULL,
        unit_price       DECIMAL(8, 2)  NOT NULL,
        sales_amount     DECIMAL(10, 2) NOT NULL,
        CONSTRAINT PK_FactSales PRIMARY KEY CLUSTERED (transaction_id),
        CONSTRAINT FK_FactSales_DimDate    FOREIGN KEY (date_key)    REFERENCES dbo.DimDate (date_key),
        CONSTRAINT FK_FactSales_DimTime    FOREIGN KEY (time_key)    REFERENCES dbo.DimTime (time_key),
        CONSTRAINT FK_FactSales_DimStore   FOREIGN KEY (store_key)   REFERENCES dbo.DimStore (store_key),
        CONSTRAINT FK_FactSales_DimProduct FOREIGN KEY (product_key) REFERENCES dbo.DimProduct (product_key),
        CONSTRAINT CK_FactSales_qty          CHECK (transaction_qty > 0),
        CONSTRAINT CK_FactSales_price        CHECK (unit_price > 0),
        CONSTRAINT CK_FactSales_sales_amount CHECK (sales_amount = transaction_qty * unit_price)
    );
END
GO

-- 2. Create Nonclustered Indexes with Included Columns
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_FactSales_date_key' AND object_id = OBJECT_ID(N'dbo.FactSales'))
    CREATE NONCLUSTERED INDEX IX_FactSales_date_key
        ON dbo.FactSales (date_key) INCLUDE (transaction_qty, sales_amount);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_FactSales_time_key' AND object_id = OBJECT_ID(N'dbo.FactSales'))
    CREATE NONCLUSTERED INDEX IX_FactSales_time_key
        ON dbo.FactSales (time_key) INCLUDE (transaction_qty, sales_amount);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_FactSales_store_key' AND object_id = OBJECT_ID(N'dbo.FactSales'))
    CREATE NONCLUSTERED INDEX IX_FactSales_store_key
        ON dbo.FactSales (store_key) INCLUDE (transaction_qty, sales_amount);
GO

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_FactSales_product_key' AND object_id = OBJECT_ID(N'dbo.FactSales'))
    CREATE NONCLUSTERED INDEX IX_FactSales_product_key
        ON dbo.FactSales (product_key) INCLUDE (transaction_qty, sales_amount);
GO

-- 3. Verification: Indexes and Foreign Keys
SELECT i.name AS index_name, i.type_desc, i.is_primary_key
FROM sys.indexes AS i
WHERE i.object_id = OBJECT_ID(N'dbo.FactSales')
ORDER BY i.index_id;

SELECT fk.name AS foreign_key_name, OBJECT_NAME(fk.referenced_object_id) AS references_table
FROM sys.foreign_keys AS fk
WHERE fk.parent_object_id = OBJECT_ID(N'dbo.FactSales')
ORDER BY fk.name;
GO