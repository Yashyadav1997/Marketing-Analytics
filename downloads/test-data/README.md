# Test data guide

All four sets are **invented**. Nothing here is a real company's data. Open `marketing-analytics-workbench.html`, choose the file(s) named below in step 1, check the column matches in step 2, and press *Run analysis*.

| Set | Files | Load into the workbench | What it is for |
|---|---|---|---|
| 1. Engine demo | `1-engine-demo-orders.csv`, `1-engine-demo-costs.csv` | Orders + Costs | The clean path. Also the set used to check the workbench against the Python engine. |
| 1b. Reconciliation pair | `1-engine-demo-analytics.csv`, `1-engine-demo-ledger.csv` | Reconciliation tab | Two files that disagree on purpose. |
| 2. India-style | `2-india-style-orders.csv`, `2-india-style-costs.csv` | Orders + Costs | Real-world formatting: `Rs 1,234.50` money, `dd/mm/yyyy` dates, statuses such as `RTO` and `Cancelled by customer`, months written `Jan-2025`. |
| 3. Quick-commerce | `3-quick-commerce-no-customer-id.csv` | Orders only | A file with no customer id: cohorts switch off, order-level and segment views still work. |
| 4. Messy edge cases | `4-messy-edge-cases.csv` | Orders only | Ten rows built to trigger every guard. Semicolon-delimited. |

## What you should see

**Set 1 (orders + costs).** 10,598 orders; 6,513 customers; gross margin 49.0% (read from the file); weighted loaded CAC about 1,253; payback *not repaid within 10 months*; 25.6% of customers order again.
**Set 1b (Reconciliation tab).** Ledger 10,258,875 against analytics 8,298,999.73, a gap of about 19.1%. Pieces: 2,628,482 of orders never seen by analytics (2,253 orders), 402,242 of duplicate copies (348), 194,899 with no id (174), 50,406 not in the ledger (47), 21,060 of value differences (154). The pieces explain the gap exactly. The analytics file also holds 102 `purchase_complete` rows that are deliberately not counted, and the tab warns about them.
**Set 2 (India-style).** 5,970 orders: 4,896 delivered, 441 cancelled, 633 returned; about 3,700 customers with a delivered order; 24.5% repeat; gross margin about 25.5% and flagged **assumed** (cost of goods is typed in at 70%); weighted loaded CAC about 817, not repaid within 10 months. Try raising the cost-of-goods assumption and watch the verdict move.
**Set 3 (quick-commerce).** 6,000 orders; about 6.0% cancelled and 2.7% returned. A "Customer-level analysis is off" finding. Open the Segments tab and group by `city_tier`, `app` or `payment_mode`.
**Set 4 (messy).** 10 rows read, 6 usable. The log lists one impossible date (31 February), one non-numeric value, one negative value and one "out for delivery" row ignored. "Not Delivered" and "RTO" are counted as cancelled. `Mar 14, 2025` and `"2,50,000"` parse correctly. Then the customer-id guard switches cohorts off because there are only a handful of distinct customers.

## Try this in class
1. Run Set 2 as it is. Note the payback verdict.
2. Type a monthly spend of half or double what the costs file implies (or change the cost-of-goods percentage) and run again.
3. Ask: which part of the verdict came from the data, and which part from us?

The numbers above come from runs of these exact files. If you change the assumptions, expect different figures.
