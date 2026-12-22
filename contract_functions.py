# Functions used by usaspending_download.py, scraper.py, match_tickers.py and test_contract_functions.py
# Keeping them in one file means we can test them without downloading anything
# The war.gov functions are near the top, and the USAspending.gov functions are at the bottom

# Importing the necessary libraries
from bs4 import BeautifulSoup


# Column names follow the same order as each row that read_announcement_page() makes
column_names = [
    "Announcement date",
    "Agency",
    "Company",
    "Amount ($)",
    "Award type",
    "Competition",
    "Multiple awardees",
    "Small business",
    "Article link",
    "Text"
]

# The first three letters of each month, in order, so we can turn "Dec." into 12
months = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]





# Defining a function to check if any phrase from a list appears in some text
def contains_any(text, phrases):
    lower_text = text.lower()

    for phrase in phrases:
        if phrase in lower_text:
            return True

    return False





# Defining a function to turn a title like "Contracts for Dec. 4, 2026" into "2026-12-04"
# It gives back an empty string if the title does not have a date in it
def get_announcement_date(title):
    position = title.lower().find("for ")

    if position == -1:
        return ""

    # Split the text after "for " into words, e.g. ["Dec.", "4,", "2026"]
    words = title[position + 4:].split()

    if len(words) < 3:
        return ""

    # Only the first three letters matter, so "Sept." and "June" still work
    month_letters = words[0][0:3].lower()
    day = words[1].replace(",", "").replace(".", "")
    year = words[2].replace(",", "").replace(".", "")

    # Linear search through the months list to find the month number
    month_number = 0
    for i in range(len(months)):
        if months[i] == month_letters:
            month_number = i + 1

    # Check that everything we found makes sense before using it
    if month_number == 0:
        return ""
    if not day.isdigit() or not year.isdigit():
        return ""
    if len(year) != 4 or int(day) < 1 or int(day) > 31:
        return ""

    # Add a zero in front of single digit months and days so the dates sort properly
    month_text = str(month_number)
    if month_number < 10:
        month_text = "0" + month_text

    if len(day) == 1:
        day = "0" + day

    return year + "-" + month_text + "-" + day





# Defining a function to find the first dollar amount in a paragraph, e.g. "$1,685,748" becomes 1685748
# The first amount is the value of the contract. Later amounts are things like funds obligated
# It gives back 0 if there is no amount
def get_amount(text):
    position = text.find("$")

    if position == -1:
        return 0

    # Move past the $ sign and any spaces (some older pages write "$ 20,000,000")
    position = position + 1
    while position < len(text) and text[position] == " ":
        position = position + 1

    # Keep reading while we see digits or commas, but only keep the digits
    digits = ""
    while position < len(text) and (text[position].isdigit() or text[position] == ","):
        if text[position].isdigit():
            digits = digits + text[position]
        position = position + 1

    if digits == "":
        return 0

    return int(digits)





# Defining a function to get the company name, which is everything before the first comma
# e.g. "CloudJuncxion Inc.,* Raleigh, North Carolina, was awarded..." gives "CloudJuncxion Inc."
def get_company(text):
    position = text.find(",")

    if position == -1:
        return ""

    company = text[0:position]

    # Small businesses have a * after their name, which we do not want in the name
    company = company.replace("*", "")

    return company.strip()





# Defining a function to check for small businesses, which have ",*" straight after their name
def is_small_business(text):
    if ",*" in text:
        return True
    else:
        return False





# Defining a function to sort the award into one of four types
# New contracts should be bigger news than changes to contracts the market already knew about (H3)
def get_award_type(text):
    option_phrases = ["to exercise", "exercising", "exercise of an option", "exercise of option"]

    # Checked in this order on purpose. A modification can also mention options and earlier contracts
    if contains_any(text, ["modification"]):
        return "Modification"
    elif contains_any(text, option_phrases):
        return "Option"
    elif contains_any(text, ["previously awarded", "previously issued"]):
        return "Order on existing contract"
    else:
        return "New contract"





# Defining a function to find out how competitive the bidding was
def get_competition(text):
    sole_source_phrases = [
        "not competitively procured",
        "sole-source",
        "sole source",
        "other than full and open competition"
    ]

    # "with one received" covers "One bid was solicited with one received"
    one_bid_phrases = [
        "with one received",
        "one offer received",
        "one bid received",
        "one proposal received",
        "one response received"
    ]

    # Sole source is checked first because "not competitively procured" contains the word "competitive"
    if contains_any(text, sole_source_phrases):
        return "Sole source"
    elif contains_any(text, one_bid_phrases):
        return "One bid"
    elif contains_any(text, ["competitive", "received"]):
        return "Competitive"
    else:
        return "Not stated"





# Defining a function to check if more than one company shares the award
# These say "were awarded" or "have each been awarded" instead of "was awarded" or "has been awarded"
# We cannot tell how much each company will get, so the event study will probably leave these out
def is_multi_award(text):
    multi_award_phrases = [
        "were awarded",
        "were each awarded",
        "are being awarded",
        "are each being awarded",
        "have been awarded",
        "have each been awarded",
        "are awarded",
        "will compete for each order"
    ]

    return contains_any(text, multi_award_phrases)





# Defining a function to spot agency headings such as "NAVY" or "DEFENSE LOGISTICS AGENCY"
# isupper() is True when every letter is a capital letter
def is_agency_heading(text):
    if text.isupper() and "$" not in text:
        return True
    else:
        return False





# Defining a function to read one day's announcement page and turn every contract paragraph into a row
# Each row follows the same order as column_names at the top of this file
def read_announcement_page(html_text, announcement_date, link):
    soup = BeautifulSoup(html_text, "html.parser")

    # The announcement itself is inside <div class="body"> on war.gov
    body = soup.find("div", class_="body")

    if body is None:
        print("Could not find the announcement text on", link)
        return []

    rows = []

    # Contracts appear under the heading of the agency that awarded them
    agency = "Unknown"

    for paragraph in body.find_all("p"):
        # get_text() removes the HTML tags, then split and join tidies up spaces, tabs and new lines
        text = " ".join(paragraph.get_text().split())

        if is_agency_heading(text):
            # "CONTRACTS" is a title at the top of some older pages, not an agency
            if text != "CONTRACTS":
                agency = text

        # Every contract paragraph has a $ amount. Corrections to earlier days are skipped
        elif "$" in text and "correction" not in text[0:30].lower():
            # Save the results as one row in our list
            rows.append([
                announcement_date,
                agency,
                get_company(text),
                get_amount(text),
                get_award_type(text),
                get_competition(text),
                is_multi_award(text),
                is_small_business(text),
                link,
                text
            ])

    return rows





# Defining a function to find the stock ticker for a company on a given date
# Each row in ticker_rows looks like [keyword, ticker, parent company, start date, end date, notes]
# The dates matter because of mergers, e.g. "Raytheon" means RTN before April 2020 and RTX after
# It gives back ["", ""] if the company is not in our list
def find_ticker(company, announcement_date, ticker_rows):
    # Lower case and remove spaces so "L3 Harris" and "L3Harris" both match the keyword "l3harris"
    simple_company = str(company).lower().replace(" ", "")

    for row in ticker_rows:
        keyword = row[0].lower().replace(" ", "")
        start_date = row[3]
        end_date = row[4]

        # Dates written as YYYY-MM-DD can be compared like normal text, e.g. "2019-05-01" < "2020-04-03"
        # A blank start or end date means there is no limit
        after_start = start_date == "" or announcement_date >= start_date
        before_end = end_date == "" or announcement_date <= end_date

        if keyword in simple_company and after_start and before_end:
            return [row[1], row[2]]

    return ["", ""]









# ---------------------------------------------------------------------------------------------
# USAspending.gov functions
# These are used by usaspending_download.py for the historic data
# ---------------------------------------------------------------------------------------------

# Column names follow the same order as each row that make_usaspending_row() makes
usaspending_column_names = [
    "Action date",
    "Agency",
    "Company",
    "Recipient UEI",
    "Amount ($)",
    "Award type",
    "Action type code",
    "Competition",
    "Award ID",
    "Mod",
    "Contract type",
    "Description",
    "NAICS",
    "PSC",
    "Award key"
]





# Defining a function to work out how many days are in a month, so we know each month's last date
# Leap years: every 4 years, except century years (like 2100), unless they divide by 400 (like 2000)
# It gives back 0 if the month number is not between 1 and 12
def days_in_month(year, month):
    month_lengths = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

    if month < 1 or month > 12:
        return 0

    if month == 2:
        if (year % 4 == 0 and year % 100 != 0) or year % 400 == 0:
            return 29

    return month_lengths[month - 1]





# Defining a function to make a list of every month between two months, e.g. [[2015, 11], [2015, 12], [2016, 1]]
# We download one month at a time so that each request stays small
def make_month_list(first_year, first_month, last_year, last_month):
    month_list = []
    year = first_year
    month = first_month

    # Keep going until we pass the last month
    while year < last_year or (year == last_year and month <= last_month):
        month_list.append([year, month])
        month = month + 1

        # After December, go back to January of the next year
        if month == 13:
            month = 1
            year = year + 1

    return month_list





# Defining a function to sort a USAspending contract action into a type, like get_award_type() does for war.gov
# Mod "0" means the original award rather than a later change to it
# The award key ends in "-NONE-" when the contract stands on its own, or names the bigger contract it is an order under
# Action type "G" means an option was exercised and "C" means extra money was added to work already agreed
def get_award_type_usaspending(mod, action_type, award_key):
    if mod == "0":
        if "_-NONE-_" in award_key:
            return "New contract"
        else:
            return "Order on existing contract"
    elif action_type == "G":
        return "Option"
    elif action_type == "C":
        return "Funding only"
    else:
        return "Modification"





# Defining a function to make one key that identifies a contract action
# The award key identifies the contract and the Mod number identifies which change to it
def make_key(result):
    return str(result["generated_internal_id"]) + "|" + str(result["Mod"])





# Defining a function to label how competitive a contract action was
# competed_keys and not_competed_keys come from downloading the same month again with a competition filter
def get_competition_label(key, competed_keys, not_competed_keys):
    if key in competed_keys:
        return "Competed"
    elif key in not_competed_keys:
        return "Not competed"
    else:
        return "Not stated"





# Defining a function to turn one result from the USAspending API into a row for our CSV file
# Each row follows the same order as usaspending_column_names above
def make_usaspending_row(result, competition):
    # Some values can be missing (None), so we swap those for something sensible
    amount = result["Transaction Amount"]
    if amount is None:
        amount = 0

    action_type = result["Action Type"]
    if action_type is None:
        action_type = ""

    description = result["Transaction Description"]
    if description is None:
        description = ""

    # NAICS (industry) and PSC (product) come back as {"code": ..., "description": ...}, so we only keep the code
    naics = ""
    if result["NAICS"] is not None:
        naics = result["NAICS"]["code"]

    psc = ""
    if result["PSC"] is not None:
        psc = result["PSC"]["code"]

    mod = str(result["Mod"])
    award_key = str(result["generated_internal_id"])

    return [
        result["Action Date"],
        result["Awarding Sub Agency"],
        result["Recipient Name"],
        result["Recipient UEI"],
        round(amount, 2),
        get_award_type_usaspending(mod, action_type, award_key),
        action_type,
        competition,
        result["Award ID"],
        mod,
        result["Award Type"],
        description,
        naics,
        psc,
        award_key
    ]








# ---------------------------------------------------------------------------------------------
# Price functions
# These are used by prices.py
# ---------------------------------------------------------------------------------------------

# Defining a function to turn a ticker into a safe file name for its prices
# e.g. "^GSPC" becomes "INDEX_GSPC.csv" and "GBPUSD=X" becomes "GBPUSD_X.csv"
def make_file_name(ticker):
    name = ticker.replace("^", "INDEX_")
    name = name.replace("=", "_")
    return name + ".csv"





# Defining a function to make a sorted list of the different tickers in a column, leaving out blanks
def get_unique_tickers(ticker_column):
    tickers = []

    for ticker in ticker_column:
        if ticker != "" and ticker not in tickers:
            tickers.append(ticker)

    tickers.sort()
    return tickers









# ---------------------------------------------------------------------------------------------
# Event study functions
# These are used by event_study.py
# ---------------------------------------------------------------------------------------------

# Defining a function to find "day 0": the first trading day AFTER the contract date
# Contracts are announced at 5pm New York time, after the regular session has closed, so the first full
# trading session after the news is the next trading day
# dates must be a sorted list of "YYYY-MM-DD" text, which can be compared like normal text
# This is a binary search: each step halves the part of the list still being searched
# It gives back the position of day 0 in the list, or -1 if there is no trading day after the date
def find_day_zero(dates, contract_date):
    low = 0
    high = len(dates) - 1
    answer = -1

    while low <= high:
        middle = (low + high) // 2

        if dates[middle] > contract_date:
            # This date is after the contract, so it could be day 0, but an earlier one might be too
            answer = middle
            high = middle - 1
        else:
            # This date is on or before the contract date, so day 0 must be later
            low = middle + 1

    return answer





# Defining a function to find a value (like an exchange rate) on a date, using the last value
# on or before that date if there is none that day, e.g. a weekend uses Friday's rate
# dates must be a sorted list of "YYYY-MM-DD" text. It gives back 0 if the date is before all the dates
def get_value_on(dates, values, date):
    # find_day_zero gives the first date AFTER this date, so the one before it is the last date on or before
    position = find_day_zero(dates, date)

    if position == -1:
        position = len(dates)

    position = position - 1

    if position < 0:
        return 0

    return values[position]





# Defining a function to estimate the market model for one stock: return = alpha + beta x market return
# Beta is how much the stock usually moves when the market moves by 1%, and alpha is its usual extra return
# beta = sum of (market - average market) x (stock - average stock), divided by sum of (market - average market) squared
# It gives back [alpha, beta], or None if there is not enough data to work them out
def estimate_alpha_beta(stock_returns, market_returns):
    n = len(stock_returns)

    if n < 2 or n != len(market_returns):
        return None

    stock_average = sum(stock_returns) / n
    market_average = sum(market_returns) / n

    top = 0
    bottom = 0
    for i in range(n):
        top = top + (market_returns[i] - market_average) * (stock_returns[i] - stock_average)
        bottom = bottom + (market_returns[i] - market_average) ** 2

    # If the market never moved, beta cannot be worked out
    if bottom == 0:
        return None

    beta = top / bottom
    alpha = stock_average - beta * market_average

    return [alpha, beta]





# Defining a function to work out the average of a list and its t-statistic
# The t-statistic tells us whether an average is far enough from zero to be more than luck:
# t = average / (standard deviation / square root of how many values)
# Roughly, a t-statistic above 2 or below -2 means the average is unlikely to be zero (5% significance)
# It gives back [average, t-statistic, number of values]
def mean_and_t_stat(values):
    n = len(values)

    if n == 0:
        return [0, 0, 0]

    average = sum(values) / n

    if n < 2:
        return [average, 0, n]

    # Sample standard deviation (dividing by n - 1)
    total = 0
    for value in values:
        total = total + (value - average) ** 2
    standard_deviation = (total / (n - 1)) ** 0.5

    if standard_deviation == 0:
        return [average, 0, n]

    t_stat = average / (standard_deviation / n ** 0.5)

    return [average, t_stat, n]





# Defining a function to put each contract into a size group, based on its value as a percentage
# of the company's market value (H2). e.g. a $10m contract for a $100bn company is 0.01%
size_groups = ["Under 0.01%", "0.01% to 0.1%", "0.1% to 1%", "1% or more"]

def get_size_group(percent_of_market_value):
    if percent_of_market_value < 0.01:
        return size_groups[0]
    elif percent_of_market_value < 0.1:
        return size_groups[1]
    elif percent_of_market_value < 1:
        return size_groups[2]
    else:
        return size_groups[3]





# Defining a function to turn a market value into US dollars
# Yahoo gives London prices in pence (GBp), so those are divided by 100 to get pounds first
# gbp_usd, eur_usd and aud_usd are dollars per pound, euro and Australian dollar; usd_jpy is yen per dollar
# It gives back 0 for any currency we do not have an exchange rate for
def market_value_in_usd(shares, price, currency, gbp_usd, eur_usd, aud_usd, usd_jpy):
    value = shares * price

    if currency == "USD":
        return value
    elif currency == "GBp":
        return value / 100 * gbp_usd
    elif currency == "GBP":
        return value * gbp_usd
    elif currency == "EUR":
        return value * eur_usd
    elif currency == "AUD":
        return value * aud_usd
    elif currency == "JPY":
        return value / usd_jpy
    else:
        return 0









# ---------------------------------------------------------------------------------------------
# Live phase functions
# These are used by live_prices.py and live_contracts.py
# ---------------------------------------------------------------------------------------------

# Defining a function to choose which companies to record in the live phase
# Each row in ticker_rows looks like [keyword, ticker, parent company, start date, end date, notes]
# We keep tickers that are still listed (a row with no end date) and listed in the US (no "." in the
# ticker, so not "BA.L" or "5019.T"), because after-hours trading is a US thing
def get_live_tickers(ticker_rows):
    tickers = []

    for row in ticker_rows:
        ticker = row[1]
        end_date = row[4]

        if end_date == "" and "." not in ticker and ticker not in tickers:
            tickers.append(ticker)

    tickers.sort()
    return tickers





# The parts of the day we keep, in New York time, written as "HH:MM" text
# Evening: the 4pm close, then after-hours trading until 8pm (contracts are published at 5pm)
# Morning: pre-market trading from 4am, then the 9:30am open and the first half hour
evening_start = "15:55"
evening_end = "20:00"
morning_start = "04:00"
morning_end = "10:00"


# Defining a function to check whether a time is in one of the parts of the day we keep
# "HH:MM" text can be compared like normal text, e.g. "17:05" < "20:00"
def in_time_windows(time_text):
    in_evening = evening_start <= time_text < evening_end
    in_morning = morning_start <= time_text < morning_end

    if in_evening or in_morning:
        return True
    else:
        return False





# Defining a function to check whether a day's prices are complete and can be saved
# A day is complete once after-hours trading has finished at 8pm New York time (with 5 minutes to spare)
def day_is_complete(date_text, now_date, now_time):
    if date_text < now_date:
        return True
    elif date_text == now_date and now_time >= "20:05":
        return True
    else:
        return False









# ---------------------------------------------------------------------------------------------
# Paper trade functions
# These are used by paper_trades.py, which follows the rules frozen in PREDICTION.md
# ---------------------------------------------------------------------------------------------

# Defining a function to add minutes to a time written as "HH:MM" text, e.g. "17:28" + 10 = "17:38"
def add_minutes(time_text, minutes):
    hours = int(time_text[0:2])
    mins = int(time_text[3:5]) + minutes

    hours = hours + mins // 60
    mins = mins % 60

    return str(hours).zfill(2) + ":" + str(mins).zfill(2)





# Defining a function to find the price at a given time: the last traded price at or before that minute
# times are "HH:MM" text in order, prices are the matching closing price of each minute
# It gives back 0 if there was no trade at or before that time
def last_price_at_or_before(times, prices, time_text):
    price = 0

    for i in range(len(times)):
        if times[i] <= time_text:
            price = prices[i]

    return price





# Defining a function to find the first trade at or after a given time, but before end_time
# This is when the paper trade buys. times are "HH:MM" text in order, prices are each minute's opening price
# It gives back [time, price], or ["", 0] if nobody traded in that period
def first_trade_at_or_after(times, prices, time_text, end_time):
    for i in range(len(times)):
        if times[i] >= time_text and times[i] < end_time:
            return [times[i], prices[i]]

    return ["", 0]





# Defining a function to work out a percentage change, e.g. from 100 to 103 is 3.0
# It gives back 0 if the starting price is missing (0), so check prices before using it
def percent_change(start_price, end_price):
    if start_price == 0:
        return 0

    return (end_price / start_price - 1) * 100





# Defining a function to find the next trading day after a date
# dates are "YYYY-MM-DD" text in order. It gives back "" if there is no later date yet
def next_trading_day(dates, date):
    for day in dates:
        if day > date:
            return day

    return ""





# Defining a function to put an event into the test group or the control group (see PREDICTION.md)
# Test group: contracts worth 1% or more of the company. Control group: 0.1% to 1%. Smaller ones are left out
def get_test_group(percent_of_market_value):
    if percent_of_market_value >= 1:
        return "Test"
    elif percent_of_market_value >= 0.1:
        return "Control"
    else:
        return ""
