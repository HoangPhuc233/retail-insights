-- Revenue per month, for each market and for all markets together.
-- Net revenue = sales minus returns. A return counts in the month it was made.
create or replace table monthly as
with totals as (
    select
        month,
        coalesce(market, 'All') as market,
        coalesce(sum(amount) filter (where status = 'sale'), 0) as gross_revenue,
        coalesce(-sum(amount) filter (where status = 'return'), 0) as returns,
        count(distinct invoice) filter (where status = 'sale') as orders,
        count(distinct customer_id) filter (where status = 'sale') as known_customers
    from product_lines
    group by grouping sets ((month, market), (month))
)
select
    month,
    market,
    round(gross_revenue, 2) as gross_revenue,
    round(returns, 2) as returns,
    round(gross_revenue - returns, 2) as net_revenue,
    orders,
    known_customers,
    round(gross_revenue / nullif(orders, 0), 2) as avg_order_value,
    -- the same month one year before; only right because no month is missing
    round(100 * ((gross_revenue - returns)
        / lag(gross_revenue - returns, 12) over (partition by market order by month) - 1), 1) as yoy_pct,
    month < (select date_trunc('month', max(invoice_date)) from lines) as is_complete
from totals
order by market, month;
