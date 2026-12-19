"""python -m retail : download the data, run the SQL, save the reports."""

import time

from . import load, pipeline


def main() -> None:
    start = time.perf_counter()
    print("1/3 data (the first run downloads 45 MB and reads Excel: a few minutes)")
    load.download()
    load.to_parquet()
    print("2/3 SQL")
    con = pipeline.build()
    print("3/3 reports")
    pipeline.save(con)
    for table in ("quality", "segments", "backtest"):
        print(f"\n{table}\n{con.sql(f'select * from {table}').df().to_string(index=False)}")
    print(f"\nDone in {time.perf_counter() - start:.0f}s. Next: streamlit run dashboard.py")


if __name__ == "__main__":
    main()
