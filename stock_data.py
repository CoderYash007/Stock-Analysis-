
import sqlite3
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from bs4 import BeautifulSoup
import re
import pandas as pd
import os
import csv
import time
from datetime import datetime
from utilities import clear_screen
from utilities import sortDailyData
from stock_class import Stock, DailyData


# Create the SQLite database
def create_database():
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    createStockTableCmd = """CREATE TABLE IF NOT EXISTS stocks (
                            symbol TEXT NOT NULL PRIMARY KEY,
                            name TEXT,
                            shares REAL
                        );"""
    createDailyDataTableCmd = """CREATE TABLE IF NOT EXISTS dailyData (
                                symbol TEXT NOT NULL,
                                date TEXT NOT NULL,
                                price REAL NOT NULL,
                                volume REAL NOT NULL,
                                PRIMARY KEY (symbol, date)
                        );"""
    cur.execute(createStockTableCmd)
    cur.execute(createDailyDataTableCmd)
    conn.commit()
    conn.close()


# Save stocks and daily data into database
def save_stock_data(stock_list):
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    cur = conn.cursor()
    insertStockCmd = """INSERT INTO stocks
                            (symbol, name, shares)
                            VALUES
                            (?, ?, ?); """
    insertDailyDataCmd = """INSERT INTO dailyData
                                    (symbol, date, price, volume)
                                    VALUES
                                    (?, ?, ?, ?);"""
    for stock in stock_list:
        insertValues = (stock.symbol, stock.name, stock.shares)
        try:
            cur.execute(insertStockCmd, insertValues)
            cur.execute("COMMIT;")
        except:
            # If the stock already exists, ignore the error.
            pass
        for daily_data in stock.DataList:
            insertValues = (
                stock.symbol,
                daily_data.date.strftime("%m/%d/%y"),
                daily_data.close,
                daily_data.volume,
            )
            try:
                cur.execute(insertDailyDataCmd, insertValues)
                cur.execute("COMMIT;")
            except:
                # Duplicate daily rows are ignored.
                pass
    conn.close()


# Load stocks and daily data from database
def load_stock_data(stock_list):
    stock_list.clear()
    stockDB = "stocks.db"
    conn = sqlite3.connect(stockDB)
    stockCur = conn.cursor()
    stockSelectCmd = """SELECT symbol, name, shares
                    FROM stocks; """
    stockCur.execute(stockSelectCmd)
    stockRows = stockCur.fetchall()
    for row in stockRows:
        new_stock = Stock(row[0], row[1], row[2])
        dailyDataCur = conn.cursor()
        dailyDataCmd = """SELECT date, price, volume
                        FROM dailyData
                        WHERE symbol=?; """
        selectValue = new_stock.symbol
        dailyDataCur.execute(dailyDataCmd, (selectValue,))
        dailyDataRows = dailyDataCur.fetchall()
        for dailyRow in dailyDataRows:
            daily_data = DailyData(
                datetime.strptime(dailyRow[0], "%m/%d/%y"),
                float(dailyRow[1]),
                float(dailyRow[2]),
            )
            new_stock.add_data(daily_data)
        stock_list.append(new_stock)
    conn.close()
    sortDailyData(stock_list)


# Get stock price history from web using Web Scraping
def retrieve_stock_web(dateStart, dateEnd, stock_list):
    """
    Retrieve historical daily data for every stock in stock_list from Yahoo! Finance.

    dateStart and dateEnd are strings in m/d/yy format.
    Returns the number of DailyData records added.
    """
    # Convert the dates to the Unix time values expected by Yahoo! Finance.
    start_struct = time.strptime(dateStart, "%m/%d/%y")
    end_struct = time.strptime(dateEnd, "%m/%d/%y")
    period1 = str(int(time.mktime(start_struct)))
    period2 = str(int(time.mktime(end_struct)))

    total_records = 0

    for stock in stock_list:
        symbol = stock.symbol.upper()

        url = (
            "https://finance.yahoo.com/quote/"
            + symbol
            + "/history?period1="
            + period1
            + "&period2="
            + period2
            + "&interval=1d&filter=history&frequency=1d"
        )

        # Set up Chrome for Selenium.  This assumes you have the Chrome driver
        # on your PATH, as described in the lab instructions.
        options = webdriver.ChromeOptions()
        options.add_experimental_option("excludeSwitches", ["enable-logging"])
        # Disabling javascript makes the HTML easier to scrape.
        options.add_experimental_option(
            "prefs", {"profile.managed_default_content_settings.javascript": 2}
        )

        try:
            driver = webdriver.Chrome(options=options)
            driver.implicitly_wait(60)
            driver.get(url)
            page_source = driver.page_source
            driver.quit()
        except Exception as exc:
            # Try to close the browser cleanly, then raise a friendly error.
            try:
                driver.quit()
            except Exception:
                pass
            raise RuntimeWarning("Chrome Driver Not Found") from exc

        soup = BeautifulSoup(page_source, "html.parser")

        # The price history is in the main table on the page.
        history_table = soup.find("table")
        if history_table is None:
            continue

        for row in history_table.find_all("tr"):
            cells = row.find_all("td")
            # A regular price row has 7 columns.  Skip dividends/splits/etc.
            if len(cells) != 7:
                continue

            values = [c.get_text(strip=True) for c in cells]
            try:
                price_date = datetime.strptime(values[0], "%b %d, %Y")
                close_price = float(values[5].replace(",", ""))
                volume = float(values[6].replace(",", ""))
            except ValueError:
                # If parsing fails, just ignore that row.
                continue

            stock.add_data(DailyData(price_date, close_price, volume))
            total_records += 1

    # Keep data in chronological order for charts and reports.
    sortDailyData(stock_list)
    return total_records


# Get price and volume history from Yahoo! Finance using CSV import.
def import_stock_web_csv(stock_list, symbol, filename):
    """
    Import historical data for a single stock from a Yahoo! Finance CSV file.

    symbol: ticker symbol of the stock to update.
    filename: full path to the CSV file.
    """
    target = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol.upper():
            target = stock
            break

    if target is None:
        raise ValueError("Symbol not found in stock list")

    with open(filename, newline="") as stockdata:
        datareader = csv.reader(stockdata, delimiter=",")
        # Skip the header line.
        next(datareader, None)
        for row in datareader:
            # Expecting at least 7 columns: Date, Open, High, Low, Close, Adj Close, Volume
            if len(row) < 7:
                continue
            try:
                price_date = datetime.strptime(row[0], "%Y-%m-%d")
                close_price = float(row[4])
                volume = float(row[6])
            except ValueError:
                # Ignore any badly formatted rows.
                continue

            daily_data = DailyData(price_date, close_price, volume)
            target.add_data(daily_data)

    sortDailyData(stock_list)


def main():
    clear_screen()
    print("This module will handle data storage and retrieval.")


if __name__ == "__main__":
    main()
