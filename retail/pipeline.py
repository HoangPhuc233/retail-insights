"""Run the SQL files in order and save small result tables as CSV."""

import datetime as dt
from pathlib import Path

import duckdb
import pandas as pd

from .load import PARQUET_PATH, ROOT

SQL_DIR = ROOT / "sql"
REPORTS = ROOT / "reports"
# No customer-level table here: only totals are saved and published.
OUTPUTS = ["quality", "monthly", "products", "countries", "segments", "cohorts", "backtest"]
TOP_PRODUCTS = 50


def run_sql(con: duckdb.DuckDBPyConnection, name: str, as_of: dt.date | None = None) -> None:
    if as_of:
        con.execute(f"set variable as_of = date '{as_of.isoformat()}'")
    con.execute((SQL_DIR / name).read_text(encoding="utf-8"))


def build(raw: pd.DataFrame | Path = PARQUET_PATH) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    if isinstance(raw, Path):
        raw = con.read_parquet(str(raw)).df()
    con.register("raw_frame", raw)
    con.execute("create table raw as select * from raw_frame")

    for name in ("01_lines.sql", "02_quality.sql", "03_monthly.sql", "04_products.sql"):
        run_sql(con, name)

    # "Today" is the day after the last row, not the real date.
    as_of = con.execute("select max(invoice_date)::date + 1 from lines").fetchall()[0][0]
    if isinstance(as_of, dt.datetime):
        as_of = as_of.date()
    run_sql(con, "05_customers.sql", as_of - dt.timedelta(days=90))
    run_sql(con, "08_backtest.sql")
    run_sql(con, "05_customers.sql", as_of)
    run_sql(con, "06_segments.sql")
    run_sql(con, "07_cohorts.sql")
    return con


def save(con: duckdb.DuckDBPyConnection, folder: Path = REPORTS) -> None:
    folder.mkdir(exist_ok=True)
    for table in OUTPUTS:
        where = f"where least(gross_rank, net_rank) <= {TOP_PRODUCTS}" if table == "products" else ""
        con.sql(f"select * from {table} {where}").df().to_csv(folder / f"{table}.csv", index=False, encoding="utf-8")
