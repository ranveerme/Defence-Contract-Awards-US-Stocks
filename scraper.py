# Downloads the US Department of War (formerly Department of Defense) daily contract announcements
# and saves every contract as one row in contracts.csv
# Run it once with lots of pages for the historic study, then every evening with 1 page for the live test

# Importing the necessary libraries
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import os

from contract_functions import column_names, get_announcement_date, read_announcement_page


# Settings - these are the only lines you should need to change
# Each list page shows 10 days, so 1 page is plenty for the daily run
# Page 281 reaches back to July 2015, so use 281 for the full historic download
pages_to_check = 1

# Seconds to wait between downloads so we do not overload the website
wait_seconds = 2

list_page_address = "https://www.war.gov/News/Contracts/"
website_start = "https://www.war.gov"

# Where we save the contracts, and a list of the announcement pages we have already done
output_file = "contracts.csv"
done_file = "downloaded_pages.txt"

# Tell the website who is downloading. Some sites block scripts that send nothing
headers = {"User-Agent": "Mozilla/5.0 (compatible; student research project; https://ranveer.me)"}







# Read the list of announcement pages we have already done (one link per line)
# This means the script can be stopped and started again without downloading anything twice
done_links = []

if os.path.exists(done_file):
    file = open(done_file, "r")
    for line in file:
        done_links.append(line.strip())
    file.close()

print("Announcement pages already downloaded:", len(done_links))







# STEP 1: go through the list pages and collect the link and title for each day's announcement
# Each element in the list contains a link and a title, e.g. [link, "Contracts for Dec. 4, 2026"]
announcement_links = []
links_seen = []

for page_number in range(1, pages_to_check + 1):
    page_address = list_page_address + "?Page=" + str(page_number)
    print("Checking list page", page_number, "of", pages_to_check)

    response = requests.get(page_address, headers=headers, timeout=30)

    # Status code 200 means the page loaded properly
    if response.status_code != 200:
        print("Could not open", page_address, "- status code", response.status_code)
        break

    soup = BeautifulSoup(response.text, "html.parser")

    for link in soup.find_all("a"):
        address = link.get("href")
        title = link.get_text().strip()

        # Only keep links to daily contract announcements that have a title
        if address is not None and "/News/Contracts/Contract/Article/" in address and title != "":

            # Some links leave out the start of the website address, so we add it back on
            if address.startswith("/"):
                address = website_start + address

            if address not in done_links and address not in links_seen:
                announcement_links.append([address, title])
                links_seen.append(address)

    time.sleep(wait_seconds)

print("New announcement pages to download:", len(announcement_links))







# STEP 2: download each new announcement page, read the contracts and add them to the CSV file
contracts_saved = 0
pages_with_problems = []

for announcement in announcement_links:
    address = announcement[0]
    title = announcement[1]

    announcement_date = get_announcement_date(title)

    if announcement_date == "":
        print("Could not read a date from the title:", title)
        pages_with_problems.append(address)

    else:
        response = requests.get(address, headers=headers, timeout=30)

        if response.status_code != 200:
            print("Skipping", title, "- status code", response.status_code)
            pages_with_problems.append(address)

        else:
            rows = read_announcement_page(response.text, announcement_date, address)

            if len(rows) > 0:
                new_contracts = pd.DataFrame(rows, columns=column_names)

                # Only write the column names at the top if the file does not exist yet
                write_column_names = not os.path.exists(output_file)

                # mode="a" means append, so we add to the end of the file instead of replacing it
                new_contracts.to_csv(output_file, mode="a", header=write_column_names, index=False)

            # Record that this page is done
            file = open(done_file, "a")
            file.write(address + "\n")
            file.close()

            contracts_saved = contracts_saved + len(rows)
            print(announcement_date, "-", len(rows), "contracts saved")

        time.sleep(wait_seconds)







print()
print("Finished.")
print("New contracts saved:", contracts_saved)
print("Pages with problems:", len(pages_with_problems))

for address in pages_with_problems:
    print(address)
