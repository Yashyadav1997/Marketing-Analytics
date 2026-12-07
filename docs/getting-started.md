# Getting started: running everything we have built

There are five repositories. They fit together like this.

| Repository | What it is | Use it when |
|---|---|---|
| `Marketing-Analytics` | The course: 12 modules, each with lessons, exercises, simulations and tests | You want to learn or teach a method and see it fail and succeed on data where the truth is known |
| `analytics-core` | The shared engine: validation, unit economics, reconciliation, rendering | You never run it directly; the three tools below depend on it |
| `d2c-analytics` | Command line for one brand's finance and marketing team | You have one business's orders, costs, analytics export and ledger |
| `agency-analytics` | Command line for many clients, one folder each | You run accounts for several clients and need a portfolio view and a fee check |
| `consultant-analytics` | Command line for a prospect call or audit | You have an hour with a prospect's exports, or need to size a test or a fee |

Everything runs locally and uses only the Python standard library, plus `analytics-core`. Nothing is uploaded anywhere. Python 3.10 or later.

## 1. Install the three tools

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install "git+https://github.com/Yashyadav1997/d2c-analytics.git" \
            "git+https://github.com/Yashyadav1997/agency-analytics.git" \
            "git+https://github.com/Yashyadav1997/consultant-analytics.git"
```

`analytics-core` is fetched automatically. Git needs access to the repositories, so if they are private, be signed in to GitHub on that machine (`gh auth login` is the easiest route).

## 2. Try each tool on invented data

All demo data is generated and seeded, so you get the same files every time. It is invented and is not a benchmark.

**d2c-analytics: one brand**

```bash
d2c-analytics demo --out demo-data
d2c-analytics unit-economics --orders demo-data/orders.csv --costs demo-data/costs.csv --currency "Rs "
d2c-analytics reconcile --analytics demo-data/analytics.csv --ledger demo-data/ledger.csv
```

The first command prints loaded CAC, gross margin, break-even ROAS and observed cohort payback. The second prints the waterfall between finance's revenue and the analytics tool's revenue, itemised so that it sums exactly. Add `--format json` to either for machine-readable output, `--window 3` to smooth CAC over three months.

**agency-analytics: many clients**

```bash
agency-analytics init --workspace ws          # creates four invented clients
agency-analytics portfolio --workspace ws     # one row per client, with flags
agency-analytics fee-check --workspace ws --client kite-apparel
agency-analytics client-report --workspace ws --client north-skin --out north-skin.md
```

One client has a deliberately bad date and one has no ledger. The portfolio still finishes and reports them as an error and a gap, because one client's bad file should never block the rest. The exit code is 1 if any client is in error, which is useful in a scheduled job.

**consultant-analytics: a prospect call**

```bash
consultant-analytics demo --out cdemo
consultant-analytics diagnose --orders cdemo/orders.csv --costs cdemo/costs.csv \
    --analytics cdemo/analytics.csv --ledger cdemo/ledger.csv --client "Demo Brand"
consultant-analytics scope --revenue 200000 --margin 0.45 --fee 30000 --lifts 0,2,5,10
consultant-analytics test-size --baseline 0.02 --lift 0.10 --visitors-per-day 3000
```

`diagnose` gives ranked findings, each with the evidence, why it matters and what to ask the client. `scope` says what revenue lift a fee must produce to pay for itself. `test-size` says how many visitors per arm an A/B test needs (about 80,700 per arm for a 2% baseline and a 10% relative lift).

## 3. Run the course

```bash
git clone https://github.com/Yashyadav1997/Marketing-Analytics.git && cd Marketing-Analytics
cat course/00-syllabus.md                      # the map of the 12 modules
cd course/module-01-unit-economics/code && python3 -m unittest -v
```

Each module folder has a README with the exact commands, lessons to read first, exercises, and a `code/` directory. Suggested order for a first pass: Module 1 (unit economics), 3 (tracking and reconciliation), 4 (attribution against known truth), 5 (experiments), then whichever of 6 to 12 matches your work. The simulators know the true effect of every channel, which is what lets the course show where a method misleads.

## 4. Real data

A caution first. I could not download datasets from inside the build environment, which blocks most outside hosts, so the real-data routes below have **not** been run end to end by me except the converter, which I tested on a small file I generated in the dataset's format. Treat the first real run as a test of the tool.

### Option A: a public transaction log (real orders, assumed costs)

The UCI "Online Retail" dataset is a real UK gift retailer's transactions from December 2010 to December 2011, in the UCI Machine Learning Repository (search for "Online Retail" at archive.ics.uci.edu; check the licence on its page before reuse). It is an Excel file; open it and save as CSV.

```bash
python3 d2c-analytics/examples/online_retail_to_orders.py Online_Retail.csv \
    --out retail-data --cogs-pct 0.60 --monthly-media 15000
d2c-analytics unit-economics --orders retail-data/orders.csv --costs retail-data/costs.csv --window 3
```

What is real and what is not matters here, and the script says so each time it runs:

- **Real:** order dates, order values, which customer bought when. Repeat behaviour and cohort payback shapes are therefore genuinely informative.
- **Assumed:** cost of goods (a flat share you choose) and marketing spend (a flat monthly figure you choose). The dataset contains neither. Any CAC it prints is your assumption divided by new customers, so do not read it as this retailer's cost of acquisition.
- **Dropped and counted:** credit notes, lines with no customer id, zero or negative lines.
- Customer ids are hashed in the output.
- **Reconcile cannot be run on it,** because there is no second system to compare against.

### Option B: a marketplace dataset

Olist's Brazilian e-commerce data (about 100,000 orders, 2016 to 2018) is on Kaggle, with orders, payments and a separate marketing-funnel set. It needs a Kaggle login, and its licence is non-commercial, so check that it suits your use. It would need a converter like the one above; I have not written one.

### Option B2: Indian quick-commerce orders (synthetic, MIT)

Kaggle: "India Q-Commerce Orders Dataset (2015-2025)" (shubhampatil75), described by its author as synthetic, with 10 million or more orders and fields including order id, timestamp, customer id, revenue, profit, discount and order status. It has no marketing spend. Download it on your own machine (needs a Kaggle login; the build environment cannot reach Kaggle):

```python
import kagglehub
path = kagglehub.dataset_download("shubhampatil75/india-q-commerce-orders-dataset-2015-2025")
print(path)
```

```bash
python3 d2c-analytics/examples/qcommerce_to_orders.py <path>/<file>.csv --out qc-data \
    --from-year 2024 --monthly-media 5000000
d2c-analytics unit-economics --orders qc-data/orders.csv --costs qc-data/costs.csv --window 3
```

**Correction after a real run:** the yearly files (checked on `qcommerce_orders_2024.csv`) have no customer id. `user_type` is a three-value segment label, so mapping it as the customer gives nonsense, and the converter now refuses to. This dataset therefore cannot support CAC or cohort payback. Use `examples/qcommerce_profile.py` instead (discounts, promo codes, platforms, city tiers, festive weeks, cancellations and returns, with an assumed cost of goods), and use a dataset that does have customer ids, such as the India E-commerce Orders & Returns file, for the d2c tools.

The converter was written from the dataset page's feature list and tested only on a file I generated with plausible headers. It prints the column mapping it chose and stops with the real header list if a required column is missing, so the first run doubles as a check. Use `--from-year` or `--max-rows` because the full file is very large. Cost of goods is taken as revenue minus profit; the media budget is an assumption you supply.

### Option B3: India E-commerce Orders & Returns 2024-2026 (synthetic, CC0) - works with the d2c tools

About 90,000 orders and 19,892 customers across 32 cities, Jan 2024 to Sep 2026, one row per item, with a real `customer_id` (checked on the downloaded file's column list). Converter: `examples/india_orders_returns_to_orders.py`. It collapses items into orders, nets refunds, treats orders with every item returned as `returned`, and prints which rule it used for coupons. Cost of goods and marketing spend are assumptions you supply. Use `--signup-from 2024-01-01` to avoid customers who joined before the data starts looking "new".

```bash
python3 d2c-analytics/examples/india_orders_returns_to_orders.py india_ecommerce_orders_returns.csv \
    --out in-data --signup-from 2024-01-01 --monthly-media 300000
d2c-analytics unit-economics --orders in-data/orders.csv --costs in-data/costs.csv --window 3
```

### Option C: your own business or a client's (the real test)

Map exports to the four files. Extra columns are ignored.

| File | Where it usually comes from | Required columns |
|---|---|---|
| `orders.csv` | Shopify, WooCommerce or similar order export | `order_id`, `customer_id`, `order_date` (YYYY-MM-DD), `gross_value`, `discount`, `cogs`, `status` (delivered, cancelled, returned) |
| `costs.csv` | Ad platforms plus finance (agency fees, creative, tools, team) | `month` (YYYY-MM), `category`, `amount` |
| `analytics.csv` | A GA4 purchase-event export | `value`, ideally `transaction_id` and `event_name` |
| `ledger.csv` | Accounting or payments system | `order_id`, `net_revenue` |

Practical points that decide whether the output means anything:

1. Hash customer ids before the file leaves the client's systems. The tools need a stable identifier, not a name or email.
2. Cost of goods is the field most often missing from a store export. Without it margin and break-even ROAS are meaningless; ask finance.
3. Costs must include everything spent on acquisition, not only ad platform spend, or loaded CAC will look better than it is.
4. For `reconcile`, the analytics export and the ledger must cover the same dates and the same definition of revenue (net of tax, shipping and refunds, or all gross). The tool cannot check this and a mismatch will show up as a large "gap" that is really a definition difference.
5. The transaction id in analytics must be the same id the ledger uses. If it is not, everything will land in the "untracked" and "phantom" buckets.

For an agency, put each client's four files in `workspace/clients/<slug>/` along with a `client.json` such as `{"name": "Client Name", "monthly_fee": 30000, "currency": "Rs "}`. The slug is lowercase letters, digits and hyphens.

### "Live" data

None of the tools connects to a platform, by design for now: they read files, which keeps client data on your machine. For a live feel, schedule a weekly export from the store and ad platforms into a folder and run `agency-analytics portfolio` over it. Connectors are on the roadmap but unbuilt and undecided; see each repository's `docs/design-notes.md`.

## 5. What to read the output with

- A "not repaid" payback is a statement about the window you gave, not a verdict on the business. Lengthen the observation window before concluding.
- Months with fewer than 30 new customers carry a noise warning; believe it.
- A small net reconciliation gap with large offsetting components is flagged on purpose, because an apparent match can be two errors cancelling.
- None of these tools does attribution or incrementality. They tell you what a customer costs and whether your numbers agree with finance. Whether the marketing caused the sales is Modules 4 to 6.
