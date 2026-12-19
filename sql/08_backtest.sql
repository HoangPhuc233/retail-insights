-- Do the segments mean anything? "customers" is built for a past date, then we look
-- at who really bought in the next 90 days. The segments never see those 90 days.
create or replace table backtest as
with bought as (
    select distinct customer_id
    from product_lines
    where status = 'sale'
      and invoice_date >= getvariable('as_of')::date
      and invoice_date < getvariable('as_of')::date + interval 90 day
)
select
    segment,
    count(*) as customers,
    count(bought.customer_id) as bought_next_90_days,
    round(100.0 * count(bought.customer_id) / count(*), 1) as pct_bought
from customers left join bought using (customer_id)
group by segment
order by pct_bought desc;
