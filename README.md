# Retail Insights

SQL analysis and a dashboard for a UK online gift shop: 1,067,371 invoice lines from December 2009 to December 2011 ([UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)).

![Dashboard](docs/dashboard.png)

## What the data says

| Question | Answer |
|---|---|
| Is the shop growing? | A little: net revenue is £9.33M in the last 12 complete months, +1.9%. The UK is flat (-0.1%); other countries grew 14.1%. |
| When does it sell most? | September to November make 37% of net revenue. |
| Who brings the money? | "Loyal" customers (5+ orders, last one within 90 days) are 27.5% of known customers and 74.8% of their revenue. |
| Do new customers come back? | About 21% order again in the month after their first order (groups from January 2010 on). |
| Who should get a "come back" email? | "At risk": 1,011 customers with 2+ orders but none for 91 to 365 days. They spent £1.8M before. |

## Problems found in the data

Every raw row gets one status in [`01_lines.sql`](sql/01_lines.sql), so no row disappears without a reason.

| Status | Rows | What it is |
|---|---:|---|
| `sale` | 1,003,357 | used |
| `return` | 17,915 | used, subtracted from sales |
| `sheet_overlap` | 22,523 | 1-9 December 2010 is in both Excel sheets |
| `exact_duplicate` | 11,812 | the same line twice in one invoice |
| `no_price` | 5,963 | stock corrections and free items |
| `not_a_product` | 5,801 | postage, bank fees, vouchers, tests |

Two of these change the answers:

- **Overlap.** Without removing repeated rows, sales for December 2010 are £1.19M and not £0.78M: 53% too high.
- **Typing mistakes.** One order of 80,995 pieces was cancelled 12 minutes later. By gross sales that product is number 4 of all products; by net revenue it is worth £0.

## Testing the customer segments

The segments use simple rules that I chose, so I checked them. I built them with data up to 90 days before the end, then counted who really bought in those 90 days:

| Segment | Customers | Bought in the next 90 days |
|---|---:|---:|
| Loyal | 1,153 | 80.3% |
| Regular | 525 | 52.2% |
| New | 214 | 49.5% |
| At risk | 1,659 | 43.2% |
| One-time | 751 | 21.6% |
| Lost | 954 | 10.9% |

The order makes sense, but "Regular" and "New" behave almost the same. These 90 days are also the busy season, so the percentages would be lower in spring.

## Run it

Python 3.12. The dashboard works right after cloning, because the small result tables are in `reports/`:

```
pip install -r requirements.txt
streamlit run dashboard.py
```

To rebuild everything from the original file (45 MB download, then a few minutes the first time and a few seconds after that):

```
python -m retail
python -m pytest
```

## How it works

```
Excel (2 sheets) -> Parquet -> DuckDB, 8 SQL files -> reports/*.csv -> Streamlit
```

| File | SQL used |
|---|---|
| `01_lines.sql` | CTE, `ROW_NUMBER` to find duplicates, `CASE` |
| `02_quality.sql` | percent of total with a window function |
| `03_monthly.sql` | `GROUPING SETS`, `FILTER`, `LAG` for the year before |
| `04_products.sql` | `RANK` by gross and by net revenue |
| `05_customers.sql`, `06_segments.sql` | RFM: recency, frequency, monetary |
| `07_cohorts.sql` | self-join and `FIRST_VALUE` for retention |
| `08_backtest.sql` | `LEFT JOIN` with later orders |

The SQL tests use 13 hand-made rows, so every expected number can be checked by hand.

## Limits

- 13.6% of net revenue has no customer number. It counts in revenue, but not in segments or retention.
- The data starts in December 2009, so older customers look like new ones in that month.
- Exact duplicates are treated as mistakes. Some could be real; they are 1.1% of the rows.
- Returns count in the month they were made, not in the month of the sale.
- There is no cost data, so this is revenue and not profit.

Data: Chen, D. (2012). *Online Retail II*. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D (CC BY 4.0). Built with help from Claude Code.
