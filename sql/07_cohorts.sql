-- Of the customers who first bought in month X, how many bought again N months later?
create or replace table cohorts as
with active as (   -- one row per customer and month with an order, complete months only
    select distinct customer_id, month
    from product_lines
    where status = 'sale' and customer_id is not null
      and month < (select date_trunc('month', max(invoice_date)) from lines)
),
first_month as (
    select customer_id, min(month) as cohort from active group by customer_id
),
counts as (
    select cohort, date_diff('month', cohort, month) as months_later, count(*) as customers
    from active join first_month using (customer_id)
    group by all
)
select
    cohort, months_later, customers,
    first_value(customers) over (partition by cohort order by months_later) as cohort_size,
    round(100.0 * customers / first_value(customers) over (partition by cohort order by months_later), 1) as retention_pct
from counts
order by cohort, months_later;
