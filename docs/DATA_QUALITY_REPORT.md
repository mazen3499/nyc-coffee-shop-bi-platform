# Data quality report

Dataset: `Coffee Shop Sales.csv` ([Coffee Shop Sales Dataset on Kaggle](https://www.kaggle.com/datasets/srisyra02/coffee-shop-sales-dataset), published by Srimathy Sivanessan under [CC0: Public Domain](https://creativecommons.org/publicdomain/zero/1.0/))
Audit date: 2026-10-15
Raw file modified: no

## Summary

The file is complete and consistent enough to analyze without removing or imputing any row. It has no missing values, no duplicate rows, and no invalid dates, times, quantities or prices. Seven findings need a handling rule or a stated assumption:

1. 340 `transaction_id` numbers are missing from the sequence.
2. Each row is one product, so a transaction here is a product line, and the file has no customer order identifier.
3. 15 products carry more than one `unit_price`.
4. One product name has a trailing space.
5. Monthly volume roughly doubles between January and June.
6. The three stores have different trading hours.
7. The CSV file itself does not state the currency; its Kaggle release credits Srimathy Sivanessan under CC0: Public Domain.

## Method

All 149,116 data rows were read as text first, so no value was converted silently. Each column was then parsed with a strict format and the failures were counted. Every figure in this report was recalculated from the file with Python 3.12.3 and pandas 3.0.2.

## File properties

| Property | Value |
|----------|-------|
| Size | 13,329,712 bytes |
| SHA-256 | `aace4bc1515b32384b08173e56c3717809def0125796ea97642d61f29350d620` |
| Format | Comma separated, one header row, no quoted fields |
| Encoding | ASCII, no byte order mark |
| Line ending | CRLF after every line except the last row, which has none |
| Records | 149,116 data rows, 11 fields on each of the 149,117 lines |

## Check results

| Area | Check | Result | Status |
|------|-------|--------|--------|
| Structure | Header matches the 11 expected column names | Yes | Pass |
| Structure | Fields per line | 11 on all 149,117 lines | Pass |
| Completeness | Blank or null-like values in any column | 0 | Pass |
| Uniqueness | Exact duplicate rows | 0 | Pass |
| Uniqueness | Duplicate `transaction_id` | 0 | Pass |
| Uniqueness | Continuous `transaction_id` sequence | 340 numbers missing between 1 and 149,456 | Note |
| Validity | Dates parse as `M/D/YY` | 149,116 of 149,116 | Pass |
| Validity | Times parse as `H:MM:SS` | 149,116 of 149,116 | Pass |
| Validity | Quantity greater than zero | Minimum 1 | Pass |
| Validity | Unit price greater than zero, at most two decimals | Minimum 0.80, no sub-cent values | Pass |
| Consistency | `store_id` and `store_location` map one to one | Yes | Pass |
| Consistency | `product_id` maps to one category, type and name | Yes | Pass |
| Consistency | One `unit_price` per `product_id` | 15 products have more than one | Note |
| Consistency | Text values without stray spaces or case variants | One product name has a trailing space (1,952 rows) | Note |
| Coverage | Every calendar day has rows | 181 of 181 | Pass |
| Coverage | Every store has rows every day | 543 of 543 store-days | Pass |
| Coverage | Products sold throughout the period | None starts or stops more than 14 days from the edges | Pass |

## Findings

### Grain and the meaning of a transaction

Each row holds one product and `transaction_id` is unique, so the grain is one row per `transaction_id` and one product per row.

29,260 combinations of store and timestamp appear on two or more rows. Together they hold 61,586 rows (41.3% of the file), with up to 7 rows in one group. In 28,908 of the groups every row is a different product. That pattern fits a customer buying several items with each item stored under its own `transaction_id`, but the file has no order number to confirm it. A further 743 rows (345 groups of two or three) are identical in every field except `transaction_id`, and 282 of those groups have consecutive IDs. They are kept, because two identical items sold in the same second are plausible.

Transaction count in this project therefore means the number of rows, and average sales per transaction means average sales per product line. If one store and timestamp combination were treated as one order there would be 116,790 orders, but that figure depends on the unconfirmed assumption above and is not used as the transaction count.

### Missing transaction_id numbers

IDs run from 1 to 149,456, so 149,456 numbers are expected and 149,116 are present. The 340 absent numbers form 12 runs. Rows are sorted by ID and the timestamp never decreases as the ID rises, so IDs follow time order.

Every run sits between the last record of one day and the first record of the next morning, a stretch of 9.4 to 10.2 hours with no recorded sales. None interrupts a trading day. The six largest runs (27 to 80 IDs) each follow the last record of the 6th of a month from January to June. The six small runs (2 to 4 IDs) follow records on the 29th or 30th of March, April, May and June.

| Missing IDs | Count | Last record before | First record after |
|-------------|-------|--------------------|--------------------|
| 3252 to 3280 | 29 | 2023-01-06 19:57:06 | 2023-01-07 06:08:57 |
| 20651 to 20677 | 27 | 2023-02-06 19:54:33 | 2023-02-07 06:07:22 |
| 37660 to 37709 | 50 | 2023-03-06 19:57:06 | 2023-03-07 06:08:57 |
| 53755 to 53756 | 2 | 2023-03-29 19:57:00 | 2023-03-30 06:02:19 |
| 54396 to 54397 | 2 | 2023-03-30 20:37:09 | 2023-03-31 06:03:44 |
| 59765 to 59823 | 59 | 2023-04-06 19:59:17 | 2023-04-07 06:08:57 |
| 79622 to 79625 | 4 | 2023-04-29 19:57:55 | 2023-04-30 06:08:17 |
| 86623 to 86702 | 80 | 2023-05-06 19:57:06 | 2023-05-07 06:08:57 |
| 112014 to 112017 | 4 | 2023-05-29 19:57:55 | 2023-05-30 06:06:24 |
| 113040 to 113043 | 4 | 2023-05-30 19:54:29 | 2023-05-31 06:00:00 |
| 120744 to 120818 | 75 | 2023-06-06 19:56:59 | 2023-06-07 06:07:22 |
| 148358 to 148361 | 4 | 2023-06-29 19:59:28 | 2023-06-30 06:01:09 |

The file does not say what these IDs were (voided or test entries, or rows removed before the file was shared). The missing rows cannot be recovered, so all totals describe the 149,116 rows present. The gaps are 0.23% of the ID range.

### Prices that differ within a product

15 of the 80 products have more than one `unit_price`. 1,262 rows (0.85%) carry a price other than the most frequent price of their product, and those rows hold 0.74% of calculated sales. Priced at each product's most frequent price instead, they would add 834.41 (0.12%) to total calculated sales.

| Product | Usual price | Other price | Rows | Where |
|---------|-------------|-------------|------|-------|
| Ouro Brasileiro shot (87) | 3.00 | 2.10 | 750 | Hell's Kitchen and Lower Manhattan, 97 dates |
| Ginger Scone (72) | 3.25 | 2.65 | 284 | Hell's Kitchen and Lower Manhattan, 63 dates |
| Ten bakery products (`product_id` 69 to 76, 78, 79) | 3.25 to 4.50 | 25% higher, rounded to the cent (for example 4.06 instead of 3.25) | 178 | Lower Manhattan only, 166 of the rows on the 9th of a month |
| Organic Decaf Blend (9) | 22.50 | 12.00, 23.00 or 28.00 | 29 | Lower Manhattan |
| I Need My Bean! T-shirt, Diner mug, Latte cup (81, 82, 83) | 28.00, 12.00 and 14.00 | 23.00 | 21 | Astoria |

The file has no discount, promotion or size field to explain these differences. They are small in value, but they mean `unit_price` is not a stable attribute of a product.

### Trailing space in a product name

`product_detail` for `product_id` 78 is Scottish Cream Scone followed by a space, on all 1,952 of its rows. Trimming leaves 80 distinct product names, so no products merge. Python and Power Query treat the padded and trimmed strings as different values, while SQL Server ignores trailing spaces in `=` comparisons. Trimming text columns at load keeps the three tools consistent.

### Dates, times and coverage

Dates are written `M/D/YY`. The first field runs from 1 to 6 and the second from 1 to 31, so the order is month then day, and 23 is the only year. All 181 days from 2023-01-01 (a Sunday) to 2023-06-30 (a Friday) have rows, in every store.

Rows per day average 823.8 (median 753), from 459 on 2023-01-29 to 1,343 on 2023-06-19. Rows per month rise from 17,314 in January and 16,359 in February to 33,527 in May and 35,352 in June. Months have 28 to 31 days, so comparisons between months should use daily averages.

Sunday to Friday each occur 26 times in the period and Saturday 25 times. 2023-01-01 belongs to ISO week 52 of 2022. With weeks starting on Monday, the first week has one day in the data and the last week (26 to 30 June) has five.

Times run from 06:00:00 to 20:59:32. Each store has its own trading window, taken from its first and last recorded sale:

| Store | First recorded sale | Last recorded sale |
|-------|---------------------|--------------------|
| Astoria | 07:00:00 | 19:59:54 |
| Hell's Kitchen | 06:30:10 | 20:59:32 |
| Lower Manhattan | 06:00:00 | 20:28:03 |

Hour 6 holds 4,594 rows and hour 20 holds 603. Astoria has no sales in either hour, Hell's Kitchen starts at 06:30 and Lower Manhattan ends at 20:28, so hourly comparisons across stores need to allow for the different windows.

Those are the extremes. On a typical day the last sale is at 19:57 in Astoria and in Hell's Kitchen and at 18:27 in Lower Manhattan (the median over 181 days), and after 19:00 Lower Manhattan averages about one sale a day.

### Quantity, price and extreme values

Quantity takes six values: 1 (87,159 rows), 2 (58,642), 3 (3,279), 4 (23), 6 (3) and 8 (10). About half of the rows in Coffee, Tea, Drinking Chocolate and Flavours have a quantity above 1, against 1.7% for Bakery.

Unit price runs from 0.80 to 45.00 with 41 distinct values (median 3.00, 95th percentile 4.50, 99th percentile 18.00). The calculated value of a row (`transaction_qty * unit_price`) has a median of 3.75, a mean of 4.69 and a maximum of 360.00.

A Tukey fence (third quartile plus 1.5 times the interquartile range) puts the upper limit for row value at 10.50. 3,273 rows (2.2%) exceed it and they hold 9.1% of calculated sales. They sit mainly in Coffee beans (1,619 rows) and Branded (747), the categories with the highest unit prices. The rest are in Coffee (378), Drinking Chocolate (182), Packaged Chocolate (148), Loose Tea (122) and Tea (77). Nothing marks them as errors: the prices are normal prices of the products and the quantities are whole numbers. They are treated as valid but unusual, and none is removed or clipped.

36 rows have a quantity of 4 or more and total 4,022.80 (0.58% of calculated sales). The ten largest rows in the file are 8-unit sales of Civet Cat beans (45.00 each, 360.00 per row), all at Hell's Kitchen. They stay in the data.

### Store and product consistency

Each `store_id` maps to one location and each location to one `store_id`. Each `product_id` maps to one category, one type and one name, each name to one `product_id`, and each type to one category. No text column has case variants.

79 of the 80 products are sold in all three stores. Ouro Brasileiro shot (`product_id` 87, 2,222 rows) is not sold at Astoria. Seven numbers between 1 and 87 never appear as a `product_id` (62, 66, 67, 68, 80, 85 and 86). Every product has sales within 14 days of both ends of the period, and the least frequent product sells on 76 of the 181 days.

### Text values and file format

All text is ASCII. The only special characters are the apostrophe in `Hell's Kitchen` and the `!` and `-` in `I Need My Bean! T-shirt`. No value contains a comma or a double quote, so the file uses no quoting. Apart from the product name above, no column has leading or trailing spaces or repeated inner spaces.

## Control totals

These values come straight from the raw file, before any cleaning. The calculated sales amount is the sum of `transaction_qty * unit_price`, computed in whole cents to avoid floating-point drift. The currency is not stated.

| Measure | Value |
|---------|-------|
| Rows | 149,116 |
| Distinct `transaction_id` | 149,116 |
| Stores | 3 |
| Products | 80 |
| Categories | 9 |
| Product types | 29 |
| Date range | 2023-01-01 to 2023-06-30 |
| Units sold | 214,470 |
| Calculated sales amount | 698,812.33 |
| Average calculated sales per row | 4.6864 |
| Average quantity per row | 1.4383 |
| Simple mean of `unit_price` | 3.3822 |
| Quantity-weighted average price | 3.2583 |

By store:

| Store ID | Location | Rows | Units | Calculated sales |
|----------|----------|------|-------|------------------|
| 3 | Astoria | 50,599 | 70,991 | 232,243.91 |
| 5 | Lower Manhattan | 47,782 | 71,742 | 230,057.25 |
| 8 | Hell's Kitchen | 50,735 | 71,737 | 236,511.17 |

By month:

| Month | Rows | Units | Calculated sales |
|-------|------|-------|------------------|
| 2023-01 | 17,314 | 24,870 | 81,677.74 |
| 2023-02 | 16,359 | 23,550 | 76,145.19 |
| 2023-03 | 21,229 | 30,406 | 98,834.68 |
| 2023-04 | 25,335 | 36,469 | 118,941.08 |
| 2023-05 | 33,527 | 48,233 | 156,727.76 |
| 2023-06 | 35,352 | 50,942 | 166,485.88 |

By category:

| Category | Rows | Units | Calculated sales |
|----------|------|-------|------------------|
| Coffee | 58,416 | 89,250 | 269,952.45 |
| Tea | 45,449 | 69,737 | 196,405.95 |
| Bakery | 22,796 | 23,214 | 82,315.64 |
| Drinking Chocolate | 11,468 | 17,457 | 72,416.00 |
| Coffee beans | 1,753 | 1,828 | 40,085.25 |
| Branded | 747 | 776 | 13,607.00 |
| Loose Tea | 1,210 | 1,210 | 11,213.60 |
| Flavours | 6,790 | 10,511 | 8,408.80 |
| Packaged Chocolate | 487 | 487 | 4,407.64 |

## Handling rules for the analysis

| Topic | Rule |
|-------|------|
| Raw file | Never modified. Work happens on a copy, and the cleaned data is written to a separate file. |
| Dates and times | Parse `transaction_date` with `%m/%d/%y` and `transaction_time` with `%H:%M:%S`. Treat any value that fails to parse as an error. |
| Text columns | Trim leading and trailing spaces and confirm the product count stays at 80. |
| Rows | Remove none and impute none. No missing values and no duplicates were found. |
| Sales amount | `sales_amount = transaction_qty * unit_price` from the row's own price, reported as calculated sales and never as profit or revenue. |
| Transaction count | Count distinct `transaction_id` and describe it as product lines. |
| Unit price | Keep it on every row and out of the product dimension. Average price is total sales divided by total units. |
| Missing IDs | Keep the data as it is and state that totals cover the rows present. |
| Extreme values | Keep rows with quantity 4 or more and the high-priced items. Clip nothing. |
| Months and weeks | Compare months by daily average. Start weeks on Monday and mark the first and last week as partial. |
| Hours | Mark hours 6 and 20 as partial and define day periods explicitly. |
| Loading to SQL Server | Convert dates and times explicitly, escape the apostrophe in `Hell's Kitchen` in string literals, and expect CRLF line endings. |

## Analytical scope

The file can answer these questions about 2023-01-01 to 2023-06-30:

| # | Question | Notes |
|---|----------|-------|
| 1 | What is the total calculated sales amount? | 698,812.33, currency not stated. |
| 2 | How many sales transactions are recorded? | 149,116 rows, each one product line. |
| 3 | How many units were sold? | 214,470. |
| 4 | Which of the 3 stores contribute the most calculated sales? | Trading hours differ by store. |
| 5 | Which of the 9 categories and 29 types sell the most? | Compare sales value and units separately. |
| 6 | Which of the 80 products contribute the most? | Use `product_id` as the key. |
| 7 | How do sales move by day, week and month? | 181 days. The first and last weeks are partial and volume doubles from January to June. |
| 8 | Which hours and weekdays are busiest? | Hours 6 and 20 are partial. Saturday occurs 25 times and every other weekday 26 times. |
| 9 | How do quantity and unit price vary? | 15 products have more than one price. |
| 10 | How does average sales per transaction differ by store or product group? | The average is per product line, not per customer order. |
| 11 | Which weekday, weekend and month-to-month patterns appear? | Six months of one year, so no claim about yearly seasonality. |
| 12 | What can be recommended from the evidence? | Limited to sales patterns in this file. |

The file cannot answer questions about customers, payment methods, baskets or orders, inventory, costs, profit or margin, discounts or promotions, refunds, taxes, staffing or currency.

## Open items

- Source and license confirmed on Kaggle ([Coffee Shop Sales Dataset](https://www.kaggle.com/datasets/srisyra02/coffee-shop-sales-dataset), published by Srimathy Sivanessan under [CC0: Public Domain](https://creativecommons.org/publicdomain/zero/1.0/)), permitting public redistribution in `data/raw/` and `data/processed/`.
- The currency of `unit_price` is not stated, so amounts are reported without a currency symbol.
- The reasons for the missing IDs and the price differences are unknown and cannot be settled from the file.
