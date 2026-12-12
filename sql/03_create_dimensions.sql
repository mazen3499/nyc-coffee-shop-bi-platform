USE CoffeeShopAnalytics;
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO

-- 1. DimDate
IF OBJECT_ID(N'dbo.DimDate', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimDate
    (
        date_key            INT         NOT NULL,   -- YYYYMMDD
        full_date           DATE        NOT NULL,
        calendar_year       SMALLINT    NOT NULL,
        calendar_quarter    TINYINT     NOT NULL,
        month_number        TINYINT     NOT NULL,
        month_name          VARCHAR(10) NOT NULL,
        year_month          CHAR(7)     NOT NULL,   -- YYYY-MM
        day_of_month        TINYINT     NOT NULL,
        day_of_week_number  TINYINT     NOT NULL,   -- ISO: Monday = 1 ... Sunday = 7
        day_of_week_name    VARCHAR(10) NOT NULL,
        is_weekend          BIT         NOT NULL,   -- Saturday and Sunday
        week_start_date     DATE        NOT NULL,   -- Monday of the week
        CONSTRAINT PK_DimDate PRIMARY KEY CLUSTERED (date_key),
        CONSTRAINT UQ_DimDate_full_date UNIQUE (full_date)
    );
END
GO

-- 2. DimTime
IF OBJECT_ID(N'dbo.DimTime', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimTime
    (
        time_key         INT         NOT NULL,      -- HHMMSS
        time_value       TIME(0)     NOT NULL,
        hour_24          TINYINT     NOT NULL,
        minute_number    TINYINT     NOT NULL,
        second_number    TINYINT     NOT NULL,
        hour_label       CHAR(5)     NOT NULL,      -- HH:00
        day_period       VARCHAR(10) NOT NULL,
        day_period_sort  TINYINT     NOT NULL,      -- 1 Morning ... 4 Evening
        CONSTRAINT PK_DimTime PRIMARY KEY CLUSTERED (time_key),
        CONSTRAINT UQ_DimTime_time_value UNIQUE (time_value)
    );
END
GO

-- 3. DimStore
IF OBJECT_ID(N'dbo.DimStore', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimStore
    (
        store_key       INT IDENTITY(1, 1) NOT NULL,
        store_id        INT                NOT NULL,       
        store_location  VARCHAR(50)        NOT NULL,
        CONSTRAINT PK_DimStore PRIMARY KEY CLUSTERED (store_key),
        CONSTRAINT UQ_DimStore_store_id UNIQUE (store_id)
    );
END
GO

-- 4. DimProduct
IF OBJECT_ID(N'dbo.DimProduct', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.DimProduct
    (
        product_key       INT IDENTITY(1, 1) NOT NULL,
        product_id        INT                NOT NULL,    
        product_category  VARCHAR(50)        NOT NULL,
        product_type      VARCHAR(50)        NOT NULL,
        product_detail    VARCHAR(100)       NOT NULL,
        CONSTRAINT PK_DimProduct PRIMARY KEY CLUSTERED (product_key),
        CONSTRAINT UQ_DimProduct_product_id UNIQUE (product_id)
    );
END
GO

-- 5. Stored Procedure to Populate DimDate
CREATE OR ALTER PROCEDURE etl.usp_PopulateDimDate
    @FromDate DATE,
    @ToDate   DATE
AS
BEGIN
    SET NOCOUNT ON;

    IF @FromDate IS NULL OR @ToDate IS NULL OR @FromDate > @ToDate
        THROW 50010, N'usp_PopulateDimDate needs a valid start and end date.', 1;

    WITH calendar_days AS
    (
        SELECT @FromDate AS full_date
        UNION ALL
        SELECT DATEADD(DAY, 1, full_date) FROM calendar_days WHERE full_date < @ToDate
    ),
    with_weekday AS
    (
        SELECT
            full_date,
            (DATEDIFF(DAY, CAST('1900-01-01' AS DATE), full_date) % 7) + 1 AS day_of_week_number
        FROM calendar_days
    )
    INSERT INTO dbo.DimDate
        (date_key, full_date, calendar_year, calendar_quarter, month_number, month_name, year_month,
         day_of_month, day_of_week_number, day_of_week_name, is_weekend, week_start_date)
    SELECT
        YEAR(w.full_date) * 10000 + MONTH(w.full_date) * 100 + DAY(w.full_date),
        w.full_date,
        YEAR(w.full_date),
        DATEPART(QUARTER, w.full_date),
        MONTH(w.full_date),
        CASE MONTH(w.full_date)
            WHEN 1 THEN 'January'   WHEN 2 THEN 'February' WHEN 3 THEN 'March'     WHEN 4 THEN 'April'
            WHEN 5 THEN 'May'       WHEN 6 THEN 'June'     WHEN 7 THEN 'July'      WHEN 8 THEN 'August'
            WHEN 9 THEN 'September' WHEN 10 THEN 'October' WHEN 11 THEN 'November' ELSE 'December'
        END,
        CONCAT(YEAR(w.full_date), '-', RIGHT(CONCAT('0', MONTH(w.full_date)), 2)),
        DAY(w.full_date),
        w.day_of_week_number,
        CASE w.day_of_week_number
            WHEN 1 THEN 'Monday' WHEN 2 THEN 'Tuesday'  WHEN 3 THEN 'Wednesday' WHEN 4 THEN 'Thursday'
            WHEN 5 THEN 'Friday' WHEN 6 THEN 'Saturday' ELSE 'Sunday'
        END,
        CASE WHEN w.day_of_week_number >= 6 THEN 1 ELSE 0 END,
        DATEADD(DAY, 1 - w.day_of_week_number, w.full_date)
    FROM with_weekday AS w
    WHERE NOT EXISTS (SELECT 1 FROM dbo.DimDate AS d WHERE d.full_date = w.full_date)
    OPTION (MAXRECURSION 0);
END
GO

-- 6. Populate DimTime (All 86,400 seconds of the day)
IF NOT EXISTS (SELECT 1 FROM dbo.DimTime)
BEGIN
    WITH seconds_of_day AS
    (
        SELECT 0 AS second_of_day
        UNION ALL
        SELECT second_of_day + 1 FROM seconds_of_day WHERE second_of_day < 86399
    ),
    clock AS
    (
        SELECT DATEADD(SECOND, second_of_day, CAST('00:00:00' AS TIME(0))) AS time_value
        FROM seconds_of_day
    ),
    parts AS
    (
        SELECT
            time_value,
            DATEPART(HOUR, time_value)   AS h,
            DATEPART(MINUTE, time_value) AS m,
            DATEPART(SECOND, time_value) AS s
        FROM clock
    )
    INSERT INTO dbo.DimTime
        (time_key, time_value, hour_24, minute_number, second_number, hour_label, day_period, day_period_sort)
    SELECT
        h * 10000 + m * 100 + s,
        time_value,
        h,
        m,
        s,
        CONCAT(RIGHT(CONCAT('0', h), 2), ':00'),
        CASE WHEN h < 11 THEN 'Morning' WHEN h < 14 THEN 'Midday' WHEN h < 18 THEN 'Afternoon' ELSE 'Evening' END,
        CASE WHEN h < 11 THEN 1         WHEN h < 14 THEN 2        WHEN h < 18 THEN 3          ELSE 4         END
    FROM parts
    OPTION (MAXRECURSION 0);
END
GO

-- 7. Populate DimDate for the dataset range (2023-01-01 to 2023-06-30)
EXEC etl.usp_PopulateDimDate @FromDate = '2023-01-01', @ToDate = '2023-06-30';
GO

-- 8. Verification
SELECT
    (SELECT COUNT(*) FROM dbo.DimTime)    AS dim_time_rows,
    (SELECT COUNT(*) FROM dbo.DimDate)    AS dim_date_rows,
    (SELECT COUNT(*) FROM dbo.DimStore)   AS dim_store_rows,
    (SELECT COUNT(*) FROM dbo.DimProduct) AS dim_product_rows;
GO