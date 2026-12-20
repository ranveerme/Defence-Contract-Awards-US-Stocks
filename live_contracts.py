# Reads the war.gov contract pages I save by hand and lists every contract in them
# This is for the live phase (Phase 2). war.gov blocks scripts, so once a month I open each day's
# "Contracts for ..." page in my browser and save it into the announcements folder:
#   Chrome: File > Save Page As > "Webpage, HTML Only"
#   Safari: File > Save As > Format: "Page Source"

# Importing the necessary libraries
import pandas as pd
from bs4 import BeautifulSoup
import os

from contract_functions import column_names, get_announcement_date, read_announcement_page, find_ticker


# Settings
announcements_folder = "announcements"
output_file = "live_contracts.csv"







# Load the ticker list so each company can be matched to its share price
ticker_table = pd.read_csv("tickers.csv", keep_default_na=False)
ticker_rows = ticker_table.values.tolist()

# Creating empty lists to store every contract, and any pages we could not read
all_rows = []
problem_files = []

for file_name in sorted(os.listdir(announcements_folder)):
    if file_name.endswith(".html") or file_name.endswith(".htm"):
        file = open(os.path.join(announcements_folder, file_name), "r", encoding="utf-8", errors="replace")
        html_text = file.read()
        file.close()

        # The date is in the page's heading ("Contracts for Dec. 18, 2026"), or failing that its title
        soup = BeautifulSoup(html_text, "html.parser")
        announcement_date = ""

        if soup.find("h1") is not None:
            announcement_date = get_announcement_date(soup.find("h1").get_text())
        if announcement_date == "" and soup.find("title") is not None:
            announcement_date = get_announcement_date(soup.find("title").get_text())

        if announcement_date == "":
            print("Could not find a date in", file_name)
            problem_files.append(file_name)

        else:
            rows = read_announcement_page(html_text, announcement_date, file_name)

            # Add the ticker and parent company to the end of each row
            for row in rows:
                match = find_ticker(row[2], announcement_date, ticker_rows)
                all_rows.append(row + match)

            print(announcement_date, "-", len(rows), "contracts")







# Save every contract, then count the ones the live test is interested in
contracts = pd.DataFrame(all_rows, columns=column_names + ["Ticker", "Parent company"])
contracts = contracts.sort_values(["Announcement date", "Amount ($)"], ascending=[True, False])
contracts.to_csv(output_file, index=False)

matched = contracts["Ticker"] != ""
single_awardee = contracts["Multiple awardees"] == False
new_contract = contracts["Award type"] == "New contract"
candidates = contracts.loc[matched & single_awardee & new_contract]

print()
print("Pages read:", contracts["Announcement date"].nunique())
print("Contracts:", len(contracts))
print("Matched to a listed company:", len(contracts.loc[matched]))
print("New single-company contracts for listed companies:", len(candidates))
print("Pages with problems:", problem_files)
print("Saved in", output_file)

if len(candidates) > 0:
    print()
    print(candidates[["Announcement date", "Ticker", "Company", "Amount ($)", "Competition"]].to_string(index=False))
