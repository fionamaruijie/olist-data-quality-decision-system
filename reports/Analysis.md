# Olist | Analysis and methods

[Executive brief](Executive-Brief.md) · [Reproduce the results](../README.md)

## 1. Establish the unit of analysis

The nine-table source covers 99,441 orders, 112,650 item lines and 103,886 payment records. An order with two items and two payments produces four rows in a direct join. Summing those rows counts each payment twice. Across the file, that error inflates recorded payments by 26.86%. I aggregated items, payments and ratings separately before joining them to orders.

| Measure | Full-file value | Interpretation |
|---|---:|---|
| Recorded payments | R$16.01M | All payment records |
| Item GMV | R$13.59M | Merchandise prices across item lines |
| Delivered GMV | R$13.22M | Merchandise on delivered orders |

None of these measures identifies platform net revenue. Orders without items remain in the order model. Ratings are averaged within order. Category or product attribution requires a single distinct category or product respectively. All valid lines contribute to merchandise value.

## 2. Decompose growth

For purchases made in January–June that ultimately reached delivered status, merchandise value rose from R$1,957,151.91 in 2017 to R$5,511,595.02 in 2018. Order counts rose from 13,933 to 40,273. The volume contribution equals the change in order count times the mean of the two average order values. The remaining contribution equals the change in average order value times the mean of the order counts.

| Decomposition | Contribution to growth |
|---|---:|
| Additional orders | +R$3,652,366 |
| Lower average order value | −R$97,922 |
| Net increase, rounded separately | +R$3,554,443 |

A second breakdown attributes R$3,433,081 to first observed shopping days and R$121,362 to subsequent days. This partitions the same increase. The dataset cannot establish when someone first became a customer outside the recorded history.

## 3. Compare buyer cohorts

Count a repeat when another delivered purchase occurs 1–90 days after the first observed delivered purchase date. This avoids treating multiple orders on the same day as returns. Restrict entry to Q1 so both cohorts have a comparable follow-up window.

| Entry cohort | Buyers | Repeat buyers | Rate |
|---|---:|---:|---:|
| Q1 2017 | 4,848 | 53 | 1.09% |
| Q1 2018 | 19,904 | 233 | 1.17% |

The difference is +0.08 percentage points. An approximate 95% interval using independent binomial standard errors runs from −0.25 to +0.41 percentage points. An improvement remains uncertain. A full-history reorder share answers a different question because follow-up time varies.

## 4. Track concentration and operational exposure

The ten largest sellers in each half-year accounted for 18.37% and 14.18% of GMV respectively. The top ten categories accounted for 63.26% and 63.85%. Each group is ranked separately in each period. São Paulo, Minas Gerais and Rio de Janeiro contributed 65.9% of incremental GMV. Monitor delivery outcomes by destination alongside sales.

Compare purchase, handoff, promised delivery and actual delivery timestamps. A late handoff and a long post-handoff interval can coexist. Routes, seasonality and order mix complicate attribution. Order timestamps alone cannot establish seller or carrier fault.

## 5. Investigate the gap between punctuality and satisfaction

Across the full delivered multi-seller population, 13 of 1,275 orders were late. Of 1,261 rated orders, 595 received an average score of two or below. Of those, 586 arrived on time according to the order record. AI-assisted review of that subset identified 380 reports of incomplete receipt, including 372 submitted on or before the promised date.

These counts describe a selected low-rating group. They cannot estimate the prevalence of missing items across all orders. The coding lacks independent human validation. A buyer may have reviewed the first parcel while another was in transit. Resolving the difference requires item-to-parcel mapping, subsequent scans and support records. Only aggregate findings are shared here.

## 6. Test a response

At 10 a.m. on the day after a missed delivery promise, randomize eligible buyers equally between usual service and one additional overdue email. Keep prices and support identical. Suppress the email if the order arrives or is cancelled before dispatch. Measure the share of assigned buyers who place another order within 90 days that receives approval within seven days. Analyze buyers by original assignment, allow 97 days for follow-up and report the difference with a 95% confidence interval. Recheck the baseline and power before launch. No experiment has run.
