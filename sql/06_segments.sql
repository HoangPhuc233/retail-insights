create or replace table segments as
select
    segment,
    count(*) as customers,
    round(100.0 * count(*) / sum(count(*)) over (), 1) as pct_of_customers,
    round(sum(net_revenue), 2) as net_revenue,
    round(100 * sum(net_revenue) / sum(sum(net_revenue)) over (), 1) as pct_of_revenue,
    median(recency_days) as median_recency_days,
    median(orders) as median_orders
from customers
group by segment
order by net_revenue desc;
