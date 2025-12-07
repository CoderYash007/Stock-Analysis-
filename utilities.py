

import matplotlib.pyplot as plt
from os import system, name



def clear_screen():
    if name == "nt":  
        _ = system("cls")
    else:  
        _ = system("clear")



def sortStocks(stock_list):
    """Sort the list of Stock objects in-place by ticker symbol."""
    stock_list.sort(key=lambda stk: stk.symbol.upper())



def sortDailyData(stock_list):
    """Sort the DailyData list for each stock from oldest to newest."""
    for stock in stock_list:
        stock.DataList.sort(key=lambda d: d.date)



def display_stock_chart(stock_list, symbol):
    """
    Display a simple price-vs-date line chart for the given symbol.
    """
    symbol = symbol.upper()
    target = None

    for stock in stock_list:
        if stock.symbol.upper() == symbol:
            target = stock
            break

    if target is None:
        print("*** Symbol not found in stock list.")
        return

    if len(target.DataList) == 0:
        print("*** No history available for that stock.")
        return


    target.DataList.sort(key=lambda d: d.date)

    dates = [d.date for d in target.DataList]
    prices = [d.close for d in target.DataList]

    plt.figure()
    plt.plot(dates, prices)
    plt.title(target.name)
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.gcf().autofmt_xdate()
    plt.show()
