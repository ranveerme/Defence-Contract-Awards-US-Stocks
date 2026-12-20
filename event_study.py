# The event study (step 3): do share prices react when a company wins a defence contract?
# For each contract, it compares how the company's shares actually moved with how the market model
# says they should have moved. The difference is the "abnormal return"
# It tests H1 (announcement effect), H2 (size), H3 (new vs old news), H4 (overnight vs trading day),
# H5 (drift afterwards) and H6 (moves before the announcement)

# Importing the necessary libraries
import pandas as pd
import matplotlib.pyplot as plt
import math
import os

from contract_functions import make_file_name, find_day_zero, get_value_on, estimate_alpha_beta
from contract_functions import mean_and_t_stat, size_groups, get_size_group, market_value_in_usd


# Settings
contracts_file = "contracts_matched.csv"
info_file = "ticker_info.csv"
prices_folder = "prices"
results_file = "event_results.csv"

# Our market benchmark. SPY is a fund that tracks the S&P 500. We use it instead of the index itself
# because its opening prices are real trades, which we need for the overnight gap (H4)
market_ticker = "SPY"

# The estimation window: trading days -250 to -31 (about a year before day 0) are used to work out
# each stock's alpha and beta. It stops a month early so the contract itself cannot affect them
estimation_start = -250
estimation_end = -31
minimum_estimation_days = 120

# The event window: 5 trading days either side of day 0
window_before = 5
window_after = 5







# Defining a function to load one ticker's prices and work out its daily returns
# It gives back a dictionary of lists (dates, returns and so on), or None if there is no price file
def load_prices(ticker):
    file_path = os.path.join(prices_folder, make_file_name(ticker))

    if not os.path.exists(file_path):
        return None

    table = pd.read_csv(file_path)

    # Keep just the "YYYY-MM-DD" part of each date
    table["Date"] = table["Date"].astype(str).str[0:10]

    # Yahoo's "Adj Close" is adjusted for dividends and splits, so returns based on it include dividends
    previous_adj_close = table["Adj Close"].shift(1)
    table["Return"] = table["Adj Close"] / previous_adj_close - 1

    # Adjust the opening price in the same way as the closing price, so the overnight gap and the
    # trading day multiply back to exactly the full day's return
    table["Adj Open"] = table["Open"] * table["Adj Close"] / table["Close"]
    table["Gap"] = table["Adj Open"] / previous_adj_close - 1
    table["Trading day"] = table["Adj Close"] / table["Adj Open"] - 1

    # A dictionary lets us look up each list by its name, e.g. prices["returns"]
    return {
        "dates": list(table["Date"]),
        "returns": list(table["Return"]),
        "gaps": list(table["Gap"]),
        "trading days": list(table["Trading day"]),
        "closes": list(table["Close"])
    }





# Defining a function to check that a value is a real number (not missing, NaN or infinite)
def is_number(value):
    if value is None:
        return False
    return math.isfinite(value)





# Defining a function to line up the market's lists with a stock's trading days
# Markets outside the US have different holidays, so on some days the market value is missing (None)
def line_up_market(stock, market):
    market_returns = []
    market_gaps = []
    market_trading_days = []

    for date in stock["dates"]:
        position = find_day_zero(market["dates"], date) - 1

        # find_day_zero gives -1 when the date is after the last market date
        if find_day_zero(market["dates"], date) == -1:
            position = len(market["dates"]) - 1

        if position >= 0 and market["dates"][position] == date:
            market_returns.append(market["returns"][position])
            market_gaps.append(market["gaps"][position])
            market_trading_days.append(market["trading days"][position])
        else:
            market_returns.append(None)
            market_gaps.append(None)
            market_trading_days.append(None)

    stock["market returns"] = market_returns
    stock["market gaps"] = market_gaps
    stock["market trading days"] = market_trading_days





# Defining a function to measure the abnormal returns around one contract
# It gives back [results, ""] if it worked, or [None, reason] if the event has to be left out
def analyse_event(prices, contract_date):
    dates = prices["dates"]
    day_zero = find_day_zero(dates, contract_date)

    if day_zero == -1:
        return [None, "No trading day after the contract yet"]
    if day_zero + estimation_start < 1:
        return [None, "Not enough price history before the contract"]
    if day_zero + window_after >= len(dates):
        return [None, "Not enough prices after the contract"]

    # Collect the returns in the estimation window, skipping days where either is missing
    stock_returns = []
    market_returns = []
    for position in range(day_zero + estimation_start, day_zero + estimation_end + 1):
        stock_return = prices["returns"][position]
        market_return = prices["market returns"][position]
        if is_number(stock_return) and is_number(market_return):
            stock_returns.append(stock_return)
            market_returns.append(market_return)

    if len(stock_returns) < minimum_estimation_days:
        return [None, "Not enough price history before the contract"]

    model = estimate_alpha_beta(stock_returns, market_returns)
    if model is None:
        return [None, "Could not estimate beta"]

    alpha = model[0]
    beta = model[1]

    # Abnormal return each day = actual return - (alpha + beta x market return)
    abnormal_returns = []
    for day in range(-window_before, window_after + 1):
        position = day_zero + day
        stock_return = prices["returns"][position]
        market_return = prices["market returns"][position]

        if not is_number(stock_return) or not is_number(market_return):
            return [None, "Missing prices in the event window"]

        abnormal_returns.append(stock_return - (alpha + beta * market_return))

    # Split day 0 into the overnight gap and the trading day (H4)
    # Stocks behave differently overnight and during the day (many stocks earn most of their normal
    # return overnight), so each part gets its own alpha and beta from the same estimation window.
    # Otherwise a stock's normal overnight return would look like a reaction to the contract
    stock_gaps = []
    market_gaps = []
    stock_trading_days = []
    market_trading_days = []
    for position in range(day_zero + estimation_start, day_zero + estimation_end + 1):
        if is_number(prices["gaps"][position]) and is_number(prices["market gaps"][position]):
            stock_gaps.append(prices["gaps"][position])
            market_gaps.append(prices["market gaps"][position])
        if is_number(prices["trading days"][position]) and is_number(prices["market trading days"][position]):
            stock_trading_days.append(prices["trading days"][position])
            market_trading_days.append(prices["market trading days"][position])

    if len(stock_gaps) < minimum_estimation_days or len(stock_trading_days) < minimum_estimation_days:
        return [None, "Not enough opening prices before the contract"]

    gap_model = estimate_alpha_beta(stock_gaps, market_gaps)
    trading_day_model = estimate_alpha_beta(stock_trading_days, market_trading_days)
    if gap_model is None or trading_day_model is None:
        return [None, "Could not estimate beta"]

    stock_gap = prices["gaps"][day_zero]
    market_gap = prices["market gaps"][day_zero]
    stock_trading_day = prices["trading days"][day_zero]
    market_trading_day = prices["market trading days"][day_zero]

    if not is_number(stock_gap) or not is_number(market_gap) or not is_number(stock_trading_day) or not is_number(market_trading_day):
        return [None, "Missing opening price on day 0"]

    gap_abnormal = stock_gap - (gap_model[0] + gap_model[1] * market_gap)
    trading_day_abnormal = stock_trading_day - (trading_day_model[0] + trading_day_model[1] * market_trading_day)

    return [[day_zero, alpha, beta, len(stock_returns), abnormal_returns, gap_abnormal, trading_day_abnormal], ""]







# STEP 1: load the contracts and combine each company's contracts on the same day into one event
contracts = pd.read_csv(contracts_file, keep_default_na=False, dtype={"NAICS": str, "PSC": str})

# Keep contracts matched to a listed company, and leave out funding-only actions (not new information)
has_ticker = contracts["Ticker"] != ""
not_funding_only = contracts["Award type"] != "Funding only"
contracts = contracts.loc[has_ticker & not_funding_only]

print("Matched contracts that are not funding-only:", len(contracts))

# Big companies often win several contracts on one day, and the share price can only show their combined effect
# Sort biggest first, so "first" picks the details of the biggest contract each day
contracts = contracts.sort_values("Amount ($)", ascending=False)
groups = contracts.groupby(["Ticker", "Action date"])

biggest_contract = groups.first()

events = pd.DataFrame({
    "Company": biggest_contract["Company"],
    "Total amount ($)": groups["Amount ($)"].sum(),
    "Number of contracts": groups.size(),
    "Award type": biggest_contract["Award type"],
    "Competition": biggest_contract["Competition"]
})
events = events.reset_index()

print("Company-day events:", len(events))







# STEP 2: load the prices, the market benchmark and the exchange rates
market = load_prices(market_ticker)

if market is None:
    raise ValueError("No prices for " + market_ticker + " - run prices.py first")

# Exchange rates, used to turn non-US market values into dollars
exchange_rates = []
for fx_ticker in ["GBPUSD=X", "EURUSD=X", "AUDUSD=X", "JPY=X"]:
    exchange_rates.append(load_prices(fx_ticker))

info = pd.read_csv(info_file, keep_default_na=False)
info = info.set_index("Ticker")

# Load each company's prices once, and line them up with the market
price_tables = {}
for ticker in events["Ticker"].unique():
    prices = load_prices(ticker)
    if prices is not None:
        line_up_market(prices, market)
        price_tables[ticker] = prices

print("Companies with prices:", len(price_tables))







# STEP 3: measure the abnormal returns around every event
# Creating an empty list to store the results for each event, and one for the reasons events were left out
all_results = []
left_out_reasons = []

for i in range(len(events)):
    ticker = events.loc[i, "Ticker"]
    contract_date = events.loc[i, "Action date"]
    amount = events.loc[i, "Total amount ($)"]

    if ticker not in price_tables:
        left_out_reasons.append("No prices for the company")

    else:
        prices = price_tables[ticker]
        outcome = analyse_event(prices, contract_date)

        if outcome[0] is None:
            left_out_reasons.append(outcome[1])

        else:
            day_zero = outcome[0][0]
            alpha = outcome[0][1]
            beta = outcome[0][2]
            estimation_days = outcome[0][3]
            abnormal_returns = outcome[0][4]
            gap_abnormal = outcome[0][5]
            trading_day_abnormal = outcome[0][6]

            # Market value the day before day 0 = shares x price, in dollars (H2)
            day_before = prices["dates"][day_zero - 1]
            shares = info.loc[ticker, "Shares outstanding"]
            currency = info.loc[ticker, "Currency"]

            rates = []
            for fx in exchange_rates:
                if fx is None:
                    rates.append(0)
                else:
                    rates.append(get_value_on(fx["dates"], fx["closes"], day_before))

            market_value = market_value_in_usd(shares, prices["closes"][day_zero - 1], currency, rates[0], rates[1], rates[2], rates[3])

            if is_number(market_value) and market_value > 0:
                percent_of_market_value = amount / market_value * 100
                size_group = get_size_group(percent_of_market_value)
            else:
                percent_of_market_value = ""
                size_group = "Unknown"

            # Turn the abnormal returns into percentages. Position 5 in the list is day 0
            percents = []
            for value in abnormal_returns:
                percents.append(value * 100)

            # Save the results as one row in our list
            all_results.append([
                ticker,
                events.loc[i, "Company"],
                contract_date,
                prices["dates"][day_zero],
                amount,
                events.loc[i, "Number of contracts"],
                events.loc[i, "Award type"],
                events.loc[i, "Competition"],
                market_value,
                percent_of_market_value,
                size_group,
                alpha,
                beta,
                estimation_days,
                sum(percents[0:5]),
                gap_abnormal * 100,
                trading_day_abnormal * 100,
                percents[5] + percents[6],
                sum(percents[6:11]),
                sum(percents)
            ] + percents)

print()
print("Events measured:", len(all_results))
print("Events left out:", len(left_out_reasons))

# Count the reasons events were left out
reasons = pd.Series(left_out_reasons, dtype=str)
if len(reasons) > 0:
    print(reasons.value_counts())







# STEP 4: save every event's results
# Column names follow the same order as each row in all_results
# The day columns at the end ("AR day -5 (%)" to "AR day 5 (%)") include day 0 (H1)
day_columns = []
for day in range(-window_before, window_after + 1):
    day_columns.append("AR day " + str(day) + " (%)")

column_names = [
    "Ticker",
    "Company",
    "Contract date",
    "Day 0",
    "Total amount ($)",
    "Number of contracts",
    "Award type",
    "Competition",
    "Market value ($)",
    "Contract as % of market value",
    "Size group",
    "Alpha",
    "Beta",
    "Estimation days",
    "CAR days -5 to -1 (%)",
    "Overnight gap AR (%)",
    "Trading day AR (%)",
    "CAR days 0 to +1 (%)",
    "CAR days +1 to +5 (%)",
    "CAR days -5 to +5 (%)"
] + day_columns

results = pd.DataFrame(all_results, columns=column_names)
results.to_csv(results_file, index=False)

print()
print("Saved", len(results), "events in", results_file)







# STEP 5: summary tables
# Each cell shows the average in percentage points with its t-statistic in brackets
# A t-statistic above 2 or below -2 means the average is unlikely to be zero

# Defining a function to format an average and its t-statistic, e.g. "+0.12 (2.3)"
def format_result(values):
    result = mean_and_t_stat(values)
    average = round(result[0], 2)
    t_stat = round(result[1], 1)

    text = str(average)
    if average > 0:
        text = "+" + text

    return (text + " (" + str(t_stat) + ")").rjust(14)


# Defining a function to print one line of the summary table for a group of events
def print_summary_line(label, group):
    print(
        label.ljust(28),
        str(len(group)).rjust(6),
        format_result(list(group["CAR days -5 to -1 (%)"])),
        format_result(list(group["AR day 0 (%)"])),
        format_result(list(group["Overnight gap AR (%)"])),
        format_result(list(group["Trading day AR (%)"])),
        format_result(list(group["CAR days +1 to +5 (%)"]))
    )


# Defining a function to print a whole table, with one line per group in a column
def print_summary_table(title, column, group_names):
    print()
    print(title)
    print("".ljust(28), "Events".rjust(6), "Days -5 to -1".rjust(14), "Day 0".rjust(14), "Overnight".rjust(14), "Trading day".rjust(14), "Days +1 to +5".rjust(14))
    print("".ljust(28), "".rjust(6), "(H6)".rjust(14), "(H1)".rjust(14), "(H4)".rjust(14), "(H4)".rjust(14), "(H5)".rjust(14))

    for name in group_names:
        group = results.loc[results[column] == name]
        if len(group) > 0:
            print_summary_line(name, group)


print()
print("ALL EVENTS")
print("".ljust(28), "Events".rjust(6), "Days -5 to -1".rjust(14), "Day 0".rjust(14), "Overnight".rjust(14), "Trading day".rjust(14), "Days +1 to +5".rjust(14))
print_summary_line("All events", results)

print_summary_table("BY CONTRACT SIZE COMPARED WITH THE COMPANY (H2)", "Size group", size_groups + ["Unknown"])
print_summary_table("BY AWARD TYPE (H3)", "Award type", ["New contract", "Order on existing contract", "Option", "Modification"])
print_summary_table("BY COMPETITION (H3)", "Competition", ["Competed", "Not competed", "Not stated"])







# STEP 6: charts

# Chart 1: average cumulative abnormal return from day -5 to day +5 for each size group
plt.figure(figsize=(9, 5))

days = list(range(-window_before, window_after + 1))

for name in size_groups:
    group = results.loc[results["Size group"] == name]

    if len(group) > 0:
        # Average abnormal return on each day, then add them up day by day
        cumulative = []
        running_total = 0
        for column in day_columns:
            running_total = running_total + group[column].mean()
            cumulative.append(running_total)

        plt.plot(days, cumulative, marker="o", label=name + " (" + str(len(group)) + " events)")

plt.axhline(0, color="black", linewidth=1)
plt.axvline(0, color="grey", linestyle="--", linewidth=1)
plt.title("Average cumulative abnormal return around US defence contract awards\nby contract size as a % of the company's market value, 2015-2026")
plt.xlabel("Trading days relative to day 0 (first trading day after the contract)")
plt.ylabel("Cumulative abnormal return (percentage points)")
plt.legend()
plt.tight_layout()
plt.savefig("car_by_size.png", dpi=150)
plt.close()


# Chart 2: day 0 split into the overnight gap and the trading day, for each size group (H4)
gap_averages = []
trading_day_averages = []
group_labels = []

for name in size_groups:
    group = results.loc[results["Size group"] == name]

    if len(group) > 0:
        group_labels.append(name)
        gap_averages.append(group["Overnight gap AR (%)"].mean())
        trading_day_averages.append(group["Trading day AR (%)"].mean())

split_table = pd.DataFrame({
    "Overnight gap (outside regular hours)": gap_averages,
    "Trading day (regular hours)": trading_day_averages
}, index=group_labels)

split_table.plot(kind="bar", figsize=(9, 5), color=["steelblue", "orange"], rot=0)

plt.axhline(0, color="black", linewidth=1)
plt.title("Day 0 abnormal return: overnight gap vs trading day\nby contract size as a % of the company's market value")
plt.xlabel("Contract size as a % of market value")
plt.ylabel("Average abnormal return (percentage points)")
plt.tight_layout()
plt.savefig("gap_vs_trading_day.png", dpi=150)
plt.close()

print()
print("Saved charts: car_by_size.png and gap_vs_trading_day.png")
