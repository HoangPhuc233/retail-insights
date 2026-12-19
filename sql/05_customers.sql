-- RFM: Recency (days since the last order), Frequency (orders), Monetary (net revenue).
-- Uses only rows before the variable "as_of", so it can also be run for a past date.
create or replace table customers as
with rfm as (
    select
        customer_id,
        date_diff('day', max(invoice_date) filter (where status = 'sale')::date,
                  getvariable('as_of')::date) as recency_days,
        count(distinct invoice) filter (where status = 'sale') as orders,
        round(sum(amount), 2) as net_revenue
    from product_lines
    where customer_id is not null and invoice_date < getvariable('as_of')::date
    group by customer_id
)
select
    *,
    case
        when recency_days > 365 then 'Lost'
        when recency_days > 90 and orders >= 2 then 'At risk'
        when recency_days > 90 then 'One-time'
        when orders >= 5 then 'Loyal'
        when orders >= 2 then 'Regular'
        else 'New'
    end as segment
from rfm
where orders > 0;  -- a customer with only returns bought before the data starts
