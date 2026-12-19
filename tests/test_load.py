import pandas as pd

from retail.load import COLUMNS, tidy


def test_tidy_trims_text_and_keeps_every_row():
    raw = pd.DataFrame([[" 1001 ", "11111", "  ", 1, "2010-01-05", 2.0, 17850.0, "France"],
                        ["1002", "11111", "CUP ", 1, "2010-01-05", 2.0, None, "France"]], columns=list(COLUMNS))
    out = tidy(raw, "s")
    assert len(out) == 2
    assert out["invoice"][0] == "1001"
    assert pd.isna(out["description"][0]) and out["description"][1] == "CUP"
    assert out["customer_id"][0] == 17850 and pd.isna(out["customer_id"][1])
