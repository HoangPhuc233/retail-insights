"""Download the UCI "Online Retail II" file and convert it to Parquet."""

import io
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
ROOT = Path(__file__).resolve().parent.parent
ZIP_PATH = ROOT / "data" / "raw" / "online_retail_ii.zip"
PARQUET_PATH = ROOT / "data" / "raw.parquet"

COLUMNS = {
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "price",
    "Customer ID": "customer_id",
    "Country": "country",
}


def download(path: Path = ZIP_PATH) -> Path:
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(".part")  # a broken download never looks finished
    urllib.request.urlretrieve(URL, part)
    part.replace(path)
    return path


def tidy(frame: pd.DataFrame, sheet: str) -> pd.DataFrame:
    """Rename columns and fix types. No rows are removed here."""
    frame = frame.rename(columns=COLUMNS)[list(COLUMNS.values())].copy()
    for col in ("invoice", "stock_code", "description", "country"):
        text = frame[col].astype("string").str.strip()
        frame[col] = text.mask(text == "")
    frame["customer_id"] = frame["customer_id"].astype("Int64")
    frame["invoice_date"] = pd.to_datetime(frame["invoice_date"])
    frame["sheet"] = sheet
    return frame


def to_parquet(zip_path: Path = ZIP_PATH, out: Path = PARQUET_PATH) -> Path:
    """Reading Excel is slow (about a minute or two), so do it only once."""
    if out.exists():
        return out
    with zipfile.ZipFile(zip_path) as archive:
        name = next(n for n in archive.namelist() if n.endswith(".xlsx"))
        book = io.BytesIO(archive.read(name))
    sheets = pd.read_excel(book, sheet_name=None, dtype={"Invoice": str, "StockCode": str, "Description": str})
    frame = pd.concat([tidy(f, name) for name, f in sheets.items()], ignore_index=True)
    frame.insert(0, "row_id", range(1, len(frame) + 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(out, index=False)
    return out
