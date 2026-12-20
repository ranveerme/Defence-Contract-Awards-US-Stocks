# Robustness checks for the main result: contracts worth 1% or more of the company's market value
# Checks whether the day 0 reaction and the drift afterwards (H5) still hold when we:
# 1. look at which companies the events come from, and leave out the three with the most events
# 2. split the years into 2015-2022 and 2023-2026
# 3. only use "clean" events, with no other contract for the same company within 10 days
# 4. compare award types and competition within the big contracts (H3)
# Run event_study.py first, because this reads its results

# Importing the necessary libraries
import pandas as pd

from contract_functions import mean_and_t_stat


# Settings
results_file = "event_results.csv"
big_group = "1% or more"

# Each element in the list contains a heading and the column it comes from in event_results.csv
columns_to_check = [
    ["Day 0", "AR day 0 (%)"],
    ["Overnight", "Overnight gap AR (%)"],
    ["Trading day", "Trading day AR (%)"],
    ["Days +1 to +5", "CAR days +1 to +5 (%)"]
]

# Events count as "clean" if the same company has no other event within this many calendar days
clean_days = 10







# Defining a function to format an average and its t-statistic, e.g. "+0.12 (2.3)"
def format_result(values):
    result = mean_and_t_stat(values)
    average = round(result[0], 2)
    t_stat = round(result[1], 1)

    text = str(average)
    if average > 0:
        text = "+" + text

    return (text + " (" + str(t_stat) + ")").rjust(14)


# Defining a function to print the table heading
def print_heading(title):
    print()
    print(title)
    line = "".ljust(34) + " " + "Events".rjust(6)
    for column in columns_to_check:
        line = line + " " + column[0].rjust(14)
    print(line)


# Defining a function to print one line of results for a group of events
def print_line(label, group):
    if len(group) == 0:
        print(label.ljust(34) + " " + "0".rjust(6) + "  (no events)")
        return

    line = label.ljust(34) + " " + str(len(group)).rjust(6)
    for column in columns_to_check:
        line = line + " " + format_result(list(group[column[1]]))
    print(line)







# Load the results and pick out the big contracts
results = pd.read_csv(results_file, keep_default_na=False)
big = results.loc[results["Size group"] == big_group]

print_heading("CONTRACTS WORTH " + big_group.upper() + " OF THE COMPANY'S MARKET VALUE")
print_line("All big contracts", big)







# CHECK 1: which companies are the big contracts from?
# If a few companies make up most of the events, the result might just be about them
counts = big.groupby("Ticker").size().sort_values(ascending=False)
top_tickers = list(counts.index[0:3])

print_heading("CHECK 1: COMPANIES WITH THE MOST BIG-CONTRACT EVENTS")
for ticker in list(counts.index[0:12]):
    company_events = big.loc[big["Ticker"] == ticker]
    print_line(ticker, company_events)

without_top = big.loc[big["Ticker"].isin(top_tickers) == False]
print()
print_line("Without " + ", ".join(top_tickers), without_top)







# CHECK 2: does it hold in both halves of the sample?
# This is also the split the backtest will use: choose a rule on 2015-2022 and check it on 2023-2026
year = big["Day 0"].str[0:4].astype(int)

print_heading("CHECK 2: EARLIER AND LATER YEARS")
print_line("2015 to 2022", big.loc[year <= 2022])
print_line("2023 to 2026", big.loc[year >= 2023])







# CHECK 3: clean events only
# Companies with lots of contracts have overlapping event windows, which blurs the result and
# makes t-statistics look stronger than they are. Clean events have no other event for the same
# company within clean_days calendar days either side
results = results.sort_values(["Ticker", "Day 0"])
dates = pd.to_datetime(results["Day 0"])

# Days since the company's previous event and until its next one (blank for its first and last events)
days_since_previous = dates.groupby(results["Ticker"]).diff().dt.days
days_until_next = -dates.groupby(results["Ticker"]).diff(-1).dt.days

far_from_previous = (days_since_previous > clean_days) | days_since_previous.isna()
far_from_next = (days_until_next > clean_days) | days_until_next.isna()
clean = results.loc[far_from_previous & far_from_next]

print_heading("CHECK 3: CLEAN EVENTS (NO OTHER EVENT FOR THE SAME COMPANY WITHIN " + str(clean_days) + " DAYS)")
print_line("All clean events", clean)
for name in ["Under 0.01%", "0.01% to 0.1%", "0.1% to 1%", "1% or more"]:
    print_line("Clean: " + name, clean.loc[clean["Size group"] == name])







# CHECK 4: within the big contracts, do new and competed contracts matter more? (H3)
print_heading("CHECK 4: BIG CONTRACTS BY AWARD TYPE AND COMPETITION (H3)")
for name in ["New contract", "Order on existing contract", "Option", "Modification"]:
    print_line(name, big.loc[big["Award type"] == name])
print()
for name in ["Competed", "Not competed", "Not stated"]:
    print_line(name, big.loc[big["Competition"] == name])
