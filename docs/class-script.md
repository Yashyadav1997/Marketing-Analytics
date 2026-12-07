# Class script: "Does a customer pay the shop back?"

A live demo of three marketing-analytics tools on two Indian e-commerce datasets, with plain-language explanations for every term and number. Written to be spoken. Adjust freely; the italic lines are for you, not for the room.

**Length:** about 50 minutes with discussion. A 20-minute and a 5-minute version are at the end.
**Audience:** students or interviewers with no analytics background. Nothing below assumes they know what CAC or ROAS means.
**Notebook:** "India Marketing Analytics Demo v2" in Google Drive (Colab). Run it once before class.

---

## Before you walk in (10 minutes, the day before)

1. Open the Colab notebook and choose Runtime > Run all. The first run downloads about 500 MB, so do not do this in front of people.
2. Wait for every cell to finish. Leave the notebook open with all outputs showing. If your laptop sleeps or the runtime resets, the outputs stay saved in the file, which is your fallback.
3. Scroll once from top to bottom and check that no cell shows a red error. The one deliberate "ERROR" is a fake client called oak-home in the agency table; that is part of the demo and is explained in Part C.
4. Keep two things ready in other tabs: the Kaggle pages of the two datasets, in case someone asks where the data came from.
5. Decide your spoken line about the data now, because you will say it at the start and again at the end: **"Both datasets are synthetic. Someone generated them with a program. The tools are real; the business is made up."**

---

## Words you will need (say these in plain language, early)

Keep this page in view. When a student looks lost, come back to it.

| Word | What it means in ordinary speech |
|---|---|
| **Order** | One purchase. A customer can place many orders over time. |
| **New customer** | Someone whose first successful order falls in that month. |
| **Acquisition cost / CAC** | What it cost you to get one new customer. Ad spend, plus agency fees, plus anything else spent to bring people in, divided by the number of new customers. |
| **Platform CAC vs loaded CAC** | Platform CAC counts only ad spend, the figure the ad dashboard shows. Loaded CAC counts everything you spent. Loaded is the honest one and is always at least as high. |
| **Cost of goods (COGS)** | What the product cost you to buy or make. If you sell for 100 and the product cost 70, COGS is 70. |
| **Gross margin** | The share of each sale left after paying for the product. Sell for 100, product cost 70, margin is 30%. It is not profit: rent, salaries, delivery and ads still have to come out of it. |
| **Gross profit** | The rupees left after the product cost. Sell for 100, cost 70, gross profit is 30. |
| **Break-even ROAS** | "Return on ad spend." If you spend Rs 1 on ads, how many rupees of sales must it bring just to cover the product cost? It is 1 divided by the margin. With a 30% margin that is about 3.4, meaning Rs 1 of ads must bring about Rs 3.4 of sales before you have made a single rupee. |
| **Cohort** | A group of customers who joined in the same month, followed over time. Like following a school batch year after year. |
| **Payback** | How many months it takes for a customer's gross profit to add up to what it cost to win them. After that moment the customer is a gain. |
| **Cancellation** | The order was cancelled before it arrived. No sale. |
| **Return / RTO** | A return is the customer sending it back. RTO ("return to origin") is when delivery fails, typically someone refuses cash-on-delivery at the door, and the parcel goes back. |
| **COD** | Cash on delivery. Pay when it arrives. Convenient for shoppers, painful for sellers when refused. |
| **Coupon / discount** | Money taken off the price. The tools record it separately so you can see how much revenue you gave away. |
| **Contribution per order** | The money left from one order after the product cost. A rough "how much did this order help" figure. It ignores delivery fees and ads. |
| **Ledger** | The finance team's record of what was actually earned. |
| **Analytics export** | The number your website tracking tool says you earned. It rarely matches the ledger. |
| **Reconciliation** | Lining up those two numbers and explaining every rupee of the difference. |
| **Retainer / fee** | What an agency or consultant charges per month. |
| **A/B test** | Show half your visitors version A and half version B, then see which converts more. |
| **Sample size** | How many visitors you need before a test can tell a real improvement from luck. |
| **Synthetic data** | Data produced by a program that imitates real data. Safe to share, but it only contains the patterns its author put in. |
| **Assumption vs finding** | A finding is something the data showed. An assumption is something we typed in. This whole demo hinges on keeping the two apart. |

---

## Opening (3 minutes)

*Say, roughly in your own words:*

"Imagine you run an online shop. You pay for ads, and each ad brings some new customer. Two questions decide whether your business is healthy. First, what did it cost to get that customer? Second, how long until that customer has bought enough that you got your money back? Until that moment you are lending money to your customers. That is fine if it is a short loan and dangerous if it is a long one.

Today I will show three small programs I built that answer those questions from plain spreadsheet files, using two Indian e-commerce datasets. I will be upfront about one thing: all the data is synthetic, made by a program, and the product cost and the ad budget are numbers I typed in, because the datasets do not include them. So the arithmetic is real, and the conclusions are illustrations. By the end you will see why that distinction matters more than any chart."

*Why open this way: it is honest, and it sets up the strongest moment of the demo (Part B2) as a lesson, not a confession.*

---

## The setup: three tools, three jobs (3 minutes)

"I built three tools, because three different people ask these questions differently."

- **d2c-analytics** is for one brand's own team. In plain terms: "Tell me what a customer really costs and when I get it back, and tell me whether my dashboard agrees with my accountant."
- **agency-analytics** is for a marketing agency with many clients. "Check all my clients at once, flag the ones in trouble, and tell me whether my fee is realistic." One client's broken file never stops the others.
- **consultant-analytics** is for a freelancer on a first call with a prospect. "Give me a short diagnostic, tell me what my fee would need to achieve, and tell me how big a test has to be."

"All three use the same engine underneath, so a fix in one place reaches all of them. Everything runs on your own computer; nothing is uploaded anywhere."

*Point at the first notebook cell if anyone asks how it is installed. It is one line.*

---

## Part A: What do orders look like? (8 minutes)

*Scroll to the output headed "Q-commerce order profile".*

**Plain-language setup.** "Quick commerce means Blinkit, Zepto, Swiggy Instamart: groceries in ten to thirty minutes. This file is one year, 2024, of synthetic orders: 1.9 million of them. Notice I am not asking about customers here. This particular file has no customer ID, so I cannot say who came back. What I can do is look at the orders themselves: how much was discounted, how many were cancelled, how many were returned."

**Read the top lines out loud.**
- 1.9 million orders. About 1.74 million delivered, about 126,000 cancelled (6.6%), about 35,000 returned (1.9%).
- The average discount was 8.5% of the list price.

**Layman translation:** "Out of every hundred orders, about seven were cancelled and about two came back. Discounts took roughly eight and a half rupees off every hundred of sticker price."

**Scroll down through the tables and point out what is boring.** This is the teaching moment, so slow down.

"Look at the months: cancellations are 6.5 to 6.8% in every one. Look at the apps: Blinkit, Zepto, Instamart, all about 6.6%. Payment mode: UPI, cash on delivery, cards, all the same. Promo codes: all the same. If I told you 'cash on delivery orders cancel more', the table would prove me wrong."

"Why? Because someone wrote a program to generate this, and they did not tell the program that cash on delivery should behave differently. A real business would show differences. When you see a perfectly flat table in real life, your first thought should be: is this data real, or is it made up?"

**Now the two places where something does differ.**
1. **Festive season.** Festive orders were cancelled more (9.5% against 6.6%) and were bigger (average Rs 1,256 against Rs 744). *Say:* "That matches what you would expect around Diwali: bigger baskets, more impulse and more second thoughts. But notice there are only about ten thousand festive orders out of 1.9 million, so it is about half a percent of the data. I would not build a strategy on it; I would use it to show how a real effect looks different from a flat table."
2. **City tier.** The average order is Rs 807 in Tier 1 cities, Rs 671 in Tier 2 and Rs 551 in Tier 3. After the product cost, an order leaves about Rs 173, Rs 144 and Rs 118 respectively.

**Where did the 'left after product cost' number come from?** "The file does not say what the products cost. I assumed 70% of the sticker price. That is my guess, written on the first line of the output. If the real cost were 80%, every contribution number would shrink. Keep that in mind; it comes back."

**Ask the room (1 minute):** "If you were the head of a delivery company and you saw this table, what would you want to know next?" *Good answers: why do festive orders cancel more; are Tier 3 customers worth the delivery cost; where is the marketing spend. Say the last one is exactly the next part.*

**What not to say:** do not say "promo codes do not matter" or "Blinkit and Zepto perform the same". The table says the generator treated them the same. That is a statement about the dataset, not about Blinkit.

---

## Part B: What does a customer cost, and when do I get it back? (12 minutes)

*Scroll to the output that begins "Coupon orders: ..." and then the long monthly table.*

**Plain-language setup.** "Now a different file: 90,000 synthetic orders by about 20,000 customers over nearly three years, from January 2024 to September 2026. This file does have a customer ID, so I can follow the same person across their orders. That unlocks the key idea: cohorts."

### The converter lines (2 minutes)

*Read these first lines out loud; they show the tool being careful.*

- "The file has one row per item, but I need one row per order. The tool groups them."
- "It tested how coupons are stored. It checked 16,987 orders that used a coupon and found the amount paid equals the order value minus the coupon, plus fees. So the coupon is not already removed from the order value, and the tool counts it as a discount."
- "It skipped 28,341 orders, about a third of the data, because those customers signed up before 2024. Why? Our data starts in January 2024. A customer who joined in 2023 and orders in January 2024 would look like a new customer, but they are not. Counting them would make January look like a huge acquisition month. I removed them rather than let them distort the picture."
- "That leaves 61,659 orders and 16,362 customers."

*Say plainly:* "That is a choice I made. A different choice gives different numbers. I am telling you so you can challenge it."

### The monthly table (4 minutes)

"Here is one row per month. Let me read the columns the way a business owner would."

- **New customers:** how many people placed their first order that month. From 52 in January 2024 up to 750 in October 2025.
- **Loaded CAC:** what each new customer cost. In January 2024 it says Rs 5,769. By September 2026 it is Rs 481.
- **Gross margin:** about 29.6%. *This number is not a discovery.* "I told the tool the product costs 70% of the price, so the margin has to be about 30%. Whenever you see a margin in this demo, remember it is the assumption played back to you."
- **Break-even ROAS 3.38x:** "Each rupee of ads has to bring about Rs 3.38 of sales to cover just the product cost."
- **First-order gross profit:** roughly Rs 1,500 to 2,200 per new customer, the money left from their first order.

**The trap to disarm now.** "Look at the CAC column: it falls from Rs 5,769 to about Rs 450-700. Does that mean our marketing got ten times better? No. Our spend is a flat Rs 300,000 a month that I typed in. The number of new customers grew because of how the dataset was built. If you divide a fixed amount by a growing count, the answer falls. In a real company, a falling CAC could be real improvement, or the ad budget being cut, or a launch spike. You would need the spend data to tell."

### The cohort table (4 minutes)

*Scroll to "Cohort payback". Use the school-batch analogy.*

"Take everyone who joined in the same month, pool them, and ask: how much gross profit has each of them left with us after 0 months, 1 month, 2 months, and so on?"

| Months since joining | Gross profit so far, per customer | Customers still in the pool |
|---|---|---|
| 0 | Rs 1,948 | 13,931 |
| 6 | Rs 3,892 | 10,633 |
| 12 | Rs 6,119 | 6,884 |

"A customer's first order alone leaves about Rs 1,950. By the end of the first year, the same customer has left about Rs 6,100. The line keeps climbing because people keep coming back."

"The 'customers in the pool' column shrinks because the newest customers have not been around long enough to have a month 12. The tool is honest about that, and marks any age with fewer than a hundred customers as thin."

**Then the verdict line:** "Weighted loaded CAC Rs 741: repaid after about 0.0 months." Translate: "On my assumed budget a customer cost Rs 741, and their very first order already left Rs 1,950. The loan is repaid before it began. A great business."

*Pause here. Do not move on yet. Say:* "Hold that thought. Is it true?"

---

## Part B2: The moment the demo is really about (6 minutes)

*Scroll to the sensitivity output. Before you reveal it, ask the room to predict.*

"I said the business pays back immediately. But the Rs 300,000 a month was my invention. Nobody told me the real spend. So I reran it with four different invented budgets. Before I show you: if I spend more on ads, does payback get faster, slower, or stay the same? Hands up."

*Reveal:*

| Assumed ad budget per month | Cost per new customer | Payback |
|---|---|---|
| Rs 500,000 | Rs 1,235 | within the first order |
| Rs 1,000,000 | Rs 2,469 | about 1.5 months |
| Rs 2,000,000 | Rs 4,938 | about 9 months |
| Rs 4,000,000 | Rs 9,876 | not repaid within 12 months |

"Same orders. Same customers. Same repeat behaviour. The verdict goes from 'brilliant' to 'we are losing money on every customer' depending only on a number that does not exist in the data."

**Say it in one line, slowly:** "Payback is not something the data tells you. It is the data plus your spend. Without real spend, the honest answer to 'does this business pay back?' is: it depends on a number I was not given."

**Tie back to the real world:** "This is exactly why a consultant's first question is 'show me the full cost'. Ad dashboards show only ad platform spend. Agency fees, creative costs and staff are often missing. Every missing cost makes CAC look better than it is."

**Where the line falls.** "The break-even is near Rs 790,000 a month, where cost per customer matches the profit from their first order. Below that, customers repay at once; above it, they take months."

---

## Part C: The agency view (6 minutes)

*Scroll to the "Portfolio summary".*

**Plain-language setup.** "An agency does not have one client; it has twenty. Opening twenty spreadsheets every Monday is slow and mistakes creep in. This tool reads a folder per client and prints one row each."

**Read the table like a doctor's ward round.**
- "Five clients. Four are flagged 'ATTENTION', which means look at them, not necessarily that they are failing. One is 'ERROR'."
- "The error is oak-home. Look at the message: row 6 has the date 31 February 2026. That date does not exist. A broken file for one client did not stop the other four from being analysed. That is deliberate and it is a real design choice: in practice, one client's bad export should never block the Monday report."
- "Our marketplace shows 'ATTENTION' only because no ledger or analytics file was supplied, so the tool could not check the revenue against finance. It says so rather than quietly passing it."

**The fee check.** Read this out loud, it is the best plain-English line in the tool:
"To repay a 60,000 monthly fee at a 30% margin, the engagement must add about 203,000 of revenue a month. That is 1.6% of the client's revenue."

**Layman explanation:** "Suppose an agency charges a client Rs 60,000 a month. For the client to just break even, the agency must create extra sales that leave Rs 60,000 of gross profit. At a 30% margin that needs about Rs 200,000 of extra sales. If the client already sells Rs 12.9 million a month, that is a small ask: 1.6%. If the client sold only Rs 700,000, the same fee would need almost 30% more sales, which is very hard."

*Be clear that the fee of Rs 60,000 is made up, so the 1.6% is an example of the calculation, not advice.*

**The comparison to make:** "Look at Kite Apparel in the same table: its fee needs a 29% lift. Same maths, a very different message to that client. That is what the table is for."

---

## Part D: The consultant view (8 minutes)

### D1: The diagnostic (3 minutes)

*Scroll to "Diagnostic: India Marketplace".*

"Imagine I am an independent consultant on a first call. The client emails me their order file and cost file. Within seconds I can have a client-ready sheet. Notice the structure: what was analysed, key numbers, then findings, each with three parts."

- **Evidence:** what the data shows.
- **Why it matters:** a business reason.
- **Ask the client:** a question I take to the meeting.

"There are only two findings here. One: it could not check revenue against finance because no ledger was provided. Two: break-even ROAS is a floor, and I should ask what target the client sets. That is the honest output for what I fed it. A tool that invents dramatic findings from thin data is worse than useless."

*Point at the last section:* "'What this analysis cannot tell you.' This is on every report. It says it does not know which channel works and does not measure whether ads caused sales."

### D2: Scoping a fee (2 minutes)

*Scroll to "Engagement scope".*

"A consultant proposes Rs 150,000 a month to a client with Rs 4 million monthly revenue and a 28% margin. The tool computes what each outcome means."

| Extra sales the consultant creates | Client's net per month after the fee |
|---|---|
| 0% | Rs −150,000 |
| 2% | Rs −127,600 |
| 5% | Rs −94,000 |
| 10% | Rs −38,000 |

"Break-even needs a 13.4% sales lift. A consultant promising 5% is asking the client to lose money. This table is the conversation about whether to propose a fixed fee or a mix of base plus a share of results."

### D3: How big must a test be? (3 minutes)

*Scroll to "A/B test size".*

"Everyone says 'let's A/B test it.' Here is what it takes. If 3 in 100 visitors buy today and I want to detect a 10% improvement, so 3.3 in 100, how many visitors do I need? The tool says 53,208 per version, 106,416 in total. At 8,000 visitors a day, that is about two weeks."

**Layman explanation, coin analogy:** "If I flip a coin ten times and get seven heads, am I sure the coin is unfair? No, that happens by luck. If I flip it ten thousand times and get 7,000 heads, I am sure. A small improvement is like a slightly bent coin: to tell it from luck you need a lot of flips."

"The last line says: with this traffic, the smallest improvement I could detect in 30 days is 6.6%. If the client hopes a button colour will lift sales 2%, this tells them the test would never settle in a month. Better to know before spending the effort."

---

## Optional Part E: When two numbers disagree (5 minutes)

*The India notebook skips this because those datasets have no second system to compare against. Use the demo files if you have time; run these two commands live (takes seconds).*

```
d2c-analytics demo --out demo-data
d2c-analytics reconcile --analytics demo-data/analytics.csv --ledger demo-data/ledger.csv
```

"Finance says the business earned Rs 10.26 million. The website analytics says Rs 8.30 million. A 19% gap. The usual reaction is 'the analytics must be wrong'. The tool does not stop there; it accounts for every rupee."

- Orders finance recorded that analytics never saw: Rs 2.63 million (2,253 orders). Maybe the tracking script did not fire.
- Orders that analytics counted but finance did not: Rs 50,000.
- Orders counted twice by analytics: Rs 402,000. Maybe a refresh on the thank-you page.
- Purchases with no order ID: Rs 195,000.
- Small value differences on matched orders: Rs 21,000.

"Added up, the pieces explain the whole gap exactly. And here is the safety feature: the tool warns when large errors in opposite directions cancel out. A small total gap can hide two big mistakes."

*This is invented data (seed 42), so say so.*

---

## Closing: what these tools cannot do (3 minutes)

"Let me finish with what I did not show you, because it is as important as what I did."

1. **They do not tell you which ad worked.** A customer who saw an ad and bought might have bought anyway. Separating 'bought because of the ad' from 'bought anyway' needs experiments, and that is a different, harder subject.
2. **Both datasets are synthetic, and the cost of goods and ad spend are my assumptions.** The tool's arithmetic is checked by tests; the business conclusions are illustrations.
3. **They have never been run on a real company's export.** The first real run will be a test of the tool as much as of the business, and it will find things I did not anticipate.

"If you remember one thing: any analysis has two kinds of numbers, ones the data gave you and ones someone typed in. The skill is knowing which is which, and refusing to sound more certain than the typed-in numbers allow."

---

## Likely questions, with honest answers

**"Is this real data?"** No. Both datasets are synthetic, and their authors say so on Kaggle. I chose them because they are free to use and they look like Indian e-commerce, which is enough to show how the tools behave.

**"Is the CAC real?"** No. The datasets do not contain ad spend. I assumed a flat monthly budget. Part B2 shows how much the answer depends on that.

**"Why is the margin exactly 30%?"** Because I told the tool the product costs 70%. A margin shown in this demo reflects my input, not the business.

**"Why did you throw away a third of the customers?"** They joined before the data starts, so I cannot see their first order. Keeping them would make old customers look new and inflate January. It is a documented choice, and it can be switched off.

**"Why are 20% of orders returned? That seems high."** Orders were counted as returned when the status said returned, or when every item in a partly-returned order came back. The dataset's own page quotes 13.3% of items returned, which is a different base. I have not reconciled the two, so do not quote my 20% as a fact about the dataset.

**"Could this predict next year's sales?"** No. It describes what happened and checks consistency. It makes no forecast.

**"Is this AI?"** The tools are ordinary rules and arithmetic, written to be explainable. Each finding comes from a fixed rule with a stated threshold. I chose that on purpose, so every number can be traced.

**"What would you do with real data?"** Take a company's order export, cost file and finance ledger, hash the customer IDs, run all three, and treat the first run as testing the tool. The first thing I would check is whether the ad spend is complete.

**"Why not use Excel?"** You can for one analysis. The point is that these checks are repeatable and run the same way across many clients, with the assumptions stated in the output every time.

---

## Shorter versions

### 20 minutes
Opening (2) → Words you need, skimmed (2) → Part B in outline: table plus cohort table (6) → Part B2 sensitivity, the main event (6) → Closing (3) → questions (1).

### 5 minutes (a demo for an interview)
1. "I built three tools that answer one question: does a customer pay the shop back, and when?" (30 seconds)
2. Show the cohort table: "Here, a first order leaves about Rs 1,950, and a year later the customer has left Rs 6,100." (60 seconds)
3. Show the sensitivity table: "But watch what happens when I change the ad budget I assumed. The same data gives 'pays back at once' or 'never pays back'. So I label every assumption in the output, and I will not claim payback without real spend." (2 minutes)
4. "Under it I built the tests that check the arithmetic against simulated truth, and a single engine shared by all three tools." (30 seconds)
5. Close with the limits: synthetic data, never run on real exports. (30 seconds)

### The 30-second pitch
"I built a set of small programs that read order files and cost files and answer: what does a customer cost, and when do they pay it back? I tested them on synthetic Indian e-commerce data, and the most useful thing they showed is how much the answer depends on one number the data does not contain: the ad spend. So every output labels what was assumed."

---

## If something goes wrong in the room

| Problem | What to do |
|---|---|
| Colab is slow or the runtime reset | Do not rerun. The saved outputs are in the notebook file. Scroll through them. |
| Kaggle download fails | Same: show the saved outputs. Say "this step downloads the data; I ran it earlier." |
| A student questions a number | Check the "assumption vs finding" rule: is it something the data gave or something typed in? Almost every challenge resolves there. |
| A student says the demo is too easy | Ask them what spend figure they believe, and run the sensitivity for it. That is the real analysis. |
| You are asked something you do not know | Say "I do not know; that is a good question to test." Do not bluff. This demo's credibility rests on honesty about limits. |

---

## Numbers cheat sheet (all from the run on 7 December 2026)

**Part A, quick-commerce 2024:** 1,900,000 orders; 1,738,857 delivered; 125,800 cancelled (6.6%); 35,343 returned (1.9%); average discount 8.5%. Festive: 10,625 orders, cancellations 9.5%, average order Rs 1,256, contribution Rs 268.7 per order. Regular: 1,889,375 orders, cancellations 6.6%, average order Rs 744, contribution Rs 160.0. Tier 1/2/3 average order Rs 807 / 671 / 551; contribution Rs 173.4 / 144.2 / 118.3. Assumed COGS 70%.

**Part B, orders and returns file:** 90,000 orders in the file; 28,341 skipped (customers who signed up before 2024); 61,659 used; 16,362 customers; Jan 2024 to Sep 2026. Statuses used: 45,899 delivered, 12,566 returned, 3,194 cancelled. About 496 new customers a month on average. Gross margin about 29.6%. Break-even ROAS 3.38x. Cohort gross profit per customer: Rs 1,948 at month 0, Rs 3,892 at month 6, Rs 6,119 at month 12. Weighted loaded CAC at Rs 300,000/month: Rs 741. Sensitivity: Rs 500,000 → Rs 1,235, immediate; Rs 1,000,000 → Rs 2,469, about 1.5 months; Rs 2,000,000 → Rs 4,938, about 9 months; Rs 4,000,000 → Rs 9,876, not repaid in 12 months.

**Part C:** fee Rs 60,000 at margin about 30%, required extra revenue about Rs 203,000/month, 1.6% of average monthly revenue of Rs 12.87 million. Kite Apparel (invented client): required lift 29.2%.

**Part D:** Rs 150,000 fee, Rs 4 million revenue, 28% margin → break-even lift 13.4%. Test: 3% baseline, 10% relative lift → 53,208 per version (106,416 total), about 14 days at 8,000 visitors a day; smallest detectable lift in 30 days 6.6%.

**Part E (invented data, seed 42):** finance Rs 10,258,875; analytics Rs 8,299,000; gap −Rs 1,959,876 (−19.1%). Pieces: −2,628,482 not seen by analytics (2,253 orders), +21,060 value differences (154), +50,406 unmatched IDs (47), +402,242 duplicate copies (348), +194,899 purchases with no ID (174).
