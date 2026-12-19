-- Top products in each market, ranked by net revenue.
create or replace table products as
with totals as (
    select
        coalesce(market, 'All') as market,
        stock_code,
        mode(description) filter (where status = 'sale') as product,
        sum(amount) filter (where status = 'sale') as gross_revenue,
        sum(amount) as net_revenue,
        sum(quantity) as net_units
    from product_lines
    group by grouping sets ((market, stock_code), (stock_code))
)
select
    market, stock_code, product,
    round(gross_revenue, 2) as gross_revenue,
    round(net_revenue, 2) as net_revenue,
    net_units,
    rank() over (partition by market order by gross_revenue desc) as gross_rank,
    rank() over (partition by market order by net_revenue desc) as net_rank
from totals
where gross_revenue > 0
order by market, net_rank;

create or replace table countries as
select
    country,
    round(sum(amount), 2) as net_revenue,
    count(distinct invoice) filter (where status = 'sale') as orders,
    round(100 * sum(amount) / sum(sum(amount)) over (), 2) as pct_of_revenue
from product_lines
group by country
order by net_revenue desc;
