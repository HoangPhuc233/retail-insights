import pandas as pd
import pytest

from retail.pipeline import build

Y1, Y2 = "Year 2009-2010", "Year 2010-2011"

# invoice, code, description, quantity, date, price, customer, country, sheet
ROWS = [
    ("1001", "11111", "CUP", 10, "2010-01-05", 2.0, 1, "United Kingdom", Y1),
    ("1001", "11111", "CUP", 10, "2010-01-05", 2.0, 1, "United Kingdom", Y1),      # exact duplicate
    ("1001", "22222a", "BAG", 1, "2010-01-05", 5.0, 1, "United Kingdom", Y1),      # small letter
    ("1002", "22222A", "BAG", 4, "2010-02-10", 5.0, 1, "United Kingdom", Y1),
    ("1003", "11111", "CUP", 5, "2010-02-11", 2.0, 2, "France", Y1),
    ("1003", "POST", "POSTAGE", 1, "2010-02-11", 18.0, 2, "France", Y1),           # not a product
    ("C1004", "11111", "CUP", -2, "2010-03-01", 2.0, 2, "France", Y1),             # return
    ("1005", "11111", "damaged", -7, "2010-03-02", 0.0, None, "United Kingdom", Y1),  # no price
    ("1006", "11111", "CUP", 1, "2010-12-03", 2.0, 3, "United Kingdom", Y1),
    ("1006", "11111", "CUP", 1, "2010-12-03", 2.0, 3, "United Kingdom", Y2),       # sheet overlap
    ("1007", "33333", "JAR", 1000, "2010-12-20", 1.0, 4, "United Kingdom", Y2),    # typing mistake...
    ("C1008", "33333", "JAR", -1000, "2010-12-20", 1.0, 4, "United Kingdom", Y2),  # ...cancelled
    ("1009", "11111", "CUP", 3, "2011-01-02", 2.0, 1, "United Kingdom", Y2),       # last month: not complete
]
COLS = ["invoice", "stock_code", "description", "quantity", "invoice_date", "price", "customer_id", "country", "sheet"]


@pytest.fixture(scope="session")
def con():
    frame = pd.DataFrame(ROWS, columns=COLS)
    frame["invoice_date"] = pd.to_datetime(frame["invoice_date"])
    frame["customer_id"] = frame["customer_id"].astype("Int64")
    frame.insert(0, "row_id", range(1, len(frame) + 1))
    return build(frame)


@pytest.fixture(scope="session")
def rows(con):
    def query(sql):
        return con.execute(sql).fetchall()
    return query
