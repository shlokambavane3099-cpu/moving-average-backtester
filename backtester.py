# ==============================================================
#  SIMPLE MOVING AVERAGE BACKTESTER
# ==============================================================
#  A "backtest" means testing a trading rule on OLD prices to see
#  if the rule would have made money.
#
#  Our rule (the number of days can be changed in STEP 0):
#    Short average = average of the last 3 closing prices
#    Long average  = average of the last 7 closing prices
#    Short average ABOVE long average and we own no shares -> BUY
#    Short average BELOW long average and we own shares    -> SELL
#
#  At the end we compare our rule with "Buy and Hold", which means
#  buying shares on Day 1 and keeping them till the last day.
#
#  What this simple version ignores:
#    - brokerage charges and taxes
#    - it trades at the same closing price that gave the signal
#      (in real life you could only trade the next day)
#
#  How to run:
#    1. Install matplotlib once:   pip install matplotlib
#    2. Keep prices.csv in the same folder as this file.
#    3. Open that folder in the terminal and type:
#           python backtester.py
# ==============================================================

import csv                        # built-in module to read CSV files
import matplotlib.pyplot as plt   # used only for drawing the chart


# --------------------------------------------------------------
# STEP 0: SETTINGS (you can change these numbers)
# --------------------------------------------------------------
FILE_NAME = "prices.csv"   # file with the prices
SHORT_DAYS = 3             # number of days in the short average
LONG_DAYS = 7              # number of days in the long average
# For a bigger file (about 1 year of prices), try
# SHORT_DAYS = 10 and LONG_DAYS = 50

STARTING_CASH = 10000      # we start with Rs. 10000

SHOW_EVERY_DAY = True      # True  = print one line for every day
                           # False = print only the buys and sells
                           # (use False for very big files)


# --------------------------------------------------------------
# STEP 1: READ THE PRICES FROM THE CSV FILE
# --------------------------------------------------------------
# Each line of prices.csv looks like this:   2026-09-01,100.00
# We put the dates in one list and the prices in another list.
# The two lists line up: dates[0] and prices[0] are for Day 1,
# dates[1] and prices[1] are for Day 2, and so on.
# (Python starts counting from 0, so Day 1 is at position 0.)
# The prices must go from the oldest day to the newest day.

dates = []
prices = []

# encoding="utf-8-sig" lets Python read the file even if it was
# saved from Excel (Excel sometimes adds a hidden mark at the start)
with open(FILE_NAME, "r", encoding="utf-8-sig") as file:
    reader = csv.reader(file)

    # The first line has the column names, like: Date,Close
    # next() reads just that line, so the loop below gets only data.
    header = next(reader)

    # Find which column has the date and which has the closing price.
    # This way a downloaded file with extra columns (Open, High, Low...)
    # also works, as long as it has "Date" and "Close" columns.
    if "Date" not in header or "Close" not in header:
        print("The CSV file needs a 'Date' column and a 'Close' column.")
        exit()
    date_column = header.index("Date")
    close_column = header.index("Close")

    for row in reader:
        if len(row) == 0:          # skip empty lines
            continue
        dates.append(row[date_column])
        prices.append(float(row[close_column]))   # text "100.00" -> number 100.0

number_of_days = len(prices)


# --------------------------------------------------------------
# STEP 2: CHECK THAT THE SETTINGS MAKE SENSE
# --------------------------------------------------------------
if SHORT_DAYS >= LONG_DAYS:
    print("SHORT_DAYS must be smaller than LONG_DAYS.")
    exit()

# The long average needs LONG_DAYS prices before it has a value.
if number_of_days < LONG_DAYS:
    print("Not enough prices in", FILE_NAME)
    print("A", LONG_DAYS, "day average needs at least", LONG_DAYS, "days of prices.")
    exit()


# --------------------------------------------------------------
# STEP 3: FUNCTION TO FIND THE AVERAGE OF THE LAST FEW DAYS
# --------------------------------------------------------------
# Average (mean) = sum of the prices / number of prices
#
# Example: 3 day average on Day 10 (position 9 in the list)
#   last 3 prices = 93, 95, 98   (Day 8, Day 9, Day 10)
#   sum           = 93 + 95 + 98 = 286
#   average       = 286 / 3 = 95.33
#
# It is called a "moving" average because every new day the oldest
# price drops out and the newest price comes in.

def average_of_last_days(price_list, today, how_many_days):
    # In the first few days there are not enough prices yet.
    # For example, a 7 day average is not possible on Day 3.
    # Then we return None, which means "no value yet".
    if today + 1 < how_many_days:
        return None

    # Position of the oldest price we need.
    # Example: today = 9 and how_many_days = 3 gives first_day = 7,
    # so we add the prices at positions 7, 8 and 9.
    first_day = today - how_many_days + 1

    total = 0
    for position in range(first_day, today + 1):
        total = total + price_list[position]

    return total / how_many_days


# --------------------------------------------------------------
# STEP 4: FUNCTION FOR PROFIT AND LOSS (same as our maths book)
# --------------------------------------------------------------
# CP = cost price (money we paid), SP = selling price (money we got)
#   If SP > CP:  Profit = SP - CP   and   Profit % = Profit / CP x 100
#   If SP < CP:  Loss   = CP - SP   and   Loss %   = Loss / CP x 100
# The function gives back a sentence that we can print.
# Note: {profit:.2f} means "show the number with 2 decimal places".

def profit_or_loss(cost_price, selling_price):
    if selling_price > cost_price:
        profit = selling_price - cost_price
        percent = profit / cost_price * 100
        return f"PROFIT of Rs. {profit:.2f} ({percent:.2f}%)"
    elif selling_price < cost_price:
        loss = cost_price - selling_price
        percent = loss / cost_price * 100
        return f"LOSS of Rs. {loss:.2f} ({percent:.2f}%)"
    else:
        return "no profit, no loss"


# --------------------------------------------------------------
# STEP 5: WORK OUT BOTH AVERAGES FOR EVERY DAY
# --------------------------------------------------------------
# After this loop, short_averages[9] is the short average on Day 10,
# long_averages[9] is the long average on Day 10, and so on.
short_averages = []
long_averages = []

for day in range(number_of_days):
    short_averages.append(average_of_last_days(prices, day, SHORT_DAYS))
    long_averages.append(average_of_last_days(prices, day, LONG_DAYS))


# --------------------------------------------------------------
# STEP 6: OUR STARTING POSITION (the "state" variables)
# --------------------------------------------------------------
# These three variables remember what we own as we go day by day.
cash = STARTING_CASH   # money that is not in shares
shares_held = 0        # how many shares we own right now
buy_price = 0          # price we paid for each share in our last buy

# Lists that remember things for the chart
strategy_money = []    # our total money (cash + shares) on each day
buy_days = []          # day numbers when we bought
buy_day_prices = []    # the price on those days
sell_days = []         # day numbers when we sold
sell_day_prices = []   # the price on those days

# Counters for the final report
completed_trades = 0   # one buy + one sell = one completed trade
profit_trades = 0
loss_trades = 0


# --------------------------------------------------------------
# STEP 7: SET UP "BUY AND HOLD" TO COMPARE WITH
# --------------------------------------------------------------
# Buy and Hold = buy as many shares as we can on Day 1, never sell.
# We can only buy whole shares, so we use division with quotient:
#   number of shares = quotient of (cash / price)    -> the // sign
#   cash left over   = cash - (shares x price)       -> like a remainder
# Example: 10000 // 98 = 102 shares, 102 x 98 = 9996, so Rs. 4 is left.
# int() turns 102.0 into 102, because // on decimal numbers gives 102.0
hold_shares = int(STARTING_CASH // prices[0])
hold_cash_left = STARTING_CASH - hold_shares * prices[0]
hold_money = []        # Buy and Hold total money on each day


# --------------------------------------------------------------
# STEP 8: GO THROUGH THE PRICES ONE DAY AT A TIME
# --------------------------------------------------------------
print("=" * 72)
print("SIMPLE MOVING AVERAGE BACKTESTER")
print("=" * 72)
print(f"File: {FILE_NAME} ({number_of_days} days, {dates[0]} to {dates[-1]})")
print(f"Short average: last {SHORT_DAYS} days | Long average: last {LONG_DAYS} days")
print(f"Starting cash: Rs. {STARTING_CASH:.2f}")
print()

if SHOW_EVERY_DAY:
    print("Day  Date           Price  Short avg   Long avg  Action  Total money")
    print("-" * 72)

for day in range(number_of_days):
    # "day" is the position in the list, so day = 0 means Day 1
    price = prices[day]
    action = "-"           # becomes BUY or SELL if we trade today
    trade_details = ""     # a sentence about today's trade, if any

    # We can only compare once the long average has a value.
    # (The short average always has one by then, as SHORT_DAYS is smaller.)
    if long_averages[day] is not None:
        short_today = short_averages[day]
        long_today = long_averages[day]

        # Checking shares_held means we buy only once, then wait for a sell,
        # instead of buying again every day the short average stays on top.

        # ----- BUY: short average above long average AND we own no shares -----
        if short_today > long_today and shares_held == 0:
            shares_to_buy = int(cash // price)    # whole shares only (quotient)
            if shares_to_buy > 0:                 # skip if we can't afford even 1
                cost = shares_to_buy * price
                cash = cash - cost
                shares_held = shares_to_buy
                buy_price = price

                buy_days.append(day + 1)
                buy_day_prices.append(price)
                action = "BUY"
                trade_details = f"{shares_held} shares at Rs. {price:.2f}, "
                trade_details = trade_details + f"paid Rs. {cost:.2f}, cash left Rs. {cash:.2f}"

        # ----- SELL: short average below long average AND we own shares -----
        elif short_today < long_today and shares_held > 0:
            money_paid = shares_held * buy_price   # CP of this trade
            money_got = shares_held * price        # SP of this trade
            cash = cash + money_got
            result = profit_or_loss(money_paid, money_got)

            completed_trades = completed_trades + 1
            if money_got > money_paid:
                profit_trades = profit_trades + 1
            elif money_got < money_paid:
                loss_trades = loss_trades + 1

            sell_days.append(day + 1)
            sell_day_prices.append(price)
            action = "SELL"
            trade_details = f"{shares_held} shares at Rs. {price:.2f} (bought at Rs. {buy_price:.2f}), "
            trade_details = trade_details + f"got Rs. {money_got:.2f} -> {result}"

            # We sold everything, so we own nothing now
            shares_held = 0
            buy_price = 0

    # Total money today = cash + (number of shares x today's price)
    # (Some people call this the "portfolio value".)
    total_money = cash + shares_held * price
    strategy_money.append(total_money)

    # Same formula for Buy and Hold
    hold_money.append(hold_cash_left + hold_shares * price)

    # Print today's line. The first days have no average yet (None),
    # so we print "-" for them.
    # Things like :>9 inside the { } only push the text to the right
    # so the columns line up. They do not change any values.
    if SHOW_EVERY_DAY:
        if short_averages[day] is None:
            short_text = "-"
        else:
            short_text = f"{short_averages[day]:.2f}"

        if long_averages[day] is None:
            long_text = "-"
        else:
            long_text = f"{long_averages[day]:.2f}"

        print(f"{day + 1:>3}  {dates[day]:<10}  {price:>8.2f}  {short_text:>9}  {long_text:>9}  {action:>6}  {total_money:>11.2f}")

    # Print the trade details (if we traded today)
    if trade_details != "":
        print(f"     >>> {action} on Day {day + 1} ({dates[day]}): {trade_details}")


# --------------------------------------------------------------
# STEP 9: FINAL RESULTS
# --------------------------------------------------------------
last_price = prices[-1]    # [-1] means the last item in the list

# If we still own shares on the last day, we count them at the
# last day's price (we don't actually sell them).
strategy_final = cash + shares_held * last_price
hold_final = hold_cash_left + hold_shares * last_price

print()
print("=" * 72)
print("RESULTS")
print("=" * 72)
print("Moving average strategy:")
print(f"   Completed trades: {completed_trades} ({profit_trades} with profit, {loss_trades} with loss)")
if shares_held > 0:
    print(f"   Still holding {shares_held} shares bought at Rs. {buy_price:.2f},")
    print(f"   counted at the last price of Rs. {last_price:.2f}")
print(f"   Final money: Rs. {strategy_final:.2f} -> {profit_or_loss(STARTING_CASH, strategy_final)}")
print()
print("Buy and Hold:")
print(f"   Bought {hold_shares} shares on Day 1 at Rs. {prices[0]:.2f} and never sold")
print(f"   Final money: Rs. {hold_final:.2f} -> {profit_or_loss(STARTING_CASH, hold_final)}")
print()

if strategy_final > hold_final:
    print(f"The moving average strategy did better by Rs. {strategy_final - hold_final:.2f}")
elif hold_final > strategy_final:
    print(f"Buy and Hold did better by Rs. {hold_final - strategy_final:.2f}")
else:
    print("Both ended with exactly the same money.")


# --------------------------------------------------------------
# STEP 10: DRAW THE CHART
# --------------------------------------------------------------
# Every line uses day numbers 1, 2, 3, ... on the x-axis.
day_numbers = []
for day in range(number_of_days):
    day_numbers.append(day + 1)

# Dates are long, so we write only some of them under the chart.
# step = quotient of (number of days / 6), so we get about 6 dates.
# A date is shown when the remainder of (position / step) is 0.
# With 30 days, step = 5, so positions 0, 5, 10, 15, 20, 25 get a date.
step = number_of_days // 6
if step == 0:
    step = 1
label_days = []
label_dates = []
for day in range(number_of_days):
    if day % step == 0:
        label_days.append(day + 1)
        label_dates.append(dates[day])

# Hide the top and right border lines of each chart (looks cleaner)
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

plt.figure(figsize=(12, 8))

# ----- Top chart: price, both averages, buy and sell points -----
plt.subplot(2, 1, 1)       # 2 rows, 1 column, this is chart number 1
plt.plot(day_numbers, prices, color="#9c9c9c", linewidth=2, label="Closing price")
# The first few averages are None, and matplotlib just leaves them
# out, so each average line starts on the first day it has a value.
plt.plot(day_numbers, short_averages, color="#257de0", linewidth=2, label=f"{SHORT_DAYS} day average")
plt.plot(day_numbers, long_averages, color="#f47230", linewidth=2, label=f"{LONG_DAYS} day average")
# Triangles for trades: pointing up = buy, pointing down = sell.
# edgecolors="white" puts a thin white ring around each triangle, and
# zorder=3 draws the triangles on top of the lines.
plt.scatter(buy_days, buy_day_prices, marker="^", s=140, color="#008a17",
            edgecolors="white", linewidths=1.5, zorder=3, label="Buy")
plt.scatter(sell_days, sell_day_prices, marker="v", s=140, color="#ec4647",
            edgecolors="white", linewidths=1.5, zorder=3, label="Sell")
plt.title("Closing price with the two moving averages")
plt.ylabel("Price (Rs.)")
plt.xticks(label_days, label_dates)
plt.grid(color="#e7e7e7")
plt.legend()

# ----- Bottom chart: total money each day -----
plt.subplot(2, 1, 2)       # chart number 2 (below the first one)
plt.plot(day_numbers, strategy_money, color="#6a4ce2", linewidth=2, label="Moving average strategy")
plt.plot(day_numbers, hold_money, color="#9c9c9c", linewidth=2, label="Buy and Hold")
# A dashed line at the starting money: above it = profit, below it = loss
plt.axhline(STARTING_CASH, color="#666666", linewidth=1.5, linestyle="--",
            label=f"Starting money (Rs. {STARTING_CASH})")
plt.title("Total money (cash + shares) on each day")
plt.ylabel("Money (Rs.)")
plt.xlabel("Date")
plt.xticks(label_days, label_dates)
plt.grid(color="#e7e7e7")
plt.legend()

plt.tight_layout()                           # stop titles and labels from overlapping
plt.savefig("backtest_chart.png", dpi=150)   # save a picture of the chart
print()
print("Chart saved as backtest_chart.png")
plt.show()                                   # open the chart in a window
