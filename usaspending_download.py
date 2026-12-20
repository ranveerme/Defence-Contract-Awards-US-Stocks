# Downloads every US Department of Defense contract action of $7.5 million or more from USAspending.gov
# and saves each one as a row in contracts_usaspending.csv
# USAspending.gov is the US government's official database of federal spending, and its API is free and public
# This is the data for the historic phase (2015 onwards)

# Importing the necessary libraries
import requests
import pandas as pd
import time
import os

from contract_functions import usaspending_column_names, days_in_month, make_month_list
from contract_functions import make_key, get_competition_label, make_usaspending_row


# Settings - these are the only lines you should need to change
# Defence contracts appear on USAspending 90 days late, so the last few months before today are not complete yet
first_year = 2015
first_month = 1
last_year = 2026
last_month = 8

# The same size limit war.gov uses for its daily announcements
minimum_amount = 7500000

# Seconds to wait between requests so we do not put strain on the API
wait_seconds = 0.5

api_address = "https://api.usaspending.gov/api/v2/search/spending_by_transaction/"

# Where we save the contracts, and a list of the months we have already finished
output_file = "contracts_usaspending.csv"
done_file = "downloaded_months.txt"

# The columns we ask the API for
fields = [
    "Award ID",
    "Mod",
    "Recipient Name",
    "Recipient UEI",
    "Action Date",
    "Action Type",
    "Transaction Amount",
    "Awarding Sub Agency",
    "Award Type",
    "Transaction Description",
    "NAICS",
    "PSC",
    "generated_internal_id"
]

# USAspending's "extent competed" codes, split into competed and not competed
# Competed: A full and open, D full and open after excluding some sources, E follow on to a competed contract,
# F competed under simplified rules, CDO competitive delivery order
# Not competed: B not available for competition, C not competed, G not competed under simplified rules,
# NDO non-competitive delivery order
competed_codes = ["A", "D", "E", "F", "CDO"]
not_competed_codes = ["B", "C", "G", "NDO"]







# Defining a function to send one request to the API, trying up to 3 times if it fails
# It gives back the response, or None if all 3 attempts failed
def send_request(body):
    attempts = 0

    while attempts < 3:
        response = requests.post(api_address, json=body, timeout=60)

        # Status code 200 means the request worked
        if response.status_code == 200:
            return response

        attempts = attempts + 1
        print("  Request failed with status code", response.status_code, "- attempt", attempts, "of 3")
        print("  ", response.text[0:300])
        time.sleep(10)

    return None





# Defining a function to download every contract action of at least minimum_amount in one month
# competition_codes is a list of extent competed codes to filter by, or an empty list for all contracts
# It gives back a list of results, or None if the API stopped working
def download_month(start_date, end_date, competition_codes):
    results = []
    page = 1
    keep_going = True

    while keep_going:
        # Department of Defense contracts (award types A, B, C and D) in this month, biggest amount first
        body = {
            "filters": {
                "agencies": [{"type": "awarding", "tier": "toptier", "name": "Department of Defense"}],
                "award_type_codes": ["A", "B", "C", "D"],
                "time_period": [{"start_date": start_date, "end_date": end_date}]
            },
            "fields": fields,
            "page": page,
            "limit": 100,
            "sort": "Transaction Amount",
            "order": "desc"
        }

        if len(competition_codes) > 0:
            body["filters"]["extent_competed_type_codes"] = competition_codes

        response = send_request(body)

        if response is None:
            return None

        data = response.json()

        for result in data["results"]:
            amount = result["Transaction Amount"]

            if amount is not None and amount >= minimum_amount:
                results.append(result)
            else:
                # The results are sorted biggest first, so once one is too small, all the rest are too
                keep_going = False

        # Stop if there are no more pages
        if data["page_metadata"]["hasNext"] == False:
            keep_going = False

        page = page + 1
        time.sleep(wait_seconds)

    return results







# Read the list of months we have already finished (one per line, e.g. "2015-01")
# This means the script can be stopped and started again without downloading anything twice
done_months = []

if os.path.exists(done_file):
    file = open(done_file, "r")
    for line in file:
        done_months.append(line.strip())
    file.close()

print("Months already downloaded:", len(done_months))

month_list = make_month_list(first_year, first_month, last_year, last_month)
print("Months in total:", len(month_list))







# Download each month that is not done yet
contracts_saved = 0
stopped_early = False

for month_row in month_list:
    year = month_row[0]
    month = month_row[1]

    # Add a zero in front of single digit months, e.g. "2015-01"
    month_text = str(year) + "-"
    if month < 10:
        month_text = month_text + "0"
    month_text = month_text + str(month)

    if month_text not in done_months:
        start_date = month_text + "-01"
        end_date = month_text + "-" + str(days_in_month(year, month))

        # First download everything, then the same month twice more to find out which contracts were competed
        all_results = download_month(start_date, end_date, [])
        competed_results = download_month(start_date, end_date, competed_codes)
        not_competed_results = download_month(start_date, end_date, not_competed_codes)

        if all_results is None or competed_results is None or not_competed_results is None:
            print("The API stopped working during", month_text, "- run the script again later to carry on")
            stopped_early = True
            break

        # Make lists of keys for the competed and not competed contract actions
        competed_keys = []
        for result in competed_results:
            competed_keys.append(make_key(result))

        not_competed_keys = []
        for result in not_competed_results:
            not_competed_keys.append(make_key(result))

        # Turn each result into a row with its competition label
        rows = []
        for result in all_results:
            competition = get_competition_label(make_key(result), competed_keys, not_competed_keys)
            rows.append(make_usaspending_row(result, competition))

        if len(rows) > 0:
            new_contracts = pd.DataFrame(rows, columns=usaspending_column_names)

            # Only write the column names at the top if the file does not exist yet
            write_column_names = not os.path.exists(output_file)

            # mode="a" means append, so we add to the end of the file instead of replacing it
            new_contracts.to_csv(output_file, mode="a", header=write_column_names, index=False)

        # Record that this month is done
        file = open(done_file, "a")
        file.write(month_text + "\n")
        file.close()

        contracts_saved = contracts_saved + len(rows)
        print(month_text, "-", len(rows), "contract actions saved")







print()
if stopped_early:
    print("Stopped early.")
else:
    print("Finished.")
print("New contract actions saved:", contracts_saved)
