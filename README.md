# US Defence Contract Awards and Defence Stocks (beta)

## Research question

Do the share prices of US-listed companies react when the US Department of War (formerly the Department of Defense) announces that they have won a contract, and if they do, could that reaction actually be traded?

Every business day at 5pm Eastern time, the department publishes every contract it has awarded worth $7.5 million or more. That is an hour after the US stock market closes, so anyone who wants to trade on the news has to wait for the next morning's open, by which point the price may already have moved.

This follows on from my [Bank of England event study](https://github.com/ranveerme/Bank-of-England-Decisions-UK-Bank-Stocks). That project asked whether an announcement moves prices. This one also asks whether the move can be captured after costs. It also gives a much bigger sample: thousands of contract awards instead of 16 rate decisions.

**This is a paper-trading research project. No real money is involved.**

## Hypotheses

I broke the main question into six smaller ones:

- **H1 – Announcement effect:** companies that win a contract earn positive abnormal returns on the first trading day after the announcement.
- **H2 – Size relative to the company:** the effect is bigger when the contract is large compared with the company's market value. A $50 million contract should mean nothing to Lockheed Martin but a lot to a small drone maker.
- **H3 – New news vs old news:** brand new, competitively bid contracts move prices more than modifications, option exercises and orders on contracts that already existed.
- **H4 – Can it be traded?** Most of the reaction happens overnight (from the close to the next day's open), before anyone can trade, so the part left during the trading day is too small to survive costs.
- **H5 – Drift:** smaller, less-followed companies keep drifting upwards for a few days after the announcement because the market under-reacts at first.
- **H6 – Leaks:** shares rise in the days *before* the announcement, which would suggest the news leaked and someone traded on it early.

H4 and H5 pull in opposite directions, which is what makes the result interesting either way.

These are hypotheses, *not* assumptions that the results must support.

## Project plan

**Phase 1 – Historic (2015 to 2026).** Download every Department of Defense contract action of $7.5 million or more, match the winning companies to their share prices, and run the event study for H1 to H6. Whatever survives becomes one simple trading rule, e.g. "buy at the next open if the contract is at least X% of market value and is a new competitive award, sell at the close three days later".

**Phase 2 – Live.** Write the rule into this README and commit it *before* the live test starts, so the dated commit shows it was not changed afterwards. Then collect each evening's new contract announcements, log paper trades and compare the live results with the backtest for at least three months.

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
| `tickers.csv` | My list of company names and their tickers, with start and end dates for mergers. |
| `test_contract_functions.py` | 125 tests using normal, boundary and erroneous data, including real war.gov pages and real USAspending API results saved in `sample_data/`. |
| `scraper.py` | Reads war.gov's daily announcement pages. war.gov currently blocks automated downloads (status code 403), so this is not used for now. It may be useful for the live phase if war.gov offers a route that allows scripts. |

Still to do:

1. Write up the event study results
2. Backtest trading rules with realistic costs, choosing them on 2015-2022 and checking them on 2023-2026
3. Find a data source for the live phase that allows automated access
4. Freeze the trading rule and start the live paper-trading log

## Event study method

This builds on the method from my BoE study, with three changes.

**1. One event per company per day.** Lockheed Martin wins a contract almost every trading day, so all of a company's contracts on the same date are added together into one event. The award type and competition label come from the biggest contract that day. Funding-only actions are left out because they are not new information.

**2. Day 0 is the first trading day after the contract.** Contracts are announced at 5pm New York time, after the market closes, so day 0 is the first chance to trade on the news. A contract signed on a Saturday has Monday as day 0.

**3. A market model instead of a simple market adjustment.** In my BoE study the abnormal return was the bank's return minus the FTSE 100's return, which assumes every bank moves one-for-one with the market. Defence companies usually move less than the market, so this time each company gets its own alpha and beta, estimated from trading days -250 to -31 (about a year, stopping a month early so the contract cannot affect them):

```
expected return = alpha + beta x market return
abnormal return = actual return - expected return
```

The market is SPY, a fund that tracks the S&P 500. Its opening prices are real trades, which matters for the next part.

**Splitting day 0 (H4).** Day 0's return is split into the overnight gap (yesterday's close to today's open, which nobody could trade on) and the trading day (today's open to today's close, which a trader could capture by buying at the open). Opening prices are adjusted for dividends in the same way as closing prices, so the two parts multiply back to the full day's return. Stocks behave differently overnight and during the day (many earn most of their normal return overnight), so each part gets its own alpha and beta. My first version used the full-day model for both parts, and that made a normal overnight return look like a reaction to the contract.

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

"Funding only" actions just add money to work that was already agreed, so they are probably not news. The event study will most likely leave them out.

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

## Sources

- [USAspending.gov](https://www.usaspending.gov) and its [API documentation](https://api.usaspending.gov/docs/endpoints)
- [war.gov Contracts](https://www.war.gov/News/Contracts/)
- Palkar, D., Larson, S. and Larson, R. (2012), "The valuation effects of military contract awards surrounding 11th September", *Applied Financial Economics*, 22(2), pp. 147–164
- [Yahoo Finance](https://finance.yahoo.com/) and the [yfinance documentation](https://ranaroussi.github.io/yfinance/)
