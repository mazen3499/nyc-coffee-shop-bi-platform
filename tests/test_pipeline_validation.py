"""Pytest entrypoint verifying SQL Star Schema logic and processed Parquet control totals."""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from tests.validate_sql_logic import main as run_sql_validation

ROOT = Path(__file__).resolve().parents[1]


def test_sql_logic_and_qc_gates() -> None:
    if not any((ROOT / "data" / "raw" / n).is_file() for n in ("Coffee Shop Sales.csv", "Coffee_Shop_Sales.csv")):
        import pytest

        pytest.skip("Raw CSV excluded via .gitignore; add raw CSV under data/raw/ to run SQL engine suite")
    assert run_sql_validation() == 0


def test_processed_parquet_control_totals() -> None:
    pq = ROOT / "data" / "processed" / "coffee_shop_sales_clean.parquet"
    assert pq.is_file(), "Processed parquet dataset is missing"
    df = pd.read_parquet(pq)
    assert len(df) == 149116
    assert int(df["transaction_qty"].sum()) == 214470
    assert round(float(df["sales_amount"].sum()), 2) == 698812.33
    assert set(df["day_type"].unique()) == {"Weekday", "Weekend"}
