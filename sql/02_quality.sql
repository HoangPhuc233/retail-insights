-- How many rows got each status? The counts must add up to the raw file.
create or replace table quality as
select
    status,
    count(*) as row_count,
    round(100.0 * count(*) / sum(count(*)) over (), 2) as pct_of_rows,
    round(sum(amount), 2) as amount
from lines
group by status
order by row_count desc;
