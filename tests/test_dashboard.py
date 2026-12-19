from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "dashboard.py")


@pytest.mark.parametrize("market", ["All", "UK", "International"])
def test_dashboard_runs_for_every_market(market):
    app = AppTest.from_file(APP, default_timeout=30)
    app.run()
    app.segmented_control[0].set_value(market).run()
    assert not app.exception
    assert len(app.metric) == 4
