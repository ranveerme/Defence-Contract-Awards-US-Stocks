# Downloads daily share prices for every company in contracts_matched.csv, plus the S&P 500,
# a defence industry fund and exchange rates, and saves one CSV file per ticker in the prices folder
# This is step 2: the event study needs these prices to work out abnormal returns

# Importing the necessary libraries
import yfinance as yf
import pandas as pd
import datetime
import time
import os

from contract_functions import make_file_name, get_unique_tickers


# Settings
# The first contracts are from January 2015, and the event study needs about a year of prices before each one
start_date = "2014-01-01"

# yfinance does not include the end date, so using tomorrow's date makes sure today is included
end_date = str(datetime.date.today() + datetime.timedelta(days=1))

contracts_file = "contracts_matched.csv"
prices_folder = "prices"
info_file = "ticker_info.csv"

# Seconds to wait between downloads so we do not get blocked by Yahoo
wait_seconds = 1

# Extra tickers that are not contract winners
# ^GSPC is the S&P 500 index, and SPY is a fund that tracks it. SPY is the event study's benchmark (like the FTSE 100 in my BoE study)
# because its opening prices are real trades
# ITA is the iShares US Aerospace & Defense fund, a second benchmark just for defence companies
# The exchange rates turn non-US market values into dollars (JPY=X is yen per dollar)
extra_tickers = ["^GSPC", "SPY", "ITA", "GBPUSD=X", "EURUSD=X", "AUDUSD=X", "JPY=X"]

# The price columns we keep from each download
price_columns = ["Open", "High", "Low", "Close", "Adj Close", "Volume", "Dividends", "Stock Splits"]







# Find every ticker that won at least one contract
contracts = pd.read_csv(contracts_file, keep_default_na=False, dtype={"NAICS": str, "PSC": str})
contract_tickers = get_unique_tickers(contracts["Ticker"])
all_tickers = contract_tickers + extra_tickers

print("Tickers from the contracts:", len(contract_tickers))
print("Tickers to download in total:", len(all_tickers))
print()

# Create the prices folder if it does not exist yet
if not os.path.exists(prices_folder):
    os.mkdir(prices_folder)







# STEP 1: download the daily prices for each ticker and save them as prices/<ticker>.csv
# Tickers that already have a file are skipped, so the script can be stopped and started again
missing_tickers = []

for ticker in all_tickers:
    file_path = os.path.join(prices_folder, make_file_name(ticker))

    if os.path.exists(file_path):
        print(ticker, "- already downloaded")

    else:
        # The same download as my BoE study, but for one ticker at a time
        data = yf.download(
            [ticker],
            start=start_date,
            end=end_date,
            auto_adjust = False,
            actions = True,
            progress = False
        )

        # Build a table with one column per price type for this ticker
        table = pd.DataFrame(index=data.index)

        for column in price_columns:
            if column in data.columns.get_level_values(0):
                # Downloads usually have two levels of column names (price type, then ticker)
                if data.columns.nlevels == 2:
                    table[column] = data[column][ticker]
                else:
                    table[column] = data[column]

        # Remove any days with no closing price
        if "Close" in table.columns:
            table = table.dropna(subset=["Close"])

        # Delisted companies come back with no prices at all
        if len(table) == 0 or "Close" not in table.columns:
            print(ticker, "- no prices found (probably delisted)")
            missing_tickers.append(ticker)
        else:
            table.index.name = "Date"
            table.to_csv(file_path)
            print(ticker, "-", len(table), "trading days saved")

        time.sleep(wait_seconds)







# STEP 2: collect each ticker's name, currency, number of shares and current market value
# The event study uses these to work out how big each contract is compared with the company (H2)
print()
print("Collecting company details...")

info_rows = []

for ticker in all_tickers:
    file_path = os.path.join(prices_folder, make_file_name(ticker))

    if os.path.exists(file_path):
        prices = pd.read_csv(file_path)

        name = ""
        currency = ""
        shares = 0
        market_cap = 0

        # Asking Yahoo for company details sometimes fails, so try and except stops one
        # failure from stopping the whole script. The details are left blank if it fails
        try:
            info = yf.Ticker(ticker).info

            if info.get("longName") is not None:
                name = info.get("longName")
            if info.get("currency") is not None:
                currency = info.get("currency")
            if info.get("sharesOutstanding") is not None:
                shares = info.get("sharesOutstanding")
            if info.get("marketCap") is not None:
                market_cap = info.get("marketCap")

        except Exception as error:
            print("Could not get details for", ticker, "-", error)

        # Save the results as one row in our list
        info_rows.append([
            ticker,
            name,
            currency,
            shares,
            market_cap,
            prices["Date"].iloc[0],
            prices["Date"].iloc[-1],
            len(prices)
        ])

        time.sleep(wait_seconds)

info_column_names = ["Ticker", "Name", "Currency", "Shares outstanding", "Market cap now", "First date", "Last date", "Trading days"]
info_table = pd.DataFrame(info_rows, columns=info_column_names)
info_table.to_csv(info_file, index=False)

print("Saved details for", len(info_table), "tickers in", info_file)







# STEP 3: count how many contracts we lose because their company has no prices
# Leaving these out creates survivorship bias, so it goes in the README's limitations
print()
print("Tickers with no prices:", missing_tickers)

matched_contracts = contracts.loc[contracts["Ticker"] != ""]
lost_contracts = matched_contracts.loc[matched_contracts["Ticker"].isin(missing_tickers)]

print("Matched contracts:", len(matched_contracts))
print("Matched contracts with no prices:", len(lost_contracts))

if len(lost_contracts) > 0:
    print()
    print("Contracts with no prices, by ticker:")
    print(lost_contracts.groupby("Ticker").size().sort_values(ascending=False))
