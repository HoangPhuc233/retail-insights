"""The published CSV files must agree with each other."""

import pandas as pd
import pytest

from retail.pipeline import OUTPUTS, REPORTS


def read(name):
    return pd.read_csv(REPORTS / f"{name}.csv")


def test_files_exist_and_have_no_customer_ids():
    for name in OUTPUTS:
        assert "customer_id" not in read(name).columns


def test_revenue_is_the_same_everywhere():
    quality = read("quality").set_index("status")["amount"]
    net = quality["sale"] + quality["return"]
    monthly = read("monthly").query("market == 'All'")["net_revenue"].sum()
    assert monthly == pytest.approx(net, abs=1)
    assert read("countries")["net_revenue"].sum() == pytest.approx(net, abs=1)


def test_percentages():
    segments = read("segments")
    assert segments["pct_of_customers"].sum() == pytest.approx(100, abs=0.5)
    assert read("cohorts")["retention_pct"].between(0, 100).all()
