"""Pytest entrypoint verifying SQL Star Schema logic and processed dataset parity."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from tests.validate_sql_logic import main as run_sql_validation

ROOT = Path(__file__).resolve().parents[1]


def test_sql_logic_and_qc_gates() -> None:
    raw_csv = ROOT / "data" / "raw" / "Coffee Shop Sales.csv"
    assert raw_csv.is_file(), "Tracked raw CSV data/raw/Coffee Shop Sales.csv is missing"
    assert run_sql_validation() == 0


def test_processed_parquet_and_csv_control_totals() -> None:
    pq = ROOT / "data" / "processed" / "coffee_shop_sales_clean.parquet"
    csv = ROOT / "data" / "processed" / "coffee_shop_sales_clean.csv"
    assert pq.is_file(), "Processed parquet dataset is missing"
    assert csv.is_file(), "Processed clean CSV dataset is missing"

    df_pq = pd.read_parquet(pq)
    df_csv = pd.read_csv(csv)

    assert list(df_pq.columns) == list(df_csv.columns) and len(df_pq.columns) == 26
    for df in (df_pq, df_csv):
        assert len(df) == 149116
        assert int(df["transaction_qty"].sum()) == 214470
        assert round(float(df["sales_amount"].sum()), 2) == 698812.33
        assert set(df["day_type"].unique()) == {"Weekday", "Weekend"}
        assert (df["product_detail"].astype(str) != df["product_detail"].astype(str).str.strip()).sum() == 0
