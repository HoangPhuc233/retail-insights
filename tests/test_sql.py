"""Small hand-made data, so every expected number can be checked by hand."""


def test_every_row_has_one_status(rows):
    assert dict(rows("select status, count(*) from lines group by 1")) == {
        "sale": 7, "return": 2, "exact_duplicate": 1, "sheet_overlap": 1, "not_a_product": 1, "no_price": 1,
    }
    assert rows("select sum(row_count) from quality") == rows("select count(*) from raw")


def test_monthly_revenue(rows):
    got = rows("""select strftime(month, '%Y-%m'), gross_revenue, returns, net_revenue, orders
                  from monthly where market = 'All' order by 1""")
    assert got[0] == ("2010-01", 25, 0, 25, 1)     # 10 x 2 + 1 x 5, duplicate not counted
    assert got[1] == ("2010-02", 30, 0, 30, 2)     # postage not counted
    assert ("2010-12", 1002, 1000, 2, 2) in got    # overlap counted once, cancelled order removed


def test_a_month_with_only_returns_is_kept(rows):
    march = rows("select gross_revenue, returns, net_revenue, orders from monthly where market = 'All' and month = '2010-03-01'")
    assert march == [(0, 4, -4, 0)]


def test_markets_add_up(rows):
    assert rows("""select month from monthly group by month
                   having abs(sum(net_revenue) filter (where market = 'All')
                            - sum(net_revenue) filter (where market <> 'All')) > 0.01""") == []


def test_last_month_is_marked_incomplete(rows):
    assert rows("select distinct strftime(month, '%Y-%m') from monthly where not is_complete") == [("2011-01",)]


def test_stock_codes_ignore_letter_case(rows):
    assert rows("select net_units from products where market = 'All' and stock_code = '22222A'") == [(5,)]


def test_cancelled_order_is_not_a_top_product(rows):
    assert rows("select gross_rank from products where market = 'All' and stock_code = '33333'") == [(1,)]
    assert rows("select stock_code from products where market = 'All' and net_rank = 1") == [("11111",)]


def test_customers(rows):
    got = {c: rest for c, *rest in rows("select customer_id, recency_days, orders, net_revenue, segment from customers")}
    assert got[1] == [1, 3, 51, "Regular"]         # orders 1001, 1002, 1009
    assert got[2] == [326, 1, 6, "One-time"]       # 10 bought, 4 returned
    assert got[3][3] == "New"


def test_backtest_never_uses_the_future(rows):
    # as_of - 90 days = 2010-10-05: only customers 1 and 2 existed, and 1 bought again
    assert rows("select sum(customers), sum(bought_next_90_days) from backtest") == [(2, 1)]


def test_cohorts(rows):
    assert rows("select months_later, customers, retention_pct from cohorts where cohort = '2010-01-01' order by 1") == [
        (0, 1, 100.0), (1, 1, 100.0),              # the order in the incomplete month is not used
    ]
