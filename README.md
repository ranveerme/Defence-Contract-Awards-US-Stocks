# US Defence Contract Awards and Defence Stocks (beta)

## Research question

Do the share prices of US-listed companies react when the US Department of War (formerly the Department of Defense) announces that they have won a contract, and if they do, could that reaction actually be traded?

Every business day at 5pm Eastern time, the department publishes every contract it has awarded worth $7.5 million or more. That is an hour after the US stock market's regular session closes. The news can be traded after hours, but few people trade then, so most of the market cannot react until the next morning's open, by which point the price may already have moved.

This follows on from my [Bank of England event study](https://github.com/ranveerme/Bank-of-England-Decisions-UK-Bank-Stocks). That project asked whether an announcement moves prices. This one also asks whether the move can be captured after costs. It also gives a much bigger sample: thousands of contract awards instead of 16 rate decisions.

**This is a paper-trading research project. No real money is involved.**

## Hypotheses

I broke the main question into six smaller ones:

- **H1 – Announcement effect:** companies that win a contract earn positive abnormal returns on the first trading day after the announcement.
- **H2 – Size relative to the company:** the effect is bigger when the contract is large compared with the company's market value. A $50 million contract should mean nothing to Lockheed Martin but a lot to a small drone maker.
- **H3 – New news vs old news:** brand new, competitively bid contracts move prices more than modifications, option exercises and orders on contracts that already existed.
- **H4 – Can it be traded?** Most of the reaction happens outside regular trading hours (between the close and the next day's open), when only thin after-hours and pre-market trading is possible, so the part left during the regular trading day is too small to survive costs.
- **H5 – Drift:** smaller, less-followed companies keep drifting upwards for a few days after the announcement because the market under-reacts at first.
- **H6 – Leaks:** shares rise in the days *before* the announcement, which would suggest the news leaked and someone traded on it early.

H4 and H5 pull in opposite directions, which is what makes the result interesting either way.

Phase 2 adds two more, because US exchanges started trading 23 hours a day on 6 December 2026:

- **H7 – Speed:** most of the price move happens within minutes of the 5pm announcement, in after-hours trading.
- **H8 – Costs:** after-hours bid-ask spreads are bigger than whatever gain is left.

These are hypotheses, *not* assumptions that the results must support.

## Project plan

**Phase 1 – Historic (2015 to 2026).** Download every Department of Defense contract action of $7.5 million or more, match the winning companies to their share prices, and run the event study for H1 to H6. The plan was to turn whatever survived into one simple trading rule, e.g. "buy at the next open if the contract is at least X% of market value and is a new competitive award, sell at the close three days later". As the Results show, no buy-and-hold rule survived the checks.

**Phase 2 – Live, after hours.** Phase 1 found that the reaction to big new contracts happens outside regular hours (see Results). Phase 2 tests whether it can be captured now that US stocks trade 23 hours a day. Before it starts, I will write a prediction and a paper-trading rule into this README and commit them, so the dated commit shows they were not changed afterwards. Then, for at least three months, I will record each evening's new contract announcements and the after-hours prices that follow.

## Results (Phase 1)

All numbers are average abnormal returns in percentage points, with t-statistics in brackets. The benchmark is SPY (the S&P 500).

**The data:** 80,601 Department of Defense contract actions of $7.5 million or more, from January 2015 to August 2026. 37,854 were won by a listed company I could match to a share price. After leaving out funding-only actions and combining each company's contracts on the same day, that gave 17,268 events. 15,334 could be measured. 1,017 were left out because the company has since delisted and has no prices, 502 because there was not enough price history before the contract, and 415 because of missing prices around the contract.

### Summary

| Hypothesis | Result |
|---|---|
| **H1** Announcement effect | **Not supported.** On average, contracts barely move share prices: day 0 +0.02 (1.5) across 15,334 events. |
| **H2** Size relative to the company | **Supported.** Only contracts worth 1% or more of the company's market value move the price: day 0 +0.18 (2.1). Every smaller group is close to zero. |
| **H3** New news vs old news | **Supported, on a small sample.** Among big contracts, new contracts move the price by +0.81 (2.2) on day 0. Orders on existing contracts move it by -0.07 (-0.5). Based on 90 big new contracts. |
| **H4** Can it be traded? | **Supported.** About three-quarters of the reaction to big new contracts (+0.63 of +0.81) happens between the close and the next open. |
| **H5** Drift | **Not robust.** Big contracts drift up +0.38 (2.3) over the next five days, but the drift disappears for "clean" events and comes mostly from 2023-2026 and a few companies. |
| **H6** Leaks | **Not supported.** No group rises in the days before the announcement. |

### Contract size (H2)

| Contract as % of company's market value | Events | Days -5 to -1 | Day 0 | Overnight | Trading day | Days +1 to +5 |
|---|---|---|---|---|---|---|
| Under 0.01% | 1,011 | -0.13 (-1.1) | +0.05 (1.0) | 0.00 (0.2) | +0.04 (0.9) | -0.01 (-0.1) |
| 0.01% to 0.1% | 7,552 | -0.02 (-0.5) | -0.01 (-0.6) | +0.01 (1.4) | -0.02 (-1.6) | -0.06 (-1.5) |
| 0.1% to 1% | 5,814 | -0.01 (-0.3) | +0.03 (1.4) | +0.03 (1.9) | +0.01 (0.4) | +0.04 (0.8) |
| 1% or more | 957 | +0.10 (0.7) | +0.18 (2.1) | +0.11 (2.6) | +0.09 (1.3) | +0.38 (2.3) |

![Average cumulative abnormal return by contract size](car_by_size.png)

Most defence contracts are not news. They are part of programmes the market already knows about, or they are tiny next to the company. Only the biggest group, where a contract is worth at least 1% of the company, shows a reaction.

### New vs old news within big contracts (H3)

| Big contracts (1% or more) | Events | Day 0 | Overnight | Trading day | Days +1 to +5 |
|---|---|---|---|---|---|
| New contract | 90 | +0.81 (2.2) | +0.63 (2.4) | +0.20 (0.8) | +0.63 (1.2) |
| Order on existing contract | 201 | -0.07 (-0.5) | -0.03 (-0.4) | 0.00 (0.0) | +0.42 (1.3) |
| Option | 209 | +0.23 (1.6) | +0.12 (2.0) | +0.13 (1.0) | +0.32 (0.9) |
| Modification | 457 | +0.13 (1.0) | +0.06 (1.1) | +0.09 (0.9) | +0.35 (1.4) |
| Competed | 589 | +0.22 (1.8) | +0.15 (2.5) | +0.09 (0.9) | +0.37 (1.6) |
| Not competed | 368 | +0.11 (1.2) | +0.05 (0.9) | +0.10 (1.1) | +0.40 (1.7) |

The clearest result in the project: genuinely new business moves the share price, while work the market already expected (orders under an existing contract) does not. Competed contracts move it a little more than non-competed ones, but the difference is small.

### Overnight vs trading day (H4)

![Day 0 abnormal return: overnight gap vs trading day](gap_vs_trading_day.png)

For big new contracts, +0.63 (2.4) of the +0.81 day 0 reaction happens between the 4pm close and the 9:30am open, and only +0.20 (0.8) during the regular trading day. Someone buying at the next morning's open would miss most of the move.

"Overnight" here includes after-hours (4pm to 8pm) and pre-market (4am to 9:30am) trading, which existed throughout the sample. So the reaction does not happen when trading is impossible. It happens when very few people are trading. Whether it could be captured after hours is what Phase 2 tests.

### Does the drift hold up? (H5)

| Big contracts (1% or more) | Events | Days +1 to +5 |
|---|---|---|
| All | 957 | +0.38 (2.3) |
| Without the three companies with the most events (V2X, Lockheed Martin, Huntington Ingalls) | 533 | +0.59 (2.4) |
| 2015 to 2022 | 660 | +0.21 (1.1) |
| 2023 to 2026 | 297 | +0.76 (2.5) |
| Clean events only (no other contract for the same company within 10 days) | 209 | -0.17 (-0.4) |
| Using ITA (a US aerospace and defence fund) as the benchmark | 957 | +0.29 (1.8) |

At first the drift looked like the market under-reacting to big contracts. It did not survive the checks:

- **It disappears for clean events.** It only shows up when a company wins several contracts within days of each other, so the later contracts are the most likely cause, not a slow reaction to the first one.
- **It comes mostly from 2023-2026,** when defence stocks rallied. But it is not just the rally: using a defence fund as the benchmark only reduces the 2023-2026 drift from +0.76 to +0.64 (2.2).
- **A few companies carry much of it.** Fluor alone averages +3.31 (2.3) over 42 events.

If I had chosen a trading rule using 2015-2022, which was the plan, the drift would not have been significant enough to pick. So there is no reliable "buy after the announcement and hold" strategy in this data.

### Checks on the main result

- **Benchmark:** using ITA instead of SPY, big contracts move +0.21 (2.7) on day 0, and big new contracts +0.91 (2.5), +0.64 (2.3) of it overnight. Same story.
- **Clean events:** the overnight jump for big contracts survives: +0.27 (2.0).
- **Looking at a lot of numbers:** these tables contain over 100 averages, so a few will pass t = 2 by luck. For example, option exercises show a fall in the days before they are announced, which is the wrong direction for a leak. I only trust results that hold across several checks, like the jump for big new contracts.

### What it means

The market treats most defence contracts as non-news. It does react to big new contracts, by about 0.8% on the first full trading day, and most of that happens before the regular session opens. The drift that first looked like an opportunity came from clusters of contracts. So the question that remains is the one Phase 2 tests: now that US stocks trade 23 hours a day, can the move be captured outside regular hours, and do wide after-hours spreads eat what is left?

### What I learned

- **A result can look strong and still disappear.** The drift had a t-statistic of 2.3, but it vanished as soon as I removed overlapping events.
- **A method choice can create a result.** My first way of splitting day 0 used the full-day alpha for the overnight part. That made each stock's normal overnight return look like a reaction to the contract (t = 6.7 overall). Giving each part its own alpha and beta brought it down to 3.0, and the effect only remained where it should, in the big contracts.
- **Data access shapes research.** war.gov blocked automated downloads, so I switched to USAspending. That changed what "the date of the contract" means, which is now a limitation I need to check.
- **The event window matters,** as in my BoE study. Here, splitting day 0 at the open showed where the reaction happens, which a close-to-close return would have hidden.

## Phase 2: how the live test works

**What I am testing.** Phase 1 found that big new contracts move share prices by about 0.8%, mostly between the 4pm close and the next morning's open. Since 6 December 2026, US exchanges trade 23 hours a day. So Phase 2 asks whether the move can now be captured outside regular hours (H7, speed), and whether after-hours trading costs would eat it (H8, costs).

**The design.** From 4 January to 30 June 2027, every new contract war.gov announces for a US-listed company goes into one of two groups:

- **Test group:** contracts worth 1% or more of the company's market value. Phase 1 says these should move the price.
- **Control group:** contracts worth 0.1% to 1%. Phase 1 says these should not. If they do "react" in the live data, something is wrong with the method.

The test group will probably only have a handful of events. Each one comes with a minute-by-minute price path from 4pm to the next morning, which shows exactly when the move happens. The control group has enough events for a proper statistical test.

**The prediction is frozen before the test starts.** [PREDICTION.md](PREDICTION.md) sets out exactly what counts as an event, what I measure and what I expect. The date of the commit that adds it proves it was written before the live data came in.

**How the data is collected:**

| Part | How | Why this way |
|---|---|---|
| **Prices** (automatic) | GitHub Actions runs `live_prices.py` every weekday evening at 9:30pm New York time. It downloads minute-by-minute prices, including after-hours and pre-market trading, for every US-listed company in `tickers.csv` plus SPY and ITA. It keeps 3:55pm to 8pm and 4am to 10am New York time, and saves one compressed file per day. | Yahoo only keeps minute-by-minute prices for about a week, so they have to be collected as they happen. Each run looks back 5 days and fills in any day it missed. The prices are saved in a separate private repo, because Yahoo's data is for personal use. The results calculated from them go here. |
| **Announcements** (by hand, monthly) | I save each day's war.gov contracts page from my browser into the `announcements` folder, and `live_contracts.py` lists the contracts in them, using the same war.gov paragraph reader as before. | war.gov blocks scripts, so the pages cannot be downloaded automatically. Saving them by hand is normal use of the site. The daily email alerts also contain the contracts, and I keep them as a backup. Because the prices are recorded for every company every day, the pages can be saved later without losing anything. US government text is public domain, so the pages can go in this repo. |
| **Timing** | Every list says "FOR RELEASE AT 5 PM ET", so 5:00pm New York time is "time zero". The email alert records when subscribers are actually told. | The first email arrived at 5:28pm, 28 minutes after the list went live, so the email time cannot be time zero. It gives a second version of the paper trade instead: what someone relying on the email could have made. |
| **Trading costs** | For test-group events, I check the after-hours bid-ask spreads on a Bloomberg Terminal at the university. | Yahoo does not record bid-ask spreads. |

**The trade log.** Once a month, `paper_trades.py` applies the frozen rules to that month's contracts and the recorded prices, and rebuilds [TRADE_LOG.md](TRADE_LOG.md). For every event it shows the close-to-open move, how much of it had happened by 5:30pm, and what a paper trade would have made: buying at the first price at or after 5:10pm, selling at the next 9:30am open, minus the 0.5% cost. Every qualifying contract is included, whether the trade made money or not. The log only shows percentages, never Yahoo's prices.

**Known gaps:** Yahoo does not include the new overnight session: the first run, on 20 December 2026, found no prices at all between 8pm and 4am. So after-hours (until 8pm) and pre-market (from 4am) are what I can measure. That still covers the first three hours after the 5pm announcement. Trading outside regular hours is thin: the first run saved roughly 110 to 130 prices per company per day, out of a possible 605 minutes, because Yahoo only records a minute when there is a trade.

## Current status (beta)

What works so far:

| File | What it does |
|---|---|
| `usaspending_download.py` | Downloads every Department of Defense contract action of $7.5 million or more from USAspending.gov, one month at a time, and saves them in `contracts_usaspending.csv`. It remembers which months it has done, so it can be stopped and restarted. This is the historic data. |
| `contract_functions.py` | The rules for reading the data: award types, competition labels, month lists, reading war.gov paragraphs, and matching companies to tickers. The other scripts use these functions. |
| `match_tickers.py` | Adds the stock ticker for each company using `tickers.csv` and saves `contracts_matched.csv`. Shows the biggest companies that are not matched yet. |
| `prices.py` | Downloads daily prices from Yahoo Finance (via `yfinance`) for every matched ticker, the S&P 500 (index and SPY fund), the ITA defence fund and four exchange rates, saving one file per ticker in `prices/`. Also saves each company's currency, shares and market value in `ticker_info.csv`, and counts the contracts lost because a company has no prices. |
| `event_study.py` | The event study. Combines each company's contracts on the same day into one event, measures abnormal returns from 5 days before to 5 days after, splits day 0 into the overnight gap and the trading day, and prints the results for H1 to H6 by contract size, award type and competition. Saves `event_results.csv`, `car_by_size.png` and `gap_vs_trading_day.png`. |
| `robustness.py` | Checks whether the result for contracts worth 1% or more of the company holds up: which companies the events come from (and leaving out the three biggest), 2015-2022 vs 2023-2026, "clean" events with no other contract for the same company within 10 days, and award type and competition within the big contracts. |
| `live_prices.py` | Phase 2. Records minute-by-minute prices, including after-hours and pre-market trading, for every US-listed company in `tickers.csv` plus SPY and ITA. Run every weekday by GitHub Actions in my private data repo. |
| `live_contracts.py` | Phase 2. Reads the war.gov pages I save by hand into `announcements/` and lists every contract in them, matched to tickers, in `live_contracts.csv`. |
| `PREDICTION.md` | Phase 2. The prediction, frozen before the live test starts. |
| `paper_trades.py` | Phase 2. Applies the frozen rules to the contracts in `live_contracts.csv` and the minute-by-minute prices in my private data repo. Saves every trade in `paper_trades.csv` and rebuilds `TRADE_LOG.md`. Share counts are saved in `live_shares.csv` the first time each company is looked up, so re-running it later does not move an old trade into a different group. |
| `TRADE_LOG.md` | Phase 2. The running log of every paper trade, with a summary for the test and control groups. Updated monthly. |
| `tickers.csv` | My list of company names and their tickers, with start and end dates for mergers. |
| `test_contract_functions.py` | 163 tests using normal, boundary and erroneous data, including real war.gov pages and real USAspending API results saved in `sample_data/`. |
| `scraper.py` | Was meant to download war.gov's daily announcement pages, but war.gov blocks automated downloads (status code 403), so it is not used. Its paragraph reader lives on in `contract_functions.py` and reads the pages I save by hand for Phase 2. |

Still to do:

1. Run the live test from 4 January to 30 June 2027, saving the war.gov pages and updating the trade log once a month
2. Check a sample of USAspending dates against the dates war.gov announced the contracts
3. Analyse the live test and write up Phase 2
4. Optional: repeat Phase 1 with a database that keeps delisted companies and real historical market values (e.g. Datastream)

## Event study method

This builds on the method from my BoE study, with three changes.

**1. One event per company per day.** Lockheed Martin wins a contract almost every trading day, so all of a company's contracts on the same date are added together into one event. The award type and competition label come from the biggest contract that day. Funding-only actions are left out because they are not new information.

**2. Day 0 is the first trading day after the contract.** Contracts are announced at 5pm New York time, after the market closes, so day 0 is the first full trading session after the news. A contract signed on a Saturday has Monday as day 0.

**3. A market model instead of a simple market adjustment.** In my BoE study the abnormal return was the bank's return minus the FTSE 100's return, which assumes every bank moves one-for-one with the market. Defence companies usually move less than the market, so this time each company gets its own alpha and beta, estimated from trading days -250 to -31 (about a year, stopping a month early so the contract cannot affect them):

```
expected return = alpha + beta x market return
abnormal return = actual return - expected return
```

The market is SPY, a fund that tracks the S&P 500. Its opening prices are real trades, which matters for the next part.

**Splitting day 0 (H4).** Day 0's return is split into the overnight gap (yesterday's 4pm close to today's 9:30am open, when there is only thin after-hours and pre-market trading) and the trading day (today's open to today's close, which a trader could capture by buying at the open). Opening prices are adjusted for dividends in the same way as closing prices, so the two parts multiply back to the full day's return. Stocks behave differently overnight and during the day (many earn most of their normal return overnight), so each part gets its own alpha and beta. My first version used the full-day model for both parts, and that made a normal overnight return look like a reaction to the contract.

**Size (H2).** Each contract's value is compared with the company's market value the day before day 0, in dollars (London, Paris, Frankfurt, Sydney and Tokyo prices are converted using that day's exchange rate). Events are grouped into under 0.01%, 0.01% to 0.1%, 0.1% to 1%, and 1% or more.

**t-statistics.** Each average comes with a t-statistic: the average divided by its standard error. Roughly, anything above 2 or below -2 is unlikely to be luck at the 5% level.

**Checking it works.** Before running it on real data, I ran it on made-up prices with known effects planted in them (a +3% overnight jump and a +1% trading-day rise for the big contracts, and nothing for the small ones). It found them, and it recovered the betas I had used.

## Data

**Source:** [USAspending.gov](https://www.usaspending.gov), the US government's official database of federal spending. Its [API](https://api.usaspending.gov) is free and public, with no key or login needed.

I first tried downloading war.gov's daily announcement pages, but war.gov blocks automated downloads, so I switched to USAspending. It records the same contracts, and the information comes in proper columns instead of having to be read out of sentences.

For each month from January 2015 to August 2026, the script asks for Department of Defense contracts (award types A, B, C and D: BPA calls, purchase orders, delivery orders and definitive contracts), sorted biggest first, and keeps going until the amounts drop below $7.5 million. It then asks for the same month twice more, once for competed contracts and once for non-competed ones, to label each contract's competition.

| Column | Meaning | Example |
|---|---|---|
| Action date | The date the contract action was signed | 2024-03-21 |
| Agency | The part of the department that awarded it | Department of the Navy |
| Company | The company that won it | METRO MACHINE CORP. |
| Amount ($) | The money committed in this action | 311193234 |
| Award type | Mod 0 on its own → New contract; Mod 0 under a bigger contract → Order on existing contract; action type G → Option; action type C → Funding only; anything else → Modification | New contract |
| Competition | Competed, Not competed, or Not stated | Competed |
| Award ID, Mod | The contract number and which change to it this is | N0002424C4418, 0 |
| Description | The government's short description | USS BATAAN (LHD 5)FY 24 DSRA |
| NAICS, PSC | Industry and product codes | 336611, J998 |

"Funding only" actions just add money to work that was already agreed, so they are not news. The event study leaves them out.

## Matching companies to tickers

Companies are matched by keyword after removing spaces and capital letters, so "L3 Harris" and "L3Harris" both match. Some keywords have start and end dates because of mergers. For example, "Raytheon" means the old Raytheon Co. (RTN) before 3 April 2020 and RTX from that day.

Many contract winners are private companies (e.g. General Atomics, Sierra Nevada, SpaceX), joint ventures (e.g. United Launch Alliance) or non-profits (e.g. MITRE, MIT) and will never match because they have no share price.

Not every winner is a defence company. The department also buys military health insurance (Humana, UnitedHealth, Centene), medicines and Covid vaccines (Pfizer, Moderna) and fuel (Valero, BP). These are in `tickers.csv` too, and the NAICS industry code can be used to study defence and non-defence companies separately.

## Limitations of the beta

- **Signed date, not announcement date:** USAspending records the date a contract was signed. war.gov usually announces contracts the same day, but not always. I will check a sample by hand against war.gov's pages.
- **Amount committed, not headline value:** war.gov announces a contract's face value. USAspending's amount is the money committed in that action, which can be much smaller, for example when a contract has a large ceiling but is paid for order by order. Some announced contracts will therefore be missing or show a smaller amount.
- **90-day delay:** the Department of Defense publishes its contract data on USAspending 90 days late. That is fine for the historic phase, but it cannot be used for the live phase.
- **Data quality:** the Department of Defense's own inspector general has found quality problems in the data it submits to USAspending.
- **Delisted companies:** Yahoo Finance may not have prices for companies that no longer exist (e.g. RTN, LLL). Leaving them out would create survivorship bias. `prices.py` reports exactly how many contracts this affects.
- **Market values are estimates:** Yahoo only gives today's number of shares, so a company's market value on a past date is estimated as today's shares times that day's price. Companies that bought back or issued lots of shares since then will be a bit off.
- **Prices are not in this repository:** Yahoo Finance data is meant for personal use rather than sharing, so the `prices/` folder is left out. Running `prices.py` downloads it again.
- **Events overlap:** big companies have events on most days, so their event windows overlap and their estimation windows contain other contracts. Contracts on the same day for different companies are also not independent. Both make the t-statistics look stronger than they really are, so results with a t-statistic only just above 2 should be treated with caution.
- **Different trading calendars:** for companies listed outside the US, days when the US market was closed are left out of the estimation window.
- **Companies listed recently:** contracts won before a company was listed (e.g. Amentum before 2024, Palantir before 2020) have no prices before them, so they are left out.
- **Joint ventures:** contracts won by joint ventures (e.g. Bell Boeing) are matched to just one of the partners.

## How to run

Create a virtual environment (a private folder of packages for this project) and install the packages into it. On a Mac with Homebrew Python this is required, because pip refuses to install packages system-wide:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run `source .venv/bin/activate` again in every new Terminal window before running the scripts.

Run the tests first:

```bash
python test_contract_functions.py
```

Download the historic data. It makes roughly 2,000 requests and should take about an hour. It can be stopped and started again.

```bash
python usaspending_download.py
```

Match the companies to tickers:

```bash
python match_tickers.py
```

Download the prices. It should take around 5 to 10 minutes and can be stopped and started again:

```bash
python prices.py
```

Run the event study. It should take less than a minute:

```bash
python event_study.py
```

Run the robustness checks:

```bash
python robustness.py
```

**Phase 2.** `live_prices.py` runs by itself on GitHub every weekday (in the private data repo). It can also be run by hand from the Actions tab there. Once a month:

1. Pull the latest prices into the private data repo, which sits next to this one in the same folder:

```bash
cd ../Defence-Contracts-Live-Data
git pull
cd ../Defence-Contract-Awards-US-Stocks
```

2. Save that month's war.gov pages into `announcements/` and list their contracts:

```bash
python live_contracts.py
```

3. Work out the paper trades and rebuild the trade log:

```bash
python paper_trades.py
```

## Sources

- [USAspending.gov](https://www.usaspending.gov) and its [API documentation](https://api.usaspending.gov/docs/endpoints)
- [war.gov Contracts](https://www.war.gov/News/Contracts/)
- Palkar, D., Larson, S. and Larson, R. (2012), "The valuation effects of military contract awards surrounding 11th September", *Applied Financial Economics*, 22(2), pp. 147–164
- [Yahoo Finance](https://finance.yahoo.com/) and the [yfinance documentation](https://ranaroussi.github.io/yfinance/)
