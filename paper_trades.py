# Works out the Phase 2 paper trades, following the rules frozen in PREDICTION.md
# For every new contract a US-listed company wins during the test, it looks up the prices the
# robot recorded and works out what happened between the 4pm close and the next morning's open,
# and what a paper trade bought after hours would have made
# It saves every trade in paper_trades.csv and a readable summary in TRADE_LOG.md
# Run it once a month, after live_contracts.py, with the private data repo pulled next to this one

# Importing the necessary libraries
import yfinance as yf
import pandas as pd
import time
import os

from contract_functions import get_live_tickers, mean_and_t_stat
from contract_functions import add_minutes, last_price_at_or_before, first_trade_at_or_after
from contract_functions import percent_change, next_trading_day, get_test_group


# Settings
# The contracts listed by live_contracts.py, and the minute-by-minute prices in my private data repo
# (both repos are in the same Finance Projects folder, so the data repo is one folder up)
contracts_file = "live_contracts.csv"
live_data_folder = os.path.join("..", "Defence-Contracts-Live-Data", "live_data")

# The time each day's email alert arrived, in New York time (filled in once a month)
email_times_file = "email_times.csv"

# Share counts are saved the first time each company is looked up, so re-running the script
# later in the year does not move an old trade into a different group
shares_file = "live_shares.csv"

# What the script saves
trades_file = "paper_trades.csv"
log_file = "TRADE_LOG.md"

# The test period and rules from PREDICTION.md
test_start = "2027-01-04"
test_end = "2027-06-30"
release_time = "17:00"                    # time zero: the lists say "FOR RELEASE AT 5 PM ET"
buy_time = add_minutes(release_time, 10)  # the paper trade buys at the first price at or after 5:10pm
after_hours_start = "16:00"
after_hours_end = "20:00"
cost_percent = 0.5                        # assumed round-trip cost of trading after hours

# The times we check how far the price has moved by (19:59 is the last minute before 8pm)
checkpoints = ["17:30", "18:00", "19:59"]
checkpoint_names = ["By 5:30pm (%)", "By 6pm (%)", "By 8pm (%)"]

# The market benchmark
market_ticker = "SPY"

# Seconds to wait between downloads so we do not get blocked by Yahoo
wait_seconds = 1







# Defining a function to show a percentage with a + or - sign, e.g. 0.8512 becomes "+0.85%"
def show(value):
    if value == "":
        return "–"
    if round(value, 2) == 0:
        return "0.00%"
    return "{:+.2f}%".format(value)


# Defining a function to show an average with its t-statistic, e.g. "+0.85% (t = 1.2)"
def show_average(values):
    if len(values) == 0:
        return "–"

    result = mean_and_t_stat(values)
    if len(values) < 2:
        return show(result[0])

    return show(result[0]) + " (t = " + "{:.1f}".format(result[1]) + ")"


# Defining a function to get one ticker's daily opening and closing prices from Yahoo
# It gives back [dates, opens, closes], with dates as "YYYY-MM-DD" text
def get_daily_prices(ticker, start_date, end_date):
    data = yf.download([ticker], start=start_date, end=end_date, interval="1d", auto_adjust=False, progress=False)

    if len(data) == 0:
        return [[], [], []]

    # Downloads usually have two levels of column names (price type, then ticker)
    if data.columns.nlevels == 2:
        opens = data["Open"][ticker].tolist()
        closes = data["Close"][ticker].tolist()
    else:
        opens = data["Open"].tolist()
        closes = data["Close"].tolist()

    dates = []
    for date in data.index:
        dates.append(date.strftime("%Y-%m-%d"))

    return [dates, opens, closes]


# Defining a function to get one ticker's after-hours trades on one day from the recorded prices
# It gives back [times, opening prices, closing prices] for each minute between 4pm and 8pm
def get_after_hours(day_prices, ticker):
    rows = day_prices.loc[day_prices["Ticker"] == ticker]
    rows = rows.loc[(rows["Time"] >= after_hours_start) & (rows["Time"] < after_hours_end)]
    rows = rows.sort_values("Time")

    return [rows["Time"].tolist(), rows["Open"].tolist(), rows["Close"].tolist()]







# STEP 1: pick out the contracts that count (see "What counts as an event" in PREDICTION.md)
contracts = pd.read_csv(contracts_file, keep_default_na=False)
contracts["Amount ($)"] = pd.to_numeric(contracts["Amount ($)"], errors="coerce").fillna(0)

ticker_table = pd.read_csv("tickers.csv", keep_default_na=False)
live_tickers = get_live_tickers(ticker_table.values.tolist())

in_test = (contracts["Announcement date"] >= test_start) & (contracts["Announcement date"] <= test_end)
us_listed = contracts["Ticker"].isin(live_tickers)
single_awardee = contracts["Multiple awardees"].astype(str) == "False"
new_contract = contracts["Award type"] == "New contract"
has_amount = contracts["Amount ($)"] > 0

chosen = contracts.loc[in_test & us_listed & single_awardee & new_contract & has_amount]
print("New single-company contracts for US-listed companies during the test:", len(chosen))

# If a company wins several contracts on the same day, they are added together into one event
events = chosen.groupby(["Announcement date", "Ticker"]).agg(
    Company=("Company", "first"),
    Contracts=("Company", "count"),
    Amount=("Amount ($)", "sum")
).reset_index()
print("Events (company-days):", len(events))







# STEP 2: get each company's number of shares, keeping any we looked up before
shares = {}
shares_checked = {}

if os.path.exists(shares_file):
    saved = pd.read_csv(shares_file, keep_default_na=False)
    for i in range(len(saved)):
        shares[saved["Ticker"][i]] = float(saved["Shares outstanding"][i])
        shares_checked[saved["Ticker"][i]] = saved["Date checked"][i]

today = pd.Timestamp.now(tz="America/New_York").strftime("%Y-%m-%d")

for ticker in sorted(events["Ticker"].unique()):
    if ticker not in shares:
        number = 0
        try:
            info = yf.Ticker(ticker).info
            if info.get("sharesOutstanding") is not None:
                number = float(info.get("sharesOutstanding"))
        except Exception:
            number = 0

        if number > 0:
            shares[ticker] = number
            shares_checked[ticker] = today
        time.sleep(wait_seconds)

shares_rows = []
for ticker in sorted(shares):
    shares_rows.append([ticker, shares[ticker], shares_checked[ticker]])
pd.DataFrame(shares_rows, columns=["Ticker", "Shares outstanding", "Date checked"]).to_csv(shares_file, index=False)







# STEP 3: download the official 4pm closes and 9:30am opens for these companies and SPY
daily = {}

if len(events) > 0:
    first_date = events["Announcement date"].min()
    # Go 10 days past the last event so the next trading day is included
    last_date = (pd.Timestamp(events["Announcement date"].max()) + pd.Timedelta(days=10)).strftime("%Y-%m-%d")

    for ticker in sorted(events["Ticker"].unique()) + [market_ticker]:
        daily[ticker] = get_daily_prices(ticker, first_date, last_date)
        time.sleep(wait_seconds)

# Load the email arrival times, if the file has been filled in
email_times = {}
if os.path.exists(email_times_file):
    saved = pd.read_csv(email_times_file, keep_default_na=False)
    for i in range(len(saved)):
        email_times[saved["Announcement date"][i]] = saved["Email time (New York)"][i]







# STEP 4: work out what happened after each event
# Creating empty lists to store each trade, and any events we could not measure (with the reason)
trade_rows = []
skipped = []
too_small = 0
minute_files = {}

for i in range(len(events)):
    date = events["Announcement date"][i]
    ticker = events["Ticker"][i]
    company = events["Company"][i]
    amount = events["Amount"][i]

    dates = daily[ticker][0]
    opens = daily[ticker][1]
    closes = daily[ticker][2]
    market_dates = daily[market_ticker][0]
    market_opens = daily[market_ticker][1]
    market_closes = daily[market_ticker][2]

    # Check we have everything we need
    next_day = next_trading_day(dates, date)
    minute_file = os.path.join(live_data_folder, date + ".csv.gz")

    if date not in dates or date not in market_dates:
        skipped.append([date, ticker, company, "No closing price on the announcement day"])
        continue
    if next_day == "" or next_day not in market_dates:
        skipped.append([date, ticker, company, "The next morning's prices are not available yet"])
        continue
    if ticker not in shares:
        skipped.append([date, ticker, company, "No share count"])
        continue
    if not os.path.exists(minute_file):
        skipped.append([date, ticker, company, "No after-hours prices recorded that day"])
        continue

    # Size of the contract compared with the company, using that day's 4pm close
    close = closes[dates.index(date)]
    next_open = opens[dates.index(next_day)]
    market_close = market_closes[market_dates.index(date)]
    market_next_open = market_opens[market_dates.index(next_day)]

    market_value = shares[ticker] * close
    percent_of_value = amount / market_value * 100
    group = get_test_group(percent_of_value)

    if group == "":
        too_small = too_small + 1
        continue

    # Load that day's recorded prices (only once per day)
    if date not in minute_files:
        minute_files[date] = pd.read_csv(minute_file)
    day_prices = minute_files[date]

    after_hours = get_after_hours(day_prices, ticker)
    market_after_hours = get_after_hours(day_prices, market_ticker)

    # The close-to-open move, minus SPY's move over the same time
    close_to_open = percent_change(close, next_open) - percent_change(market_close, market_next_open)

    # How far it had moved by each checkpoint. With no trade since 4pm, the price is still the close
    moves = []
    for checkpoint in checkpoints:
        price = last_price_at_or_before(after_hours[0], after_hours[2], checkpoint)
        market_price = last_price_at_or_before(market_after_hours[0], market_after_hours[2], checkpoint)
        if price == 0:
            price = close
        if market_price == 0:
            market_price = market_close
        moves.append(percent_change(close, price) - percent_change(market_close, market_price))

    # The paper trade: buy at the first trade at or after 5:10pm, sell at the next 9:30am open, minus costs
    # It is only possible if somebody traded the stock between 5:10pm and 8pm
    bought = first_trade_at_or_after(after_hours[0], after_hours[1], buy_time, after_hours_end)
    trade = ""
    trade_not_adjusted = ""

    if bought[1] > 0:
        market_bought = first_trade_at_or_after(market_after_hours[0], market_after_hours[1], bought[0], after_hours_end)
        if market_bought[1] == 0:
            market_bought = ["", last_price_at_or_before(market_after_hours[0], market_after_hours[2], bought[0])]

        stock_return = percent_change(bought[1], next_open)
        trade = stock_return - percent_change(market_bought[1], market_next_open) - cost_percent
        trade_not_adjusted = stock_return - cost_percent

    # The same trade for someone who waits for the email and buys 10 minutes after it arrives
    email_time = ""
    email_bought = ["", 0]
    email_trade = ""

    if date in email_times:
        email_time = email_times[date]
        email_bought = first_trade_at_or_after(after_hours[0], after_hours[1], add_minutes(email_time, 10), after_hours_end)

        if email_bought[1] > 0:
            market_bought = first_trade_at_or_after(market_after_hours[0], market_after_hours[1], email_bought[0], after_hours_end)
            if market_bought[1] == 0:
                market_bought = ["", last_price_at_or_before(market_after_hours[0], market_after_hours[2], email_bought[0])]
            email_trade = percent_change(email_bought[1], next_open) - percent_change(market_bought[1], market_next_open) - cost_percent

    trade_rows.append([
        date,
        next_day,
        ticker,
        company,
        events["Contracts"][i],
        amount,
        percent_of_value,
        group,
        close_to_open,
        moves[0],
        moves[1],
        moves[2],
        bought[0],
        trade,
        trade_not_adjusted,
        email_time,
        email_bought[0],
        email_trade
    ])

print("Measured:", len(trade_rows), "| too small for either group:", too_small, "| could not measure:", len(skipped))







# STEP 5: save every trade
trade_column_names = [
    "Announcement date", "Next trading day", "Ticker", "Company", "Contracts", "Amount ($)",
    "% of market value", "Group", "Close to open (%)"
] + checkpoint_names + [
    "Bought at", "Paper trade after costs (%)", "Paper trade after costs, not market-adjusted (%)",
    "Email time", "Bought at (email)", "Paper trade after costs, email (%)"
]
trades = pd.DataFrame(trade_rows, columns=trade_column_names)
trades.to_csv(trades_file, index=False)







# STEP 6: write the trade log
# Creating a list of lines, which are joined together and saved as TRADE_LOG.md at the end
lines = []
lines.append("# Paper trade log (Phase 2)")
lines.append("")
lines.append("Updated " + today + ". This file is made by `paper_trades.py`, which follows the rules frozen in [PREDICTION.md](PREDICTION.md) before the test started. The test runs from 4 January to 30 June 2027 and this log is updated once a month.")
lines.append("")
lines.append("Every new contract a US-listed company wins is included, whether the trade made money or not. All moves are market-adjusted: the company's percentage change minus SPY's over the same time. The paper trade buys at the first price at or after 5:10pm New York time and sells at the next 9:30am open, minus an assumed " + str(cost_percent) + "% cost for trading after hours.")
lines.append("")

if len(trades) == 0:
    lines.append("No trades yet.")

else:
    lines.append("## Summary")
    lines.append("")
    lines.append("| | Test group (1% or more of the company) | Control group (0.1% to 1%) |")
    lines.append("|---|---|---|")

    # Creating a dictionary of summary cells for each group
    summary = {}
    for group in ["Test", "Control"]:
        rows = trades.loc[trades["Group"] == group]
        close_to_open = rows["Close to open (%)"].tolist()
        by_530 = rows["By 5:30pm (%)"].tolist()
        paper = []
        email = []
        winners = 0
        for value in rows["Paper trade after costs (%)"]:
            if value != "":
                paper.append(value)
                if value > 0:
                    winners = winners + 1
        for value in rows["Paper trade after costs, email (%)"]:
            if value != "":
                email.append(value)

        # P3: the share of the average close-to-open move that had happened by 5:30pm
        share = "–"
        if len(rows) > 0 and sum(close_to_open) > 0:
            share = "{:.0f}%".format(sum(by_530) / sum(close_to_open) * 100)

        summary[group] = [
            str(len(rows)),
            show_average(close_to_open),
            show_average(by_530),
            share,
            str(len(paper)) + " of " + str(len(rows)),
            show_average(paper),
            str(winners) + " of " + str(len(paper)),
            show_average(email)
        ]

    labels = [
        "Events",
        "Average close-to-open move",
        "Average move by 5:30pm",
        "Share of the move done by 5:30pm",
        "Paper trades possible (someone traded between 5:10pm and 8pm)",
        "Average paper trade after costs",
        "Paper trades that made money after costs",
        "Average paper trade after costs, buying 10 minutes after the email"
    ]
    for j in range(len(labels)):
        lines.append("| " + labels[j] + " | " + summary["Test"][j] + " | " + summary["Control"][j] + " |")

    lines.append("")
    lines.append("t-statistics are in brackets. Roughly, a t-statistic above 2 or below -2 means an average is unlikely to be down to chance alone. The test group will only have a handful of events, so its results are case studies rather than proof.")
    lines.append("")
    lines.append("## Every trade")
    lines.append("")
    lines.append("| Date | Company | Ticker | Contract | % of company | Group | Close to open | By 5:30pm | Paper trade after costs |")
    lines.append("|---|---|---|---|---|---|---|---|---|")

    for j in range(len(trades)):
        row = trades.iloc[j]
        contract = "${:,.1f}m".format(row["Amount ($)"] / 1000000)
        if row["Contracts"] > 1:
            contract = contract + " (" + str(row["Contracts"]) + " contracts)"
        lines.append("| " + row["Announcement date"] + " | " + row["Company"] + " | " + row["Ticker"] + " | " + contract
                     + " | " + "{:.2f}%".format(row["% of market value"]) + " | " + row["Group"]
                     + " | " + show(row["Close to open (%)"]) + " | " + show(row["By 5:30pm (%)"])
                     + " | " + show(row["Paper trade after costs (%)"]) + " |")

if len(skipped) > 0:
    lines.append("")
    lines.append("## Events that could not be measured")
    lines.append("")
    lines.append("| Date | Company | Ticker | Reason |")
    lines.append("|---|---|---|---|")
    for row in skipped:
        lines.append("| " + row[0] + " | " + row[2] + " | " + row[1] + " | " + row[3] + " |")

lines.append("")
lines.append("Prices come from Yahoo Finance, recorded every weekday evening by GitHub Actions and kept in a private repo. Only the results are published here.")

file = open(log_file, "w", encoding="utf-8")
file.write("\n".join(lines) + "\n")
file.close()

print("Saved", len(trades), "trades in", trades_file, "and the log in", log_file)
