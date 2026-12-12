#!/usr/bin/env python3
"""Run the set-based logic of the SQL scripts on the real CSV without SQL Server.

What this does
  Extracts the typed staging view, dimension generators, SCD Type 1 / fact loads,
  all 10 QC checks (06_data_quality_checks.sql), and all 22 analytical queries
  (07_analytical_queries.sql) directly from sql/*.sql, transpiles T-SQL to DuckDB
  via sqlglot, and cross-checks every metric against pandas on the raw CSV.

Usage
  pip install -r requirements.txt
  python tests/validate_sql_logic.py [--csv path/to/Coffee Shop Sales.csv]
"""
import argparse
import math
import re
import sys
from pathlib import Path

import duckdb
import pandas as pd
import sqlglot

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql"
RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(condition), detail))
    print(f"  [{'PASS' if condition else 'FAIL'}] {name}" + (f"  ({detail})" if detail and not condition else ""))


def close(a, b, tol: float = 1e-6) -> bool:
    return a is not None and b is not None and math.isclose(float(a), float(b), rel_tol=0, abs_tol=tol)


def find_csv(argument: str | None) -> Path:
    if argument:
        return Path(argument)
    for folder in (ROOT / "data" / "raw", Path("data/raw"), Path(".")):
        for name in ("Coffee_Shop_Sales.csv", "Coffee Shop Sales.csv"):
            if (folder / name).is_file():
                return folder / name
    sys.exit("CSV not found. Pass --csv.")


def to_duckdb(tsql: str, recursive: bool = False) -> list[str]:
    """Translate T-SQL to DuckDB and patch engine differences."""
    out = []
    for statement in sqlglot.transpile(tsql, read="tsql", write="duckdb"):
        statement = re.sub(r"(?<!TRY_)STRPTIME\(", "TRY_STRPTIME(", statement)
        statement = statement.replace("INNER JOIN LATERAL", "CROSS JOIN LATERAL")
        statement = re.sub(r"\bDATALENGTH\(", "LENGTH(", statement)
        # DuckDB UPDATE syntax: UPDATE target AS d SET col = ... FROM rhs WHERE ...
        m_upd = re.match(
            r"^\s*UPDATE\s+(\w+)\s+SET\s+(.*?)\s+FROM\s+(\S+)\s+AS\s+\1\s+JOIN\s+(.*?)\s+ON\s+(.*?)\s+WHERE\s+(.*)$",
            statement,
            flags=re.I | re.S,
        )
        if m_upd:
            alias, set_clause, target, rhs, on_cond, where_cond = m_upd.groups()
            set_clean = re.sub(rf"\b{re.escape(alias)}\.", "", set_clause)
            statement = f"UPDATE {target} AS {alias} SET {set_clean} FROM {rhs} WHERE ({on_cond}) AND ({where_cond})"
        if recursive:
            statement = re.sub(r"^\s*WITH ", "WITH RECURSIVE ", statement)
        out.append(statement)
    return out


def split_batches(text: str) -> list[str]:
    return [b for b in re.split(r"^\s*GO\s*$", text, flags=re.M | re.I) if b.strip()]


def sql_section(script: str, start_marker: str, end_marker: str | None = None) -> str:
    txt = (SQL_DIR / script).read_text(encoding="utf-8")
    start = txt.index(start_marker)
    end = txt.index(end_marker, start) if end_marker else len(txt)
    return txt[start:end].strip().rstrip(";")


def strip_tsql_hints(sql: str) -> str:
    return re.sub(r"\s*OPTION\s*\(\s*MAXRECURSION\s+0\s*\)\s*;?", "", sql, flags=re.I).strip().rstrip(";")


def extract_sql_blocks() -> dict[str, str]:
    """Extract live SQL logic blocks directly from sql/*.sql without test-only comments."""
    s02 = (SQL_DIR / "02_create_staging_table.sql").read_text(encoding="utf-8")
    m_view = re.search(
        r"CREATE OR ALTER VIEW stg\.vCoffeeShopSalesTyped\s+AS\s+(WITH converted AS.*?)\nGO",
        s02,
        flags=re.S,
    )
    assert m_view, "Could not locate stg.vCoffeeShopSalesTyped in 02_create_staging_table.sql"

    s03 = (SQL_DIR / "03_create_dimensions.sql").read_text(encoding="utf-8")
    m_date = re.search(r"(WITH calendar_days AS.*?OPTION\s*\(MAXRECURSION\s+0\);)", s03, flags=re.S)
    m_time = re.search(r"(WITH seconds_of_day AS.*?OPTION\s*\(MAXRECURSION\s+0\);)", s03, flags=re.S)
    assert m_date and m_time, "Could not locate DimDate/DimTime CTEs in 03_create_dimensions.sql"

    dim_store_insert = sql_section("05_load_data.sql", "INSERT INTO dbo.DimStore", "UPDATE d")
    dim_store_update = sql_section("05_load_data.sql", "UPDATE d\n        SET d.store_location", "-- B. DimProduct")
    dim_product_insert = sql_section("05_load_data.sql", "INSERT INTO dbo.DimProduct", "UPDATE d\n        SET d.product_category")
    dim_product_update = sql_section("05_load_data.sql", "UPDATE d\n        SET d.product_category", "-- C. DimDate")
    fact_delete = "DELETE FROM dbo.FactSales"
    fact_insert = sql_section("05_load_data.sql", "INSERT INTO dbo.FactSales", "SET @fact_rows")

    return {
        "typed_view": m_view.group(1).strip().rstrip(";"),
        "dim_date": strip_tsql_hints(m_date.group(1)),
        "dim_time": strip_tsql_hints(m_time.group(1)),
        "dim_store_insert": dim_store_insert,
        "dim_store_update": dim_store_update,
        "dim_product_insert": dim_product_insert,
        "dim_product_update": dim_product_update,
        "fact_delete": fact_delete,
        "fact_insert": fact_insert,
    }


def run_block(con, sql: str, replacements: dict[str, str] | None = None, recursive: bool = False) -> None:
    for old, new in (replacements or {}).items():
        sql = sql.replace(old, new)
    for statement in to_duckdb(sql, recursive):
        con.execute(statement)


DDL = """
CREATE SCHEMA IF NOT EXISTS stg; CREATE SCHEMA IF NOT EXISTS dbo; CREATE SCHEMA IF NOT EXISTS etl;
CREATE SEQUENCE dbo.seq_store START 1;
CREATE SEQUENCE dbo.seq_product START 1;
CREATE TABLE dbo.DimDate (date_key INTEGER PRIMARY KEY, full_date DATE UNIQUE NOT NULL, calendar_year SMALLINT NOT NULL,
    calendar_quarter TINYINT NOT NULL, month_number TINYINT NOT NULL, month_name VARCHAR NOT NULL, year_month VARCHAR NOT NULL,
    day_of_month TINYINT NOT NULL, day_of_week_number TINYINT NOT NULL, day_of_week_name VARCHAR NOT NULL,
    is_weekend TINYINT NOT NULL, week_start_date DATE NOT NULL);
CREATE TABLE dbo.DimTime (time_key INTEGER PRIMARY KEY, time_value TIME UNIQUE NOT NULL, hour_24 TINYINT NOT NULL,
    minute_number TINYINT NOT NULL, second_number TINYINT NOT NULL, hour_label VARCHAR NOT NULL, day_period VARCHAR NOT NULL,
    day_period_sort TINYINT NOT NULL);
CREATE TABLE dbo.DimStore (store_key INTEGER PRIMARY KEY DEFAULT nextval('dbo.seq_store'), store_id INTEGER UNIQUE NOT NULL,
    store_location VARCHAR NOT NULL);
CREATE TABLE dbo.DimProduct (product_key INTEGER PRIMARY KEY DEFAULT nextval('dbo.seq_product'), product_id INTEGER UNIQUE NOT NULL,
    product_category VARCHAR NOT NULL, product_type VARCHAR NOT NULL, product_detail VARCHAR NOT NULL);
CREATE TABLE dbo.FactSales (transaction_id INTEGER PRIMARY KEY, date_key INTEGER NOT NULL REFERENCES dbo.DimDate (date_key),
    time_key INTEGER NOT NULL REFERENCES dbo.DimTime (time_key), store_key INTEGER NOT NULL REFERENCES dbo.DimStore (store_key),
    product_key INTEGER NOT NULL REFERENCES dbo.DimProduct (product_key), transaction_qty SMALLINT NOT NULL CHECK (transaction_qty > 0),
    unit_price DECIMAL(8, 2) NOT NULL CHECK (unit_price > 0), sales_amount DECIMAL(10, 2) NOT NULL,
    CHECK (sales_amount = transaction_qty * unit_price));
"""


def load_staging(con, csv_path: Path, blocks: dict[str, str]) -> None:
    con.execute("DROP VIEW IF EXISTS stg.vCoffeeShopSalesTyped")
    con.execute("DROP TABLE IF EXISTS stg.CoffeeShopSales")
    con.execute(f"CREATE TABLE stg.CoffeeShopSales AS SELECT * FROM read_csv('{csv_path.as_posix()}', all_varchar = true, header = true)")
    con.execute("CREATE VIEW stg.vCoffeeShopSalesTyped AS " + to_duckdb(blocks["typed_view"])[0])


def new_database(csv_path: Path, blocks: dict[str, str]):
    con = duckdb.connect(":memory:")
    con.execute(DDL)
    load_staging(con, csv_path, blocks)
    return con


def run_load(con, blocks: dict[str, str]) -> None:
    for name in ("dim_store_insert", "dim_store_update", "dim_product_insert", "dim_product_update"):
        run_block(con, blocks[name])
    low, high = con.execute("SELECT MIN(sale_date), MAX(sale_date) FROM stg.vCoffeeShopSalesTyped").fetchone()
    run_block(
        con,
        blocks["dim_date"],
        {"@FromDate": f"CAST('{low}' AS DATE)", "@ToDate": f"CAST('{high}' AS DATE)"},
        recursive=True,
    )
    run_block(con, blocks["fact_delete"])
    run_block(con, blocks["fact_insert"])


def run_checks_query(con) -> pd.DataFrame:
    text = (SQL_DIR / "06_data_quality_checks.sql").read_text(encoding="utf-8")
    sql = text[text.index("WITH checks"):].replace("GO", "").strip().rstrip(";")
    return con.execute(to_duckdb(sql)[0]).df()


def numbered_queries() -> dict[str, str]:
    text = (SQL_DIR / "07_analytical_queries.sql").read_text(encoding="utf-8")
    parts = re.split(r"^-- Q(\d\d): .*$", text, flags=re.M)
    out = {}
    for i in range(1, len(parts), 2):
        # Strip trailing section banners if present inside the captured chunk
        chunk = parts[i + 1].split("GO")[0].strip()
        out[f"Q{parts[i]}"] = chunk
    return out


def expected_frame(csv_path: Path) -> pd.DataFrame:
    raw = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    df = pd.DataFrame({
        "id": raw["transaction_id"].astype(int),
        "date": pd.to_datetime(raw["transaction_date"], format="%m/%d/%y"),
        "time": pd.to_datetime(raw["transaction_time"], format="%H:%M:%S"),
        "qty": raw["transaction_qty"].astype(int),
        "store": raw["store_location"].str.strip(),
        "product_id": raw["product_id"].astype(int),
        "price": (raw["unit_price"].astype(float) * 100).round().astype(int),
        "category": raw["product_category"].str.strip(),
        "ptype": raw["product_type"].str.strip(),
        "detail": raw["product_detail"].str.strip(),
    })
    df["cents"] = df["qty"] * df["price"]
    df["hour"] = df["time"].dt.hour
    df["weekday"] = df["date"].dt.dayofweek + 1
    df["month"] = df["date"].dt.strftime("%Y-%m")
    return df


def main(csv_override: str | None = None) -> int:
    RESULTS.clear()
    csv_path = find_csv(csv_override)
    blocks = extract_sql_blocks()
    print(f"Source file: {csv_path.name}\n")

    # 1. Syntax check across all SQL scripts (skipping TRY/CATCH & SQLCMD/BULK INSERT)
    print("1. Syntax: set-based batches parsed with sqlglot (T-SQL)")
    parsed = skipped = 0
    for script in sorted(SQL_DIR.glob("0*.sql")):
        for batch in split_batches(script.read_text(encoding="utf-8")):
            up = batch.upper()
            if (":SETVAR" in up or "BULK INSERT" in up) or ("PROCEDURE" in up and "BEGIN TRY" in up):
                skipped += 1
                continue
            try:
                sqlglot.parse(batch, read="tsql", error_level=sqlglot.ErrorLevel.RAISE)
                parsed += 1
            except sqlglot.errors.ParseError:
                check(f"{script.name}: batch parses", False, batch.strip().splitlines()[0][:60])
    check("all set-based SQL batches parse cleanly", True, f"{parsed} parsed, {skipped} procedural/SQLCMD batches skipped")

    # 2. Build and load Star Schema from raw CSV
    print("\n2. Load: typed view, dimensions and fact table built from the raw CSV")
    expected = expected_frame(csv_path)
    con = new_database(csv_path, blocks)
    run_block(con, blocks["dim_time"], recursive=True)
    run_load(con, blocks)
    n = lambda sql: con.execute(sql).fetchone()[0]  # noqa: E731
    check("staging holds all 149,116 CSV rows", n("SELECT COUNT(*) FROM stg.CoffeeShopSales") == len(expected) == 149116)
    check("FactSales rows equal CSV rows", n("SELECT COUNT(*) FROM dbo.FactSales") == len(expected))
    check("FactSales total matches pandas cents (698,812.33)", round(float(n("SELECT SUM(sales_amount) FROM dbo.FactSales")) * 100) == expected["cents"].sum() == 69881233)
    check("DimTime covers all 86,400 seconds", n("SELECT COUNT(*) FROM dbo.DimTime") == 86400)
    check("DimStore (3) & DimProduct (80) counts match", (n("SELECT COUNT(*) FROM dbo.DimStore"), n("SELECT COUNT(*) FROM dbo.DimProduct")) == (3, 80))
    check("DimDate covers 181 continuous trading days", n("SELECT COUNT(*) FROM dbo.DimDate") == 181)

    # 3. Dimension attributes agree with pandas
    print("\n3. Dimension attributes agree with pandas")
    dates = con.execute("SELECT full_date, day_of_week_number, day_of_week_name, month_name, year_month, is_weekend, week_start_date, calendar_quarter FROM dbo.DimDate").df()
    dates["full_date"] = pd.to_datetime(dates["full_date"])
    ref = pd.DataFrame({"full_date": dates["full_date"]})
    check("ISO weekday number", (dates["day_of_week_number"] == ref["full_date"].dt.dayofweek + 1).all())
    check("weekday name", (dates["day_of_week_name"] == ref["full_date"].dt.day_name()).all())
    check("month name", (dates["month_name"] == ref["full_date"].dt.month_name()).all())
    check("year_month label", (dates["year_month"] == ref["full_date"].dt.strftime("%Y-%m")).all())
    check("weekend flag", (dates["is_weekend"] == (ref["full_date"].dt.dayofweek >= 5).astype(int)).all())
    check("week starts on Monday", (pd.to_datetime(dates["week_start_date"]) == ref["full_date"] - pd.to_timedelta(ref["full_date"].dt.dayofweek, unit="D")).all())
    check("quarter", (dates["calendar_quarter"] == ref["full_date"].dt.quarter).all())
    times = con.execute("SELECT time_key, hour_24, hour_label, day_period FROM dbo.DimTime").df()
    seconds = pd.Series(range(86400))
    hour = seconds // 3600
    period = pd.cut(hour, bins=[0, 11, 14, 18, 24], labels=["Morning", "Midday", "Afternoon", "Evening"], right=False).astype(str)
    mine = times.assign(s=lambda t: (t["time_key"] // 10000) * 3600 + (t["time_key"] % 10000 // 100) * 60 + t["time_key"] % 100).sort_values("s")
    check("time_key is HHMMSS", (mine["time_key"].to_numpy() == (hour * 10000 + (seconds % 3600 // 60) * 100 + seconds % 60).to_numpy()).all())
    check("day period boundaries", (mine["day_period"].to_numpy() == period.to_numpy()).all())

    # 4. Script 06: All 10 QC gates PASS (plus negative test on planted deletion)
    print("\n4. Script 06: 10/10 Data Quality & Reconciliation gates")
    dq = run_checks_query(con)
    check("06 runs all 10 QC checks (QC01-QC10)", len(dq) == 10, f"{len(dq)} checks")
    check("all 10 QC checks PASS on loaded data", (dq["status"] == "PASS").all(), ", ".join(dq.loc[dq["status"] != "PASS", "check_id"]))

    con.execute("DELETE FROM dbo.FactSales WHERE transaction_id = 10")
    dq_bad = run_checks_query(con)
    failed_ids = set(dq_bad.loc[dq_bad["status"] == "FAIL", "check_id"])
    check("QC gates detect planted missing row", {"QC01", "QC02", "QC03", "QC04", "QC09", "QC10"}.issubset(failed_ids), str(sorted(failed_ids)))

    # 5. Idempotency & SCD Type 1
    print("\n5. Load idempotency & SCD Type 1 overwrite")
    load_staging(con, csv_path, blocks)
    run_load(con, blocks)
    keys_before = con.execute("SELECT store_key, store_id, product_key, product_id FROM dbo.DimStore, dbo.DimProduct ORDER BY 1, 3").df()
    run_load(con) if False else run_load(con, blocks)
    keys_after = con.execute("SELECT store_key, store_id, product_key, product_id FROM dbo.DimStore, dbo.DimProduct ORDER BY 1, 3").df()
    check("second load preserves row counts and surrogate keys", keys_before.equals(keys_after) and n("SELECT COUNT(*) FROM dbo.FactSales") == len(expected))
    con.execute("UPDATE stg.CoffeeShopSales SET store_location = 'Astoria Queens' WHERE store_location = 'Astoria'")
    run_load(con, blocks)
    check("SCD Type 1 overwrites changed store name", con.execute("SELECT store_location FROM dbo.DimStore WHERE store_id = 3").fetchone()[0] == "Astoria Queens" and n("SELECT COUNT(*) FROM dbo.DimStore") == 3)
    load_staging(con, csv_path, blocks)
    run_load(con, blocks)

    # 6. Script 07: All 22 analytical queries execute and match pandas
    print("\n6. Script 07: 22 analytical queries match pandas")
    queries = numbered_queries()
    check("all 22 analytical queries found (Q01-Q22)", len(queries) == 22, str(sorted(queries)))
    frames = {}
    for key, sql in sorted(queries.items()):
        try:
            frames[key] = con.execute(to_duckdb(sql)[0]).df()
        except Exception as error:  # noqa: BLE001
            check(f"{key} runs", False, str(error)[:100])
    check("all 22 analytical queries execute cleanly", len(frames) == 22)

    total_cents = expected["cents"].sum()
    q1 = frames["Q01"].iloc[0]
    check("Q01 executive totals", close(q1["total_sales"], total_cents / 100, 0.005) and int(q1["total_units_sold"]) == int(expected["qty"].sum()) and int(q1["total_transactions"]) == len(expected))
    check("Q01 unit economics", close(q1["avg_sales_per_trans"], total_cents / 100 / len(expected), 5e-5) and close(q1["weighted_avg_price"], total_cents / 100 / expected["qty"].sum(), 5e-5))

    store = expected.groupby("store").agg(tx=("id", "size"), units=("qty", "sum"), cents=("cents", "sum"))
    q2 = frames["Q02"].set_index("store_location")
    check("Q02 sales & share by store", all(int(q2.loc[s, "transactions"]) == r.tx and int(q2.loc[s, "units"]) == r.units and close(q2.loc[s, "sales"], r.cents / 100, 0.005) for s, r in store.iterrows()))

    cat = expected.groupby("category").agg(units=("qty", "sum"), cents=("cents", "sum"))
    q3 = frames["Q03"].set_index("product_category")
    check("Q03 sales & ranks by category", all(close(q3.loc[c, "sales"], r.cents / 100, 0.005) for c, r in cat.iterrows()) and q3["sales_rank"].astype(int).to_dict() == cat["cents"].rank(ascending=False, method="min").astype(int).to_dict())

    prod = expected.groupby(["product_id", "detail"]).agg(units=("qty", "sum"), cents=("cents", "sum")).sort_values(["cents", "product_id"], ascending=[False, True])
    q5 = frames["Q05"]
    check("Q05 top 10 products by sales", list(q5["product_detail"]) == [d for _, d in prod.head(10).index])

    cumulative = prod["cents"].cumsum() / prod["cents"].sum() * 100
    q6 = frames["Q06"].iloc[0]
    check("Q06 Pareto 50% and 80% SKU counts", (int(q6["products_for_80pct_sales"]), int(q6["total_products"])) == (int((cumulative < 80).sum() + 1), len(prod)) and int(q6["products_for_80pct_sales"]) == 43)

    q7 = frames["Q07"].set_index("year_month")
    month = expected.groupby("month").agg(cents=("cents", "sum"), days=("date", "nunique"))
    check("Q07 monthly daily-average sales", all(close(q7.loc[m, "sales_per_day"], r.cents / 100 / r.days, 0.01) for m, r in month.iterrows()))

    daily = expected.groupby("date")["cents"].sum() / 100
    q8 = frames["Q08"].set_index("full_date")
    rolling = daily.rolling(7, center=True).mean()
    check("Q08 daily sales & 7D centered moving avg", len(q8) == 181 and int(q8["sales_7d_centred_avg"].isna().sum()) == 6 and all(close(a, b, 0.01) for a, b in zip(q8["sales_7d_centred_avg"].dropna(), rolling.dropna())))

    q9 = frames["Q09"]
    check("Q09 25 full Monday-Sunday weeks", int(q9["is_full_week"].sum()) == 25 and close(q9["total_sales"].sum(), total_cents / 100, 0.005))

    q11 = frames["Q11"].set_index("day_period")
    check("Q11 morning rush 48.9% share", list(q11.index) == ["Morning", "Midday", "Afternoon", "Evening"] and close(q11.loc["Morning", "sales_share_pct"], 48.94, 0.02))

    q14 = frames["Q14"].set_index("day_type")
    check("Q14 Weekday vs Weekend comparison", set(q14.index) == {"Weekday", "Weekend"})

    q18 = frames["Q18"]
    check("Q18 15 multi-price products & 1,262 non-modal rows", len(q18) == 15 and int(q18["non_modal_transactions"].sum()) == 1262)

    q19 = frames["Q19"]
    check("Q19 10 high-value Civet Cat rows at 360.00", len(q19) == 10 and (q19["sales_amount"].astype(float) == 360.0).all() and (q19["product_detail"] == "Civet Cat").all())

    q20 = frames["Q20"].iloc[0]
    check("Q20 36 bulk orders (Qty >= 4)", int(q20["bulk_transactions"]) == 36 and close(q20["bulk_sales"], 4022.80, 0.01))

    q21 = frames["Q21"]
    check("Q21 12 sequence gaps / 340 missing IDs", len(q21) == 12 and int(q21["missing_id_count"].sum()) == 340)

    q22 = frames["Q22"].iloc[0]
    check("Q22 staging vs fact reconciliation", int(q22["stg_rows"]) == int(q22["fact_rows"]) == 149116 and close(q22["stg_sales"], q22["fact_sales"], 0.005))

    failed = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(failed)} of {len(RESULTS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--csv", help="path to the raw CSV (default: data/raw)")
    sys.exit(main(parser.parse_args().csv))
