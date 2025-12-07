
from datetime import datetime
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart
from os import path
import stock_data


# Main Menu
def main_menu(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Stock Analyzer ---")
        print("1 - Manage Stocks (Add, Update, Delete, List)")
        print("2 - Add Daily Stock Data (Date, Price, Volume)")
        print("3 - Show Report")
        print("4 - Show Chart")
        print("5 - Manage Data (Save, Load, Retrieve)")
        print("0 - Exit Program")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "3", "4", "5", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Stock Analyzer ---")
            print("1 - Manage Stocks (Add, Update, Delete, List)")
            print("2 - Add Daily Stock Data (Date, Price, Volume)")
            print("3 - Show Report")
            print("4 - Show Chart")
            print("5 - Manage Data (Save, Load, Retrieve)")
            print("0 - Exit Program")
            option = input("Enter Menu Option: ")
        if option == "1":
            manage_stocks(stock_list)
        elif option == "2":
            add_stock_data(stock_list)
        elif option == "3":
            display_report(stock_list)
        elif option == "4":
            display_chart(stock_list)
        elif option == "5":
            manage_data(stock_list)
        else:
            clear_screen()
            print("Goodbye")


# Manage Stocks
def manage_stocks(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Stocks ---")
        print("1 - Add Stock")
        print("2 - Update Shares")
        print("3 - Delete Stock")
        print("4 - List Stocks")
        print("0 - Exit Manage Stocks")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "3", "4", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("1 - Add Stock")
            print("2 - Update Shares")
            print("3 - Delete Stock")
            print("4 - List Stocks")
            print("0 - Exit Manage Stocks")
            option = input("Enter Menu Option: ")
        if option == "1":
            add_stock(stock_list)
        elif option == "2":
            update_shares(stock_list)
        elif option == "3":
            delete_stock(stock_list)
        elif option == "4":
            list_stocks(stock_list)
        else:
            print("Returning to Main Menu")


# Add new stock to track
def add_stock(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Add Stock ---")
        symbol = input("Enter Ticker Symbol (0 to stop): ").upper().strip()
        if symbol == "0" or symbol == "":
            option = "0"
            continue
        name = input("Enter Company Name: ").strip()
        shares_text = input("Enter Number of Shares: ")
        try:
            shares = float(shares_text)
        except ValueError:
            print("*** Invalid share amount, setting shares to 0.")
            shares = 0.0
        new_stock = Stock(symbol, name, shares)
        stock_list.append(new_stock)
        option = input(
            "Stock Added - Enter 0 to Stop or press Enter to Add Another Stock: "
        )


# Buy or Sell Shares Menu
def update_shares(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Update Shares ---")
        print("1 - Buy Shares")
        print("2 - Sell Shares")
        print("0 - Exit Update Shares")
        option = input("Enter Menu Option: ")
        if option == "1":
            buy_stock(stock_list)
        elif option == "2":
            sell_stock(stock_list)
        elif option == "0":
            pass
        else:
            print("*** Invalid Option ***")
            input("Press Enter to Continue")


# Buy Stocks (add to shares)
def buy_stock(stock_list):
    clear_screen()
    print("Buy Shares ---")
    if len(stock_list) == 0:
        print("*** No stocks available. Add a stock first.")
        input("Press Enter to Continue")
        return
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, " ", end="")
    print("]")
    symbol = input("Which stock do you want to buy?: ").upper().strip()
    target = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol:
            target = stock
            break
    if target is None:
        print("*** Symbol not found.")
        input("Press Enter to Continue")
        return
    qty_text = input("How many shares do you want to buy?: ")
    try:
        qty = float(qty_text)
    except ValueError:
        print("*** Invalid quantity.")
        input("Press Enter to Continue")
        return
    target.buy(qty)
    print("Shares purchased.")
    input("Press Enter to Continue")


# Sell Stocks (subtract from shares)
def sell_stock(stock_list):
    clear_screen()
    print("Sell Shares ---")
    if len(stock_list) == 0:
        print("*** No stocks available. Add a stock first.")
        input("Press Enter to Continue")
        return
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, " ", end="")
    print("]")
    symbol = input("Which stock do you want to sell?: ").upper().strip()
    target = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol:
            target = stock
            break
    if target is None:
        print("*** Symbol not found.")
        input("Press Enter to Continue")
        return
    qty_text = input("How many shares do you want to sell?: ")
    try:
        qty = float(qty_text)
    except ValueError:
        print("*** Invalid quantity.")
        input("Press Enter to Continue")
        return
    target.sell(qty)
    print("Shares sold.")
    input("Press Enter to Continue")


# Remove stock and all daily data
def delete_stock(stock_list):
    clear_screen()
    print("Delete Stock ---")
    if len(stock_list) == 0:
        print("*** No stocks to delete.")
        input("Press Enter to Continue")
        return
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, " ", end="")
    print("]")
    symbol = input("Which stock do you want to delete?: ").upper().strip()
    index_to_remove = None
    for i, stock in enumerate(stock_list):
        if stock.symbol.upper() == symbol:
            index_to_remove = i
            break
    if index_to_remove is not None:
        del stock_list[index_to_remove]
        print("Stock deleted.")
    else:
        print("*** Symbol not found.")
    input("Press Enter to Continue")


# List stocks being tracked
def list_stocks(stock_list):
    clear_screen()
    print("Stock List ---")
    print("SYMBOL      NAME                     SHARES")
    print("============================================")
    for stock in stock_list:
        print(f"{stock.symbol:<10}{stock.name:<25}{stock.shares:>8.1f}")
    input("Press Enter to Continue ***")


# Add Daily Stock Data
def add_stock_data(stock_list):
    clear_screen()
    if len(stock_list) == 0:
        print("*** No stocks available. Add a stock first.")
        input("Press Enter to Continue")
        return
    print("Add Daily Stock Data ---")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, " ", end="")
    print("]")
    symbol = input("Which stock do you want to use?: ").upper().strip()
    target = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol:
            target = stock
            break
    if target is None:
        print("*** Symbol not found.")
        input("Press Enter to Continue")
        return
    print("Ready to add data for:", target.symbol)
    print("Enter Data Separated by Commas - Do Not use Spaces")
    print("Enter a Blank Line to Quit")
    print("Enter Date,Price,Volume")
    print("Example: 8/28/20,47.85,10550")
    while True:
        line = input("Enter Date,Price,Volume: ")
        if line.strip() == "":
            break
        parts = line.split(",")
        if len(parts) != 3:
            print("*** Invalid format, try again.")
            continue
        date_str, price_str, volume_str = parts
        try:
            date_val = datetime.strptime(date_str.strip(), "%m/%d/%y")
            close_price = float(price_str)
            volume = float(volume_str)
        except ValueError:
            print("*** Invalid data, try again.")
            continue
        target.add_data(DailyData(date_val, close_price, volume))
    input("Press Enter to Continue")


# Display Report for All Stocks
def display_report(stock_data_list):
    clear_screen()
    print("Stock Report ---")
    if len(stock_data_list) == 0:
        print("*** No stocks in portfolio.")
        input("Press Enter to Continue")
        return
    for stock in stock_data_list:
        print()
        print("Report for:", stock.symbol, stock.name)
        print("Shares:", stock.shares)
        if len(stock.DataList) == 0:
            print("*** No daily history.")
            continue
        # sort this stock's history by date
        stock.DataList.sort(key=lambda d: d.date)
        first_price = stock.DataList[0].close
        last_price = stock.DataList[-1].close
        change = last_price - first_price
        if first_price != 0:
            change_pct = (change / first_price) * 100.0
        else:
            change_pct = 0.0
        print("Starting Price:", "${:0,.2f}".format(first_price))
        print("Ending Price:  ", "${:0,.2f}".format(last_price))
        print("Price Change:  ", "${:0,.2f}".format(change), f"({change_pct:0.2f}%)")
    print()
    print("--- Report Complete ---")
    input("Press Enter to Continue")


# Display Chart
def display_chart(stock_list):
    clear_screen()
    if len(stock_list) == 0:
        print("*** No stocks available.")
        input("Press Enter to Continue")
        return
    print("Show Chart ---")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, " ", end="")
    print("]")
    symbol = input("Which stock do you want to graph?: ").upper().strip()
    display_stock_chart(stock_list, symbol)
    input("Press Enter to Continue")


# Manage Data Menu
def manage_data(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Data ---")
        print("1 - Save Data to Database")
        print("2 - Load Data from Database")
        print("3 - Retrieve Data from Web")
        print("4 - Import from CSV File")
        print("0 - Exit Manage Data")
        option = input("Enter Menu Option: ")
        if option == "1":
            stock_data.save_stock_data(stock_list)
            print("---- Data Saved to Database ----")
            input("Press Enter to Continue")
        elif option == "2":
            stock_data.load_stock_data(stock_list)
            print("---- Data Loaded from Database ----")
            input("Press Enter to Continue")
        elif option == "3":
            retrieve_from_web(stock_list)
        elif option == "4":
            import_csv(stock_list)
        elif option == "0":
            pass
        else:
            print("*** Invalid Option - Try Again ***")
            input("Press Enter to Continue")


# Get stock price and volume history from Yahoo! Finance using Web Scraping
def retrieve_from_web(stock_list):
    clear_screen()
    if len(stock_list) == 0:
        print("*** No stocks in list. Add stocks first.")
        input("Press Enter to Continue")
        return
    print("Retrieving Stock Data from Yahoo! Finance ---")
    print("This will retrieve data from all stocks in your stock list.")
    start_date = input("Enter starting date (MM/DD/YY): ")
    end_date = input("Enter ending date (MM/DD/YY): ")
    try:
        record_count = stock_data.retrieve_stock_web(start_date, end_date, stock_list)
        print(f"Records Retrieved: {record_count}")
    except RuntimeWarning as ex:
        print("*** Error running Chrome driver:", ex)
    except Exception as ex:
        print("*** Unable to retrieve data:", ex)
    input("Press Enter to Continue")


# Import stock price and volume history from Yahoo! Finance using CSV Import
def import_csv(stock_list):
    clear_screen()
    if len(stock_list) == 0:
        print("*** No stocks in list. Add stocks first.")
        input("Press Enter to Continue")
        return
    print("Import from CSV File ---")
    print("Stock List: [", end="")
    for stock in stock_list:
        print(stock.symbol, " ", end="")
    print("]")
    symbol = input("Enter symbol to import data for: ").upper().strip()
    filename = input("Enter CSV filename (full path): ").strip()
    if filename == "":
        print("*** No filename entered.")
        input("Press Enter to Continue")
        return
    try:
        stock_data.import_stock_web_csv(stock_list, symbol, filename)
        print("File imported.")
    except FileNotFoundError:
        print("*** File not found.")
    except Exception as ex:
        print("*** Import failed:", ex)
    input("Press Enter to Continue")


# Begin program
def main():
    # check for database, create if not exists
    if path.exists("stocks.db") is False:
        stock_data.create_database()
    stock_list = []
    main_menu(stock_list)


# Program Starts Here
if __name__ == "__main__":
    # execute only if run as a stand-alone script
    main()
