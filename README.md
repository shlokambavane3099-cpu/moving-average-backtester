# Moving average backtester

A small Python script that tests a simple trading rule on daily closing prices and compares it with buying on Day 1 and holding.

The rule works out the average of the last 3 closing prices and the average of the last 7. If the 3-day average is above the 7-day average and no shares are held, it buys as many whole shares as the cash allows. If the 3-day average is below and shares are held, it sells them all. The script prints every buy and sell with its profit or loss, then compares the final money with Buy and Hold.

It uses only Python's `csv` module and `matplotlib`, with lists, loops and `if`/`else`.

![Chart from the sample data](backtest_chart.png)

## How to run

```bash
pip install matplotlib
python backtester.py
```

Run it from the folder that has `prices.csv`. It prints the results and saves the chart as `backtest_chart.png`.

## Files

`backtester.py` is the script. The settings at the top set the number of days in each average (try 10 and 50 for a year of prices), the starting cash, and whether to print every day.

`prices.csv` has 30 days of made-up prices for testing.

`wipro_prices.csv` has real daily closing prices of Wipro on the NSE, from 11 December 2024 to 11 December 2026, downloaded from Yahoo Finance. To run the script on it, change the settings at the top to `FILE_NAME = "wipro_prices.csv"`, `SHORT_DAYS = 10`, `LONG_DAYS = 50` and `SHOW_EVERY_DAY = False`.

`download_prices.py` downloads a fresh copy of the prices with `python download_prices.py`. For another company, change `SYMBOL` and `OUTPUT_FILE` at the top, for example to `TCS.NS` and `tcs_prices.csv`.

Any other CSV with `Date` and `Close` columns works too, as long as the oldest day comes first.

The script ignores brokerage charges and taxes, and it trades at the same closing price that triggered the buy or sell.
