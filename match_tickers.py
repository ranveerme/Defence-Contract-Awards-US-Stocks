# Matches each company in the contracts file to its stock ticker using tickers.csv
# Saves the result as contracts_matched.csv and shows the biggest companies we have not matched yet

# Importing the necessary libraries
import pandas as pd

from contract_functions import find_ticker


# Settings
# The historic data comes from usaspending_download.py, which calls its date column "Action date"
# To match the war.gov file from scraper.py instead, use "contracts.csv" and "Announcement date"
input_file = "contracts_usaspending.csv"
date_column = "Action date"
output_file = "contracts_matched.csv"


# keep_default_na=False keeps blank cells as "" instead of NaN, which makes the checks below simpler
# The NAICS and PSC codes are read as text, because a few are blank and that mixes text and numbers
contracts = pd.read_csv(input_file, keep_default_na=False, dtype={"NAICS": str, "PSC": str})
ticker_table = pd.read_csv("tickers.csv", keep_default_na=False)

# Turn the ticker table into a list of rows: [keyword, ticker, parent company, start date, end date, notes]
ticker_rows = ticker_table.values.tolist()







# Creating empty lists to store the ticker and parent company for each contract
tickers_found = []
parents_found = []

# Repeat the search for each contract
for i in range(len(contracts)):
    company = contracts.loc[i, "Company"]
    contract_date = contracts.loc[i, date_column]

    match = find_ticker(company, contract_date, ticker_rows)

    tickers_found.append(match[0])
    parents_found.append(match[1])

# Add the results as two new columns
contracts["Ticker"] = tickers_found
contracts["Parent company"] = parents_found

contracts.to_csv(output_file, index=False)







# Select the rows we want to count
matched = contracts["Ticker"] != ""
not_matched = contracts["Ticker"] == ""
above_threshold = contracts["Amount ($)"] >= 7500000

# The war.gov file has a "Multiple awardees" column. Every USAspending row is for one company,
# so there we make a column of True values, one for each row
if "Multiple awardees" in contracts.columns:
    single_awardee = contracts["Multiple awardees"] == False
else:
    single_awardee = pd.Series(True, index=contracts.index)

print("All contracts:", len(contracts))
print("Single company contracts of $7.5 million or more:", len(contracts.loc[single_awardee & above_threshold]))
print("Matched to a listed company:", len(contracts.loc[matched]))
print("Matched, single company and $7.5 million or more:", len(contracts.loc[matched & single_awardee & above_threshold]))

# Count the matched contracts of each type (new contract, option, modification and so on)
print()
print("Matched contracts by award type:")
print(contracts.loc[matched].groupby("Award type").size())







# Show the biggest unmatched companies by total contract value, so we know which ones to add to tickers.csv next
# Many of these will be private companies (e.g. General Atomics, Anduril), which have no share price to study
unmatched_contracts = contracts.loc[not_matched & single_awardee]

biggest_unmatched = unmatched_contracts.groupby("Company")["Amount ($)"].sum()
biggest_unmatched = biggest_unmatched.sort_values(ascending=False)

print()
print("Biggest unmatched companies (total $):")
print(biggest_unmatched.head(30))

# Show how many contracts each listed company has won
print()
print("Contracts per ticker:")
print(contracts.loc[matched].groupby("Ticker").size().sort_values(ascending=False))
