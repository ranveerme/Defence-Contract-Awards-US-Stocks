# Records minute-by-minute prices, including after-hours and pre-market trading, for every US-listed
# company in tickers.csv plus SPY and ITA. This is the live phase (Phase 2)
# GitHub Actions runs it every weekday evening in my private data repo, which keeps the prices,
# because Yahoo's data is for personal use and should not go in this public repo

# Importing the necessary libraries
import yfinance as yf
import pandas as pd
import time
import os

from contract_functions import get_live_tickers, in_time_windows, day_is_complete


# Settings
# Yahoo only keeps minute-by-minute prices for about a week, so each run looks back 5 days
# and saves any complete day it does not have yet. A few missed runs do not lose anything
days_to_look_back = "5d"

# Where the prices are saved (one compressed file per day, e.g. live_data/2027-01-04.csv.gz)
output_folder = "live_data"

# Seconds to wait between downloads so we do not get blocked by Yahoo
wait_seconds = 1

# The market and defence-industry benchmarks, recorded alongside the companies
extra_tickers = ["SPY", "ITA"]

# The price columns we keep
price_columns = ["Open", "High", "Low", "Close", "Volume"]

# The folder this script is in, so tickers.csv is found wherever the script is run from
code_folder = os.path.dirname(os.path.abspath(__file__))







# Work out today's date and time in New York
now = pd.Timestamp.now(tz="America/New_York")
now_date = now.strftime("%Y-%m-%d")
now_time = now.strftime("%H:%M")
print("New York time now:", now_date, now_time)

# Choose the companies to record
ticker_table = pd.read_csv(os.path.join(code_folder, "tickers.csv"), keep_default_na=False)
tickers = get_live_tickers(ticker_table.values.tolist()) + extra_tickers
print("Tickers to record:", len(tickers))

if not os.path.exists(output_folder):
    os.mkdir(output_folder)







# STEP 1: download the last few days of minute-by-minute prices for each ticker
# Creating empty lists to store each ticker's table, the tickers with no prices, and any times
# outside 4am to 8pm (to check whether Yahoo includes the new 9pm to 4am overnight session)
tables = []
missing_tickers = []
overnight_bars = 0

for ticker in tickers:
    # prepost=True includes after-hours and pre-market trading
    data = yf.download(
        [ticker],
        period=days_to_look_back,
        interval="1m",
        prepost=True,
        auto_adjust=False,
        progress=False
    )

    if len(data) == 0:
        print(ticker, "- no prices")
        missing_tickers.append(ticker)

    else:
        table = pd.DataFrame(index=data.index)

        for column in price_columns:
            if column in data.columns.get_level_values(0):
                # Downloads usually have two levels of column names (price type, then ticker)
                if data.columns.nlevels == 2:
                    table[column] = data[column][ticker]
                else:
                    table[column] = data[column]

        # Put every time into New York time. Yahoo normally says which time zone it uses;
        # if it does not, the times are already New York time for US stocks
        if table.index.tz is None:
            table.index = table.index.tz_localize("America/New_York")
        table.index = table.index.tz_convert("America/New_York")

        table["Ticker"] = ticker
        table["Date"] = table.index.strftime("%Y-%m-%d")
        table["Time"] = table.index.strftime("%H:%M")

        # Count any prices between 8pm and 4am, then keep only the parts of the day we need
        keep = []
        for time_text in table["Time"]:
            if time_text >= "20:00" or time_text < "04:00":
                overnight_bars = overnight_bars + 1
            keep.append(in_time_windows(time_text))

        table = table.loc[keep]
        tables.append(table)

    time.sleep(wait_seconds)

print()
print("Tickers with no prices:", missing_tickers)
print("Prices found between 8pm and 4am (the overnight session):", overnight_bars)







# STEP 2: save each complete day that has not been saved yet
days_saved = 0

if len(tables) > 0:
    all_prices = pd.concat(tables)
    dates = sorted(all_prices["Date"].unique())

    for date in dates:
        file_path = os.path.join(output_folder, date + ".csv.gz")

        if os.path.exists(file_path):
            print(date, "- already saved")

        elif not day_is_complete(date, now_date, now_time):
            print(date, "- not complete yet, will be saved by a later run")

        else:
            day_prices = all_prices.loc[all_prices["Date"] == date]
            day_prices = day_prices[["Ticker", "Date", "Time"] + price_columns]

            # mtime 0 keeps the compressed file identical each time, which keeps the Git history tidy
            day_prices.to_csv(file_path, index=False, compression={"method": "gzip", "mtime": 0})

            days_saved = days_saved + 1
            print(date, "-", len(day_prices), "prices saved from", day_prices["Ticker"].nunique(), "tickers")

print()
print("Finished. New days saved:", days_saved)
