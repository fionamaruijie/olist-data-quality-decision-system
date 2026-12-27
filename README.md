# Olist Marketplace Analytics

**Growth, customer retention and operational performance** · SQL · Python · DuckDB · Tableau

[Explore the four dashboards on Tableau Public](https://public.tableau.com/app/profile/ruijie.ma6873/viz/OlistMarketplaceAnalytics_17983373531060/Story) · [Executive brief](reports/Executive-Brief.md) · [Analysis and methods](reports/Analysis.md) · [Order model](scripts/orders.sql) · [Independent checks](scripts/commerce_verify.py)

## What drove Olist’s growth?

I reconciled 99,441 orders across nine source tables to separate sales growth from repeat buying. Delivered gross merchandise value (GMV) grew **181.6%** between the first halves of 2017 and 2018. Order volume nearly tripled while average order value fell. Purchases on each buyer’s first observed shopping day accounted for **96.6% of the increase**. Among first-quarter buyers, 90-day repeat purchasing rose from 1.09% to 1.17%. The 95% interval for the change spans −0.25 to +0.41 percentage points, so the data cannot establish an improvement.

| Delivered orders by purchase date | H1 2017 | H1 2018 | Change |
|---|---:|---:|---:|
| Merchandise value, excluding freight | R$1.96M | R$5.51M | +181.6% |
| Orders | 13,933 | 40,273 | +189.0% |
| Average order value | R$140.47 | R$136.86 | −2.6% |
| Top ten sellers’ share | 18.37% | 14.18% | −4.19 pp |

**Decision.** Track 90-day repeat purchasing separately from sales growth. Check order completeness alongside delivery speed before assigning responsibility for a poor experience.

## [Explore the Tableau Story](https://public.tableau.com/app/profile/ruijie.ma6873/viz/OlistMarketplaceAnalytics_17983373531060/Story)

| Dashboard | Question |
|---|---|
| 01 Overview | How much did the raw join overstate payments, and which KPIs change after reconciliation? |
| 02 Growth & Customers | How much growth came from volume, basket size and first purchases? |
| 03 Delivery & Fulfillment | Where do delays appear before carrier handoff or during transit? |
| 04 Diagnostics | Why did some orders receive low ratings despite an on-time delivery record? |

## How I checked the numbers

- **Reconciliation.** Joining item and payment rows directly repeats payments. Aggregating each side to one row per order brings the total from R$20.31M to R$16.01M across the full file. The R$4.30M difference is a counting error of 26.86%.
- **Customer identity.** I used customer_unique_id to connect orders across shopping days. Buyer history starts at the dataset boundary.
- **Delivery stages.** Of 6,495 late deliveries reviewed, 2,830 showed only a slow transit signal, 987 showed only a late handoff and 579 showed both. These signals guide follow-up without establishing fault.
- **Fulfillment.** Among 586 on-time multi-seller orders with low ratings, 380 reviews described incomplete receipt. Package-level tracking would be needed to confirm the outcome. This exploratory review is separate from the commercial pipeline.

## Reproduce the commercial analysis

Download the [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place the nine original CSVs in data/raw. The commercial model skips geolocation. Run from the repository root with Python 3.13 in a fresh environment.

```sh
python -m pip install -r scripts/requirements.txt
python scripts/commerce.py
python scripts/commerce_verify.py
```

[DuckDB views](scripts/commerce.sql) separate order totals, item-level sales and attributable ratings. [Python](scripts/commerce.py) writes data/biz_*.csv and eight Tableau chart inputs in tableau/Data. A second implementation checks the calculations against raw CSVs in pandas.

**Scope.** This is an independent portfolio study of historical transactions. The current public analysis is in scripts/ and the two Markdown reports above. The original notebook, root pipeline, Word report, AI evaluation and dashboard exports document the earlier exploratory work. Their metric definitions and model agreement scores apply only to that version.
