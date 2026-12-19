-- Give every raw row exactly one status, so that nothing disappears silently.
-- The CASE is read from top to bottom: the first rule that matches wins.
create or replace table lines as
with marked as (
    select
        *,
        -- The two Excel sheets overlap: 1-9 December 2010 is in both.
        sheet = 'Year 2010-2011'
            and invoice in (select invoice from raw where sheet = 'Year 2009-2010') as is_overlap
    from raw
),
numbered as (
    select
        *,
        row_number() over (
            partition by is_overlap, invoice, stock_code, description, quantity,
                         invoice_date, price, customer_id, country
            order by row_id
        ) as copy_number
    from marked
)
select
    row_id, invoice,
    upper(stock_code) as stock_code,  -- "85123a" and "85123A" are the same product
    description, quantity, price, customer_id, country, invoice_date,
    date_trunc('month', invoice_date)::date as month,
    case when country = 'United Kingdom' then 'UK' else 'International' end as market,
    quantity * price as amount,
    case
        when is_overlap then 'sheet_overlap'
        when copy_number > 1 then 'exact_duplicate'
        -- postage, fees, manual entries, vouchers, tests: real money, but not products
        when upper(stock_code) in ('POST', 'DOT', 'M', 'C2', 'C3', 'D', 'S', 'B', 'BANK CHARGES',
                                   'AMAZONFEE', 'CRUK', 'ADJUST', 'ADJUST2', 'GIFT')
             or stock_code like 'gift\_%' escape '\'
             or stock_code like 'TEST%' then 'not_a_product'
        when price <= 0 then 'no_price'
        when invoice like 'C%' and quantity < 0 then 'return'
        when invoice not like 'C%' and quantity > 0 then 'sale'
        else 'other'
    end as status
from numbered;

create or replace view product_lines as
select * from lines where status in ('sale', 'return');
