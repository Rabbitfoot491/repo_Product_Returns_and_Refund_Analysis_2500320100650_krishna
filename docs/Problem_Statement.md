# Problem Statement — Product Returns and Refund Analysis (P1)

## Problem (3 sentences)

Online and store shoppers return a large share of what they buy, and every
return costs the business twice: once in lost sales and again in inspection,
restocking and refund processing. The business does not currently know which
products, categories, regions or reasons drive most returns, how much money
refunds actually take out of sales, or how long customers wait for their money
back. Without that evidence, it keeps stocking the same problem products,
paying the same refunds, and disappointing the same customers.

## Measurable objectives

1. Measure the overall return rate — both returned lines / order lines and
   orders with a return / all orders — and the refund amount as a percentage
   of gross sales, for the full year 2025, with Python and SQL totals agreeing
   exactly.
2. Rank return rates by category, region and product (products with at least
   20 order lines) and identify the top 5 return reasons with their share of
   all returns and their refund cost.
3. Track the monthly return trend across 2025, including the month-on-month
   change in returned lines (SQL `LAG` window function).
4. Report every data-quality problem found and fixed — duplicates, missing
   values, invalid dates/quantities and orphan returns (returns with no
   matching order line) — with a row count for each rule in
   `reports/data_quality_log.csv`.

## Business questions

1. What is our overall return rate, and how much of gross sales do refunds consume?
2. Which categories and regions return the most, and why?
3. Which are the top 5 return reasons, and how much refund money does each cause?
4. Which individual products have the highest return rates (minimum 20 order lines)?
5. How does the return rate change month by month, and how long do customers
   wait on average between ordering and returning?
