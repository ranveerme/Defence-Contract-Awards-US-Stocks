# Testing the functions in contract_functions.py before trusting them on thousands of pages
# Each test uses normal, boundary or erroneous test data, like a test plan
# Run it with: python test_contract_functions.py

# Importing the necessary libraries
import pandas as pd
import json

from contract_functions import get_announcement_date, get_amount, get_company, is_small_business
from contract_functions import get_award_type, get_competition, is_multi_award, is_agency_heading
from contract_functions import read_announcement_page, find_ticker
from contract_functions import days_in_month, make_month_list, get_award_type_usaspending
from contract_functions import make_key, get_competition_label, make_usaspending_row
from contract_functions import make_file_name, get_unique_tickers
from contract_functions import find_day_zero, estimate_alpha_beta, mean_and_t_stat, get_size_group, market_value_in_usd
from contract_functions import get_value_on
from contract_functions import get_live_tickers, in_time_windows, day_is_complete
from contract_functions import add_minutes, last_price_at_or_before, first_trade_at_or_after
from contract_functions import percent_change, next_trading_day, get_test_group


# Creating an empty list to store whether each test passed (True) or failed (False)
test_results = []

# Defining a function to compare what we expected with what we actually got
def check(test_type, description, expected, actual):
    if expected == actual:
        print("PASS", test_type, "-", description)
        return True
    else:
        print("FAIL", test_type, "-", description, "| expected:", expected, "| got:", actual)
        return False







# Example paragraphs copied from real announcements (shortened)
bae_text = "BAE Systems Maritime Solutions, San Diego, California, is awarded a $1,685,748 firm-fixed-price contract action (N0002427C4412) for maintenance, modernization, and repair of the USS John P Murtha (LPD 26). This contract includes options which, if exercised, would bring the cumulative value of this contract to $132,646,902. This contract was competitively procured using full and open competition via the System for Award website, with two offers received."
cloud_text = "CloudJuncxion Inc.,* Raleigh, North Carolina, was awarded a $256,025,143 firm-fixed-price, indefinite-delivery/indefinite-quantity contract for Seeker Bandwidth Virtualization software license subscription. One bid was solicited with one received."
l3_text = "L3 Harris, Aerojet Rocketdyne, Coleman Aerospace Inc., a wholly owned subsidiary of Aerojet Rocketdyne Inc., Orlando, Florida, is being awarded an $11,387,198 modification (P00273) to exercise an option to a previously awarded contract (HQ1047-14-C-0001)."
weldin_text = "Weldin Construction LLC,* Palmer, Alaska, was awarded a $ 20,000,000 modification (P00004) to contract W912D0-12-D-0007 for sustainment, restoration, and modernization to real property."
sopakco_text = "SOPAKCO Inc., Mullins, South Carolina, has been awarded a maximum $65,541,000 firm-fixed-price, indefinite-delivery/indefinite-quantity contract for the cold weather ration meal. This was a competitive acquisition with three offers received."
energy_text = "MP2 Energy NE LLC, Houston, Texas (SPE604-27-D-8006, $17,327,655); and Gexa Energy LP, Houston, Texas (SPE604-27-D-8005, $12,216,190), have each been awarded a firm-fixed-price requirements contract. This was a competitive acquisition with six responses received."
pretalen_text = "PreTalen Ltd., Columbus Grove, Ohio, has been awarded a $15,000,000 indefinite-delivery/ indefinite-quantity contract. This award is the result of a sole-source acquisition."
order_text = "Leidos Inc., Reston, Virginia, was awarded a $42,000,000 task order (N0001926F0001) under a previously awarded contract for engineering support."
no_amount_text = "Funding will be determined with each order."
sole_source_text = "Example Corp., Austin, Texas, was awarded a $9,000,000 contract. This contract was not competitively procured pursuant to Federal Acquisition Regulation 6.302-1."







print("DATES")
test_results.append(check("Normal", "new style title", "2026-12-04", get_announcement_date("Contracts for Dec. 4, 2026")))
test_results.append(check("Normal", "old style title with capital F", "2015-07-31", get_announcement_date("Contracts For Jul. 31, 2015")))
test_results.append(check("Boundary", "four letter month (Sept.)", "2019-09-30", get_announcement_date("Contracts for Sept. 30, 2019")))
test_results.append(check("Boundary", "month written in full (June)", "2020-06-01", get_announcement_date("Contracts for June 1, 2020")))
test_results.append(check("Boundary", "full stop after the year", "2021-01-29", get_announcement_date("Contracts for Jan. 29, 2021.")))
test_results.append(check("Erroneous", "title without a date", "", get_announcement_date("Secretary of War Holds Press Briefing")))
test_results.append(check("Erroneous", "made up month", "", get_announcement_date("Contracts for Smarch 4, 2026")))
test_results.append(check("Erroneous", "day too big", "", get_announcement_date("Contracts for Dec. 40, 2026")))

print()
print("AMOUNTS")
test_results.append(check("Normal", "first amount is the contract value", 1685748, get_amount(bae_text)))
test_results.append(check("Normal", "large amount", 256025143, get_amount(cloud_text)))
test_results.append(check("Boundary", "space after the $ sign", 20000000, get_amount(weldin_text)))
test_results.append(check("Boundary", "word before the amount (maximum)", 65541000, get_amount(sopakco_text)))
test_results.append(check("Erroneous", "no amount at all", 0, get_amount(no_amount_text)))
test_results.append(check("Erroneous", "$ sign with no number", 0, get_amount("costs $ unknown")))

print()
print("COMPANIES AND SMALL BUSINESSES")
test_results.append(check("Normal", "company name", "BAE Systems Maritime Solutions", get_company(bae_text)))
test_results.append(check("Boundary", "small business * removed from name", "CloudJuncxion Inc.", get_company(cloud_text)))
test_results.append(check("Boundary", "name written with a space (L3 Harris)", "L3 Harris", get_company(l3_text)))
test_results.append(check("Erroneous", "no comma", "", get_company("No comma here")))
test_results.append(check("Normal", "small business", True, is_small_business(cloud_text)))
test_results.append(check("Normal", "not a small business", False, is_small_business(bae_text)))

print()
print("AWARD TYPES")
test_results.append(check("Normal", "modification", "Modification", get_award_type(l3_text)))
test_results.append(check("Boundary", "mentions options 'if exercised' but is new", "New contract", get_award_type(bae_text)))
test_results.append(check("Normal", "task order on an existing contract", "Order on existing contract", get_award_type(order_text)))
test_results.append(check("Normal", "new contract", "New contract", get_award_type(cloud_text)))

print()
print("COMPETITION")
test_results.append(check("Normal", "competitive", "Competitive", get_competition(bae_text)))
test_results.append(check("Normal", "one bid", "One bid", get_competition(cloud_text)))
test_results.append(check("Normal", "sole source", "Sole source", get_competition(pretalen_text)))
test_results.append(check("Boundary", "'not competitively procured' is sole source", "Sole source", get_competition(sole_source_text)))
test_results.append(check("Erroneous", "nothing said", "Not stated", get_competition(weldin_text)))

print()
print("MULTIPLE AWARDEES AND HEADINGS")
test_results.append(check("Normal", "two companies share the award", True, is_multi_award(energy_text)))
test_results.append(check("Normal", "one company", False, is_multi_award(cloud_text)))
test_results.append(check("Normal", "agency heading", True, is_agency_heading("DEFENSE LOGISTICS AGENCY")))
test_results.append(check("Erroneous", "small business footnote is not a heading", False, is_agency_heading("*Small business")))







# Whole pages saved from war.gov, one new style (2026) and one old style (2015)
print()
print("WHOLE PAGE: Dec. 4, 2026")

file = open("sample_data/contracts-for-dec-4-2026.html", "r", encoding="utf-8")
page_2026 = file.read()
file.close()

rows = read_announcement_page(page_2026, "2026-12-04", "sample")

# Each row: [date, agency, company, amount, award type, competition, multiple awardees, small business, link, text]
test_results.append(check("Normal", "number of contracts", 5, len(rows)))
test_results.append(check("Normal", "first agency", "NAVY", rows[0][1]))
test_results.append(check("Normal", "second company", "CloudJuncxion Inc.", rows[1][2]))
test_results.append(check("Normal", "second amount", 256025143, rows[1][3]))
test_results.append(check("Normal", "energy contract has two companies", True, rows[3][6]))
test_results.append(check("Normal", "last agency", "MISSILE DEFENSE AGENCY", rows[4][1]))
test_results.append(check("Normal", "last award type", "Modification", rows[4][4]))

print()
print("WHOLE PAGE: Aug. 6, 2015")

file = open("sample_data/contracts-for-aug-6-2015.html", "r", encoding="utf-8")
page_2015 = file.read()
file.close()

rows = read_announcement_page(page_2015, "2015-08-06", "sample")

test_results.append(check("Normal", "number of contracts", 9, len(rows)))
test_results.append(check("Boundary", "'CONTRACTS' title is not used as the agency", "DEFENSE LOGISTICS AGENCY", rows[0][1]))
test_results.append(check("Normal", "tabs and new lines removed from company", "Cardinal Health 200 Inc.", rows[0][2]))
test_results.append(check("Normal", "Walsh Gilbane is competitive", "Competitive", rows[2][5]))
test_results.append(check("Boundary", "Weldin amount with a space after $", 20000000, rows[4][3]))
test_results.append(check("Normal", "five companies share the Pro-Mark contract", True, rows[5][6]))
test_results.append(check("Normal", "Navy contract shared by two companies", True, rows[7][6]))
test_results.append(check("Normal", "Air Force contract is sole source", "Sole source", rows[8][5]))







# Ticker matching, including dates either side of mergers
print()
print("TICKERS")

ticker_table = pd.read_csv("tickers.csv", keep_default_na=False)
ticker_rows = ticker_table.values.tolist()

test_results.append(check("Normal", "L3 Harris written with a space", "LHX", find_ticker("L3 Harris", "2026-12-04", ticker_rows)[0]))
test_results.append(check("Normal", "BAE subsidiary", "BA.L", find_ticker("BAE Systems Land & Armaments L.P.", "2025-06-30", ticker_rows)[0]))
test_results.append(check("Normal", "Owens and Minor written with 'and'", "OMI", find_ticker("Owens and Minor Distribution Inc.", "2015-08-06", ticker_rows)[0]))
test_results.append(check("Boundary", "Raytheon the day before the merger", "RTN", find_ticker("Raytheon Co.", "2020-04-02", ticker_rows)[0]))
test_results.append(check("Boundary", "Raytheon on the day of the merger", "RTX", find_ticker("Raytheon Co.", "2020-04-03", ticker_rows)[0]))
test_results.append(check("Boundary", "Sikorsky before Lockheed bought it", "RTX", find_ticker("Sikorsky Aircraft Corp.", "2015-08-06", ticker_rows)[0]))
test_results.append(check("Boundary", "Sikorsky after Lockheed bought it", "LMT", find_ticker("Sikorsky Aircraft Corp.", "2016-01-04", ticker_rows)[0]))
test_results.append(check("Erroneous", "company not in the list", "", find_ticker("CloudJuncxion Inc.", "2026-12-04", ticker_rows)[0]))
test_results.append(check("Erroneous", "blank company", "", find_ticker("", "2026-12-04", ticker_rows)[0]))

# USAspending writes company names in capitals
test_results.append(check("Normal", "RTX after its 2023 rename", "RTX", find_ticker("RTX CORPORATION", "2024-03-01", ticker_rows)[0]))
test_results.append(check("Normal", "General Dynamics shipyard", "GD", find_ticker("ELECTRIC BOAT CORPORATION", "2024-03-07", ticker_rows)[0]))
test_results.append(check("Normal", "General Dynamics ship repair yard", "GD", find_ticker("METRO MACHINE CORP.", "2024-03-21", ticker_rows)[0]))
test_results.append(check("Normal", "Bell is part of Textron", "TXT", find_ticker("BELL TEXTRON INC", "2024-03-12", ticker_rows)[0]))
test_results.append(check("Boundary", "L3 Technologies name used after the merger", "LHX", find_ticker("L3 TECHNOLOGIES, INC.", "2022-05-10", ticker_rows)[0]))
test_results.append(check("Boundary", "L3 Technologies before the merger", "LLL", find_ticker("L3 TECHNOLOGIES, INC.", "2018-05-10", ticker_rows)[0]))
test_results.append(check("Boundary", "Alliant Techsystems while it was Orbital ATK", "OA", find_ticker("ALLIANT TECHSYSTEMS OPERATIONS LLC", "2016-01-15", ticker_rows)[0]))
test_results.append(check("Normal", "Centene owns Health Net after 2016", "CNC", find_ticker("HEALTH NET FEDERAL SERVICES, LLC", "2020-01-15", ticker_rows)[0]))







# USAspending.gov functions
print()
print("USASPENDING: DAYS IN A MONTH")
test_results.append(check("Normal", "March", 31, days_in_month(2024, 3)))
test_results.append(check("Normal", "April", 30, days_in_month(2024, 4)))
test_results.append(check("Boundary", "February in a leap year", 29, days_in_month(2024, 2)))
test_results.append(check("Boundary", "February in a normal year", 28, days_in_month(2023, 2)))
test_results.append(check("Boundary", "century year that is not a leap year (2100)", 28, days_in_month(2100, 2)))
test_results.append(check("Boundary", "century year that is a leap year (2000)", 29, days_in_month(2000, 2)))
test_results.append(check("Erroneous", "month 13", 0, days_in_month(2024, 13)))

print()
print("USASPENDING: MONTH LIST")
test_results.append(check("Normal", "across the end of a year", [[2015, 11], [2015, 12], [2016, 1], [2016, 2]], make_month_list(2015, 11, 2016, 2)))
test_results.append(check("Boundary", "just one month", [[2026, 8]], make_month_list(2026, 8, 2026, 8)))
test_results.append(check("Normal", "full historic range has 140 months", 140, len(make_month_list(2015, 1, 2026, 8))))
test_results.append(check("Erroneous", "end before start", [], make_month_list(2026, 8, 2015, 1)))

# Real results from the API for March 2024, saved in sample_data
file = open("sample_data/usaspending_all_sample.json", "r", encoding="utf-8")
all_sample = json.load(file)["results"]
file.close()

file = open("sample_data/usaspending_competed_sample.json", "r", encoding="utf-8")
competed_sample = json.load(file)["results"]
file.close()

file = open("sample_data/usaspending_not_competed_sample.json", "r", encoding="utf-8")
not_competed_sample = json.load(file)["results"]
file.close()

# Names for the examples, in the order they appear in usaspending_all_sample.json
electric_boat = all_sample[0]
bae_option = all_sample[1]
lockheed_modification = all_sample[2]
lockheed_order = all_sample[4]
metro_machine = all_sample[5]
general_dynamics_order = all_sample[6]
bell_textron = all_sample[8]
caci_small = all_sample[9]

print()
print("USASPENDING: AWARD TYPES")
test_results.append(check("Normal", "new contract (Mod 0, stands on its own)", "New contract", get_award_type_usaspending(metro_machine["Mod"], metro_machine["Action Type"], metro_machine["generated_internal_id"])))
test_results.append(check("Normal", "order under a bigger contract (Mod 0)", "Order on existing contract", get_award_type_usaspending(lockheed_order["Mod"], lockheed_order["Action Type"], lockheed_order["generated_internal_id"])))
test_results.append(check("Normal", "option exercised (action type G)", "Option", get_award_type_usaspending(bae_option["Mod"], bae_option["Action Type"], bae_option["generated_internal_id"])))
test_results.append(check("Normal", "funding only (action type C)", "Funding only", get_award_type_usaspending(electric_boat["Mod"], electric_boat["Action Type"], electric_boat["generated_internal_id"])))
test_results.append(check("Normal", "other modification (action type A)", "Modification", get_award_type_usaspending(lockheed_modification["Mod"], lockheed_modification["Action Type"], lockheed_modification["generated_internal_id"])))

print()
print("USASPENDING: COMPETITION LABELS")
competed_keys = []
for result in competed_sample:
    competed_keys.append(make_key(result))

not_competed_keys = []
for result in not_competed_sample:
    not_competed_keys.append(make_key(result))

test_results.append(check("Normal", "key is the award key and Mod number", "CONT_AWD_N0002424C4418_9700_-NONE-_-NONE-|0", make_key(metro_machine)))
test_results.append(check("Normal", "Metro Machine was competed", "Competed", get_competition_label(make_key(metro_machine), competed_keys, not_competed_keys)))
test_results.append(check("Normal", "General Dynamics order was not competed", "Not competed", get_competition_label(make_key(general_dynamics_order), competed_keys, not_competed_keys)))
test_results.append(check("Boundary", "in neither list", "Not stated", get_competition_label(make_key(bell_textron), competed_keys, not_competed_keys)))

print()
print("USASPENDING: ROWS")
row = make_usaspending_row(metro_machine, "Competed")
test_results.append(check("Normal", "row has one value per column", 15, len(row)))
test_results.append(check("Normal", "date", "2024-03-21", row[0]))
test_results.append(check("Normal", "agency", "Department of the Navy", row[1]))
test_results.append(check("Normal", "company", "METRO MACHINE CORP.", row[2]))
test_results.append(check("Normal", "amount", 311193234, row[4]))
test_results.append(check("Normal", "award type", "New contract", row[5]))
test_results.append(check("Boundary", "missing action type becomes blank", "", row[6]))
test_results.append(check("Normal", "competition label", "Competed", row[7]))
test_results.append(check("Normal", "only the NAICS code is kept", "336611", row[12]))
row = make_usaspending_row(caci_small, "Not stated")
test_results.append(check("Boundary", "amount keeps the cents", 6005464.95, row[4]))







# Price functions
print()
print("PRICES: FILE NAMES AND TICKER LISTS")
test_results.append(check("Normal", "normal ticker", "LMT.csv", make_file_name("LMT")))
test_results.append(check("Normal", "London ticker keeps its dot", "BA.L.csv", make_file_name("BA.L")))
test_results.append(check("Boundary", "index symbol ^ replaced", "INDEX_GSPC.csv", make_file_name("^GSPC")))
test_results.append(check("Boundary", "exchange rate = replaced", "GBPUSD_X.csv", make_file_name("GBPUSD=X")))
test_results.append(check("Normal", "duplicates and blanks removed, then sorted", ["BA", "GD", "LMT"], get_unique_tickers(["LMT", "", "BA", "LMT", "GD", ""])))
test_results.append(check("Erroneous", "only blanks", [], get_unique_tickers(["", ""])))







# Event study functions
print()
print("EVENT STUDY: FINDING DAY 0")
# A week of trading days with a weekend gap (no 6th or 7th) and a holiday (no 9th)
trading_days = ["2024-03-04", "2024-03-05", "2024-03-08", "2024-03-11", "2024-03-12"]
test_results.append(check("Normal", "contract on a trading day: day 0 is the next one", 1, find_day_zero(trading_days, "2024-03-04")))
test_results.append(check("Boundary", "contract on a weekend: day 0 is Monday", 3, find_day_zero(trading_days, "2024-03-09")))
test_results.append(check("Boundary", "contract before the first date", 0, find_day_zero(trading_days, "2024-01-01")))
test_results.append(check("Erroneous", "contract after the last date", -1, find_day_zero(trading_days, "2024-03-12")))
test_results.append(check("Erroneous", "empty list", -1, find_day_zero([], "2024-03-12")))

rates = [1.20, 1.21, 1.22, 1.23, 1.24]
test_results.append(check("Normal", "exchange rate on a trading day", 1.22, get_value_on(trading_days, rates, "2024-03-08")))
test_results.append(check("Boundary", "weekend uses Friday's rate", 1.22, get_value_on(trading_days, rates, "2024-03-10")))
test_results.append(check("Boundary", "after the last date uses the last rate", 1.24, get_value_on(trading_days, rates, "2025-01-01")))
test_results.append(check("Erroneous", "before the first date", 0, get_value_on(trading_days, rates, "2023-01-01")))

print()
print("EVENT STUDY: ALPHA AND BETA")
# A stock that always moves exactly 2x the market plus 0.1%: alpha should be 0.001 and beta 2
market = [0.01, -0.02, 0.005, 0.03, -0.01]
stock = []
for m in market:
    stock.append(0.001 + 2 * m)
result = estimate_alpha_beta(stock, market)
test_results.append(check("Normal", "beta of a stock that moves 2x the market", 2.0, round(result[1], 10)))
test_results.append(check("Normal", "alpha of 0.1% a day", 0.001, round(result[0], 10)))
test_results.append(check("Erroneous", "market that never moves", None, estimate_alpha_beta([0.01, 0.02, 0.03], [0.01, 0.01, 0.01])))
test_results.append(check("Erroneous", "lists of different lengths", None, estimate_alpha_beta([0.01, 0.02], [0.01])))

print()
print("EVENT STUDY: AVERAGES AND T-STATISTICS")
# [1, 2, 3]: average 2, standard deviation 1, so t = 2 / (1 / square root of 3) = 3.464
result = mean_and_t_stat([1, 2, 3])
test_results.append(check("Normal", "average of 1, 2 and 3", 2.0, result[0]))
test_results.append(check("Normal", "t-statistic of 1, 2 and 3", 3.464, round(result[1], 3)))
test_results.append(check("Boundary", "one value has no t-statistic", [5.0, 0, 1], mean_and_t_stat([5.0])))
test_results.append(check("Erroneous", "empty list", [0, 0, 0], mean_and_t_stat([])))

print()
print("EVENT STUDY: SIZE GROUPS AND MARKET VALUES")
test_results.append(check("Normal", "Lockheed-sized contract", "Under 0.01%", get_size_group(0.009)))
test_results.append(check("Boundary", "exactly 0.1%", "0.1% to 1%", get_size_group(0.1)))
test_results.append(check("Boundary", "exactly 1%", "1% or more", get_size_group(1)))
test_results.append(check("Normal", "US company", 5000000, market_value_in_usd(1000000, 5, "USD", 1.25, 1.1, 0.65, 150)))
test_results.append(check("Boundary", "London price in pence: 500p x 1m shares at $1.25 per pound", 6250000.0, market_value_in_usd(1000000, 500, "GBp", 1.25, 1.1, 0.65, 150)))
test_results.append(check("Normal", "Tokyo price in yen: 3000 yen x 1m shares at 150 yen per dollar", 20000000.0, market_value_in_usd(1000000, 3000, "JPY", 1.25, 1.1, 0.65, 150)))
test_results.append(check("Erroneous", "currency with no exchange rate", 0, market_value_in_usd(1000000, 5, "CHF", 1.25, 1.1, 0.65, 150)))








# Live phase functions
print()
print("LIVE PHASE: WHICH COMPANIES TO RECORD")
live_tickers = get_live_tickers(ticker_rows)
test_results.append(check("Normal", "a US company still listed is recorded", True, "LMT" in live_tickers))
test_results.append(check("Boundary", "London listing is left out", False, "BA.L" in live_tickers))
test_results.append(check("Boundary", "Tokyo listing is left out", False, "5019.T" in live_tickers))
test_results.append(check("Boundary", "delisted company (old Raytheon) is left out", False, "RTN" in live_tickers))
test_results.append(check("Normal", "RTX is recorded even though one of its rows has an end date", True, "RTX" in live_tickers))
test_results.append(check("Normal", "each ticker only once", len(live_tickers), len(set(live_tickers))))

print()
print("LIVE PHASE: PARTS OF THE DAY")
test_results.append(check("Normal", "5:05pm, just after the contracts are published", True, in_time_windows("17:05")))
test_results.append(check("Normal", "the 9:30am open", True, in_time_windows("09:30")))
test_results.append(check("Boundary", "3:55pm, start of the evening window", True, in_time_windows("15:55")))
test_results.append(check("Boundary", "8:00pm, end of after-hours, not kept", False, in_time_windows("20:00")))
test_results.append(check("Boundary", "4:00am, start of pre-market", True, in_time_windows("04:00")))
test_results.append(check("Normal", "midday is not kept", False, in_time_windows("12:30")))
test_results.append(check("Erroneous", "11pm overnight is not kept", False, in_time_windows("23:00")))

print()
print("LIVE PHASE: IS A DAY COMPLETE?")
test_results.append(check("Normal", "yesterday is complete", True, day_is_complete("2027-01-04", "2027-01-05", "09:00")))
test_results.append(check("Boundary", "today after 8:05pm is complete", True, day_is_complete("2027-01-04", "2027-01-04", "21:30")))
test_results.append(check("Boundary", "today at 8:04pm is not complete yet", False, day_is_complete("2027-01-04", "2027-01-04", "20:04")))
test_results.append(check("Erroneous", "a future date is not complete", False, day_is_complete("2027-01-06", "2027-01-04", "21:30")))





# Paper trade functions
print()
print("PAPER TRADES: ADDING MINUTES")
test_results.append(check("Normal", "10 minutes after 5:28pm", "17:38", add_minutes("17:28", 10)))
test_results.append(check("Boundary", "crossing into the next hour", "18:05", add_minutes("17:55", 10)))
test_results.append(check("Boundary", "adding 0 minutes", "17:00", add_minutes("17:00", 0)))

print()
print("PAPER TRADES: FINDING PRICES")
# A quiet stock after hours: trades at 3:59pm, 5:12pm and 6:30pm only
times = ["15:59", "17:12", "18:30"]
closes = [100.0, 103.0, 104.0]
opens = [99.9, 102.5, 103.8]
test_results.append(check("Normal", "price at 5:30pm is the 5:12pm trade", 103.0, last_price_at_or_before(times, closes, "17:30")))
test_results.append(check("Boundary", "a trade exactly at the time counts", 104.0, last_price_at_or_before(times, closes, "18:30")))
test_results.append(check("Normal", "no trade since the close, so the price is still the 3:59pm one", 100.0, last_price_at_or_before(times, closes, "17:00")))
test_results.append(check("Erroneous", "no trade at all before the time", 0, last_price_at_or_before(times, closes, "15:00")))
test_results.append(check("Normal", "first trade at or after 5:10pm is at 5:12pm", ["17:12", 102.5], first_trade_at_or_after(times, opens, "17:10", "20:00")))
test_results.append(check("Boundary", "a trade exactly at 5:12pm counts", ["17:12", 102.5], first_trade_at_or_after(times, opens, "17:12", "20:00")))
test_results.append(check("Erroneous", "no trade before 8pm, so the paper trade cannot buy", ["", 0], first_trade_at_or_after(times, opens, "18:31", "20:00")))
test_results.append(check("Normal", "from 100 to 103 is +3%", 3.0, round(percent_change(100, 103), 6)))
test_results.append(check("Normal", "from 50 to 49 is -2%", -2.0, round(percent_change(50, 49), 6)))
test_results.append(check("Erroneous", "a missing starting price gives 0", 0, percent_change(0, 103)))

print()
print("PAPER TRADES: NEXT TRADING DAY AND GROUPS")
days = ["2027-01-14", "2027-01-15", "2027-01-19"]
test_results.append(check("Normal", "Thursday to Friday", "2027-01-15", next_trading_day(days, "2027-01-14")))
test_results.append(check("Normal", "Friday to Tuesday after a holiday Monday", "2027-01-19", next_trading_day(days, "2027-01-15")))
test_results.append(check("Erroneous", "no later day yet", "", next_trading_day(days, "2027-01-19")))
test_results.append(check("Normal", "2% of the company is the test group", "Test", get_test_group(2)))
test_results.append(check("Boundary", "exactly 1% is the test group", "Test", get_test_group(1)))
test_results.append(check("Boundary", "exactly 0.1% is the control group", "Control", get_test_group(0.1)))
test_results.append(check("Normal", "0.5% is the control group", "Control", get_test_group(0.5)))
test_results.append(check("Boundary", "0.09% is too small for either group", "", get_test_group(0.09)))






print()
print(test_results.count(True), "out of", len(test_results), "tests passed")
