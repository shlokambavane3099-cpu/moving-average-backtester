# ==============================================================
#  DOWNLOAD REAL DAILY PRICES FROM YAHOO FINANCE
# ==============================================================
#  This script downloads the closing price of a share for every
#  trading day and saves it as a CSV file (Date,Close) that
#  backtester.py can read.
#
#  How to run (needs internet):
#      python download_prices.py
#
#  It only uses modules that come with Python, so there is
#  nothing to install.
# ==============================================================

import csv                # to write the CSV file
import datetime           # to turn Yahoo's time numbers into dates
import json               # to read Yahoo's reply
import urllib.request     # to download from the internet


# --------------------------------------------------------------
# STEP 0: SETTINGS (you can change these)
# --------------------------------------------------------------
SYMBOL = "WIPRO.NS"            # Yahoo's name for Wipro on the NSE
                               # (others: TCS.NS, INFY.NS, RELIANCE.NS)
HOW_LONG = "2y"                # 2y = 2 years, 1y = 1 year, 6mo = 6 months
OUTPUT_FILE = "wipro_prices.csv"


# --------------------------------------------------------------
# STEP 1: DOWNLOAD THE PRICES
# --------------------------------------------------------------
# shortcut: Yahoo's chart address is unofficial and can change or block us; if it stops working, download a CSV from the NSE website by hand.
url = "https://query1.finance.yahoo.com/v8/finance/chart/" + SYMBOL + "?range=" + HOW_LONG + "&interval=1d"

# Yahoo can refuse requests that don't look like a web browser,
# so we send a browser-like name along with the request.
request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

try:
    with urllib.request.urlopen(request, timeout=30) as response:
        reply_text = response.read().decode("utf-8")
except Exception as problem:
    print("Could not download the prices:", problem)
    print("Check your internet connection and the SYMBOL setting.")
    exit()

reply = json.loads(reply_text)


# --------------------------------------------------------------
# STEP 2: PICK OUT THE DATES AND CLOSING PRICES
# --------------------------------------------------------------
# Yahoo's reply is like a big dictionary. The parts we need are:
#   timestamps = when each trading day started, in seconds since 1 Jan 1970
#   closes     = the closing price of each of those days
result = reply["chart"]["result"]
if result is None:
    print("Yahoo sent no prices for", SYMBOL)
    exit()

timestamps = result[0]["timestamp"]
closes = result[0]["indicators"]["quote"][0]["close"]

# Yahoo's times are in world time (UTC). India is 5 hours 30 minutes
# ahead, and Yahoo gives this gap in seconds: 5.5 x 60 x 60 = 19800.
gap_seconds = result[0]["meta"]["gmtoffset"]

# shortcut: if you run this while the market is open, today's "close" is only the latest price; run it after 3:30 pm IST.
dates = []
prices = []
for i in range(len(timestamps)):
    if closes[i] is None:          # a day without a price, so skip it
        continue
    moment = datetime.datetime.fromtimestamp(timestamps[i] + gap_seconds, datetime.timezone.utc)
    dates.append(moment.strftime("%Y-%m-%d"))   # looks like 2026-12-11
    prices.append(closes[i])


# --------------------------------------------------------------
# STEP 3: CHECK THE DATES GO FROM OLDEST TO NEWEST
# --------------------------------------------------------------
# backtester.py needs the oldest day first. Dates written like
# 2026-12-11 can be compared as text, so this check is simple.
for i in range(1, len(dates)):
    assert dates[i] > dates[i - 1], "Dates are out of order at " + dates[i]


# --------------------------------------------------------------
# STEP 4: SAVE THE CSV FILE
# --------------------------------------------------------------
# newline="" stops Windows from adding a blank line after every row
with open(OUTPUT_FILE, "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Date", "Close"])
    for i in range(len(dates)):
        writer.writerow([dates[i], f"{prices[i]:.2f}"])   # 2 decimal places

print("Saved", len(dates), "days of", SYMBOL, "prices to", OUTPUT_FILE)
print("From", dates[0], "to", dates[-1])
