
from datetime import datetime
from os import path
from tkinter import *
from tkinter import ttk
from tkinter import messagebox, simpledialog, filedialog
import csv
import stock_data
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart, sortStocks, sortDailyData


class StockApp:
    def __init__(self):
        self.stock_list = []
        # check for database, create if not exists
        if path.exists("stocks.db") is False:
            stock_data.create_database()

        # --- Create main window ---
        self.root = Tk()
        self.root.title("(myname) Stock Manager")  # Replace with your name if desired

        # --- Menubar and menus ---
        self.menubar = Menu(self.root)

        # File menu
        self.filemenu = Menu(self.menubar, tearoff=0)
        self.filemenu.add_command(label="Load Data", command=self.load)
        self.filemenu.add_command(label="Save Data", command=self.save)
        self.filemenu.add_separator()
        self.filemenu.add_command(label="Exit", command=self.root.destroy)
        self.menubar.add_cascade(label="File", menu=self.filemenu)

        # Web menu
        self.webmenu = Menu(self.menubar, tearoff=0)
        self.webmenu.add_command(
            label="Scrape Data from Yahoo! Finance...", command=self.scrape_web_data
        )
        self.webmenu.add_command(
            label="Import CSV From Yahoo! Finance...", command=self.importCSV_web_data
        )
        self.menubar.add_cascade(label="Web", menu=self.webmenu)

        # Chart menu
        self.chartmenu = Menu(self.menubar, tearoff=0)
        self.chartmenu.add_command(
            label="Show Price Chart", command=self.display_chart
        )
        self.menubar.add_cascade(label="Chart", menu=self.chartmenu)

        # Attach menus to window
        self.root.config(menu=self.menubar)

        # --- Main layout frames ---

        main_frame = Frame(self.root)
        main_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)

        # Stock list on the left
        list_frame = Frame(main_frame)
        list_frame.pack(side=LEFT, fill=Y)

        Label(list_frame, text="Stock List").pack(anchor=W)
        self.stockList = Listbox(list_frame, height=18)
        self.stockList.pack(side=LEFT, fill=Y)
        self.stockList.bind("<<ListboxSelect>>", self.update_data)
        list_scroll = Scrollbar(list_frame, orient=VERTICAL, command=self.stockList.yview)
        list_scroll.pack(side=RIGHT, fill=Y)
        self.stockList.config(yscrollcommand=list_scroll.set)

        # Tabs on the right
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(side=RIGHT, fill=BOTH, expand=True)

        self.mainTab = Frame(self.notebook)
        self.historyTab = Frame(self.notebook)
        self.reportTab = Frame(self.notebook)

        self.notebook.add(self.mainTab, text="Main")
        self.notebook.add(self.historyTab, text="History")
        self.notebook.add(self.reportTab, text="Report")

        # --- Main tab content ---

        self.headingLabel = Label(self.mainTab, text="No stock selected")
        self.headingLabel.grid(row=0, column=0, columnspan=3, pady=(5, 10), sticky=W)

        # Add stock section
        Label(self.mainTab, text="Add Stock").grid(
            row=1, column=0, sticky=W, pady=(5, 0)
        )

        Label(self.mainTab, text="Symbol:").grid(row=2, column=0, sticky=E, padx=(0, 5))
        self.addSymbolEntry = Entry(self.mainTab, width=10)
        self.addSymbolEntry.grid(row=2, column=1, sticky=W)

        Label(self.mainTab, text="Name:").grid(row=3, column=0, sticky=E, padx=(0, 5))
        self.addNameEntry = Entry(self.mainTab, width=25)
        self.addNameEntry.grid(row=3, column=1, sticky=W)

        Label(self.mainTab, text="Shares:").grid(row=4, column=0, sticky=E, padx=(0, 5))
        self.addSharesEntry = Entry(self.mainTab, width=10)
        self.addSharesEntry.grid(row=4, column=1, sticky=W)

        Button(self.mainTab, text="Add Stock", command=self.add_stock).grid(
            row=5, column=0, columnspan=2, pady=5, sticky=W
        )

        # Update shares section
        Label(self.mainTab, text="Update Shares").grid(
            row=6, column=0, sticky=W, pady=(15, 0)
        )

        Label(self.mainTab, text="Shares:").grid(row=7, column=0, sticky=E, padx=(0, 5))
        self.updateSharesEntry = Entry(self.mainTab, width=10)
        self.updateSharesEntry.grid(row=7, column=1, sticky=W)

        Button(self.mainTab, text="Buy", command=self.buy_shares).grid(
            row=8, column=0, pady=5, sticky=E
        )
        Button(self.mainTab, text="Sell", command=self.sell_shares).grid(
            row=8, column=1, pady=5, sticky=W
        )
        Button(self.mainTab, text="Delete Stock", command=self.delete_stock).grid(
            row=9, column=0, columnspan=2, pady=(15, 0), sticky=W
        )

        # --- History tab ---

        self.dailyDataList = Text(self.historyTab, width=60, height=18)
        self.dailyDataList.pack(side=LEFT, fill=BOTH, expand=True)
        history_scroll = Scrollbar(
            self.historyTab, orient=VERTICAL, command=self.dailyDataList.yview
        )
        history_scroll.pack(side=RIGHT, fill=Y)
        self.dailyDataList.config(yscrollcommand=history_scroll.set)

        # --- Report tab ---

        self.stockReport = Text(self.reportTab, width=60, height=18)
        self.stockReport.pack(side=LEFT, fill=BOTH, expand=True)
        report_scroll = Scrollbar(
            self.reportTab, orient=VERTICAL, command=self.stockReport.yview
        )
        report_scroll.pack(side=RIGHT, fill=Y)
        self.stockReport.config(yscrollcommand=report_scroll.set)

        # Start GUI loop
        self.root.mainloop()

    # This section provides the functionality

    # Load stocks and history from database.
    def load(self):
        self.stockList.delete(0, END)
        stock_data.load_stock_data(self.stock_list)
        sortStocks(self.stock_list)
        for stock in self.stock_list:
            self.stockList.insert(END, stock.symbol)
        messagebox.showinfo("Load Data", "Data Loaded")

    # Save stocks and history to database.
    def save(self):
        stock_data.save_stock_data(self.stock_list)
        messagebox.showinfo("Save Data", "Data Saved")

    # Refresh history and report tabs
    def update_data(self, evt):
        self.display_stock_data()

    # Display stock price and volume history.
    def display_stock_data(self):
        if self.stockList.curselection() == ():
            return
        symbol = self.stockList.get(self.stockList.curselection())
        selected_stock = None
        for stock in self.stock_list:
            if stock.symbol == symbol:
                selected_stock = stock
                break
        if selected_stock is None:
            return

        self.headingLabel["text"] = (
            selected_stock.name + " - " + str(selected_stock.shares) + " Shares"
        )
        self.dailyDataList.delete("1.0", END)
        self.stockReport.delete("1.0", END)

        # History tab
        self.dailyDataList.insert(END, "- Date -   - Price -   - Volume -\n")
        self.dailyDataList.insert(END, "=================================\n")
        for daily_data in selected_stock.DataList:
            row = (
                daily_data.date.strftime("%m/%d/%y")
                + "   "
                + "${:0,.2f}".format(daily_data.close)
                + "   "
                + str(int(daily_data.volume))
                + "\n"
            )
            self.dailyDataList.insert(END, row)

        # Report tab (similar idea to console report)
        if len(selected_stock.DataList) == 0:
            self.stockReport.insert(END, "*** No daily history.\n")
        else:
            data_sorted = sorted(selected_stock.DataList, key=lambda d: d.date)
            first_price = data_sorted[0].close
            last_price = data_sorted[-1].close
            change = last_price - first_price
            if first_price != 0:
                change_pct = (change / first_price) * 100.0
            else:
                change_pct = 0.0

            self.stockReport.insert(
                END,
                f"Report for: {selected_stock.symbol} {selected_stock.name}\n",
            )
            self.stockReport.insert(END, f"Shares: {selected_stock.shares}\n\n")
            self.stockReport.insert(
                END, f"Starting Price: ${first_price:0,.2f}\n"
            )
            self.stockReport.insert(
                END, f"Ending Price:   ${last_price:0,.2f}\n"
            )
            self.stockReport.insert(
                END,
                f"Price Change:   ${change:0,.2f} ({change_pct:0.2f}%)\n",
            )

    # Add new stock to track.
    def add_stock(self):
        symbol = self.addSymbolEntry.get().upper().strip()
        name = self.addNameEntry.get().strip()
        shares_text = str(self.addSharesEntry.get())
        if symbol == "" or name == "":
            messagebox.showwarning("Add Stock", "Symbol and Name are required.")
            return
        try:
            shares = float(shares_text)
        except ValueError:
            messagebox.showwarning("Add Stock", "Shares must be a number.")
            return
        new_stock = Stock(symbol, name, shares)
        self.stock_list.append(new_stock)
        # keep list sorted
        sortStocks(self.stock_list)
        self.stockList.delete(0, END)
        for stock in self.stock_list:
            self.stockList.insert(END, stock.symbol)
        self.addSymbolEntry.delete(0, END)
        self.addNameEntry.delete(0, END)
        self.addSharesEntry.delete(0, END)

    # Buy shares of stock.
    def buy_shares(self):
        if self.stockList.curselection() == ():
            messagebox.showwarning("Buy Shares", "Select a stock first.")
            return
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                try:
                    qty = float(self.updateSharesEntry.get())
                except ValueError:
                    messagebox.showwarning("Buy Shares", "Enter a numeric value.")
                    return
                stock.buy(qty)
                self.headingLabel["text"] = (
                    stock.name + " - " + str(stock.shares) + " Shares"
                )
        messagebox.showinfo("Buy Shares", "Shares Purchased")
        self.updateSharesEntry.delete(0, END)
        self.display_stock_data()

    # Sell shares of stock.
    def sell_shares(self):
        if self.stockList.curselection() == ():
            messagebox.showwarning("Sell Shares", "Select a stock first.")
            return
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                try:
                    qty = float(self.updateSharesEntry.get())
                except ValueError:
                    messagebox.showwarning("Sell Shares", "Enter a numeric value.")
                    return
                stock.sell(qty)
                self.headingLabel["text"] = (
                    stock.name + " - " + str(stock.shares) + " Shares"
                )
        messagebox.showinfo("Sell Shares", "Shares Sold")
        self.updateSharesEntry.delete(0, END)
        self.display_stock_data()

    # Remove stock and all history from being tracked.
    def delete_stock(self):
        if self.stockList.curselection() == ():
            messagebox.showwarning("Delete Stock", "Select a stock first.")
            return
        index = self.stockList.curselection()[0]
        symbol = self.stockList.get(index)
        if not messagebox.askyesno("Delete Stock", f"Delete {symbol}?"):
            return
        # Remove from listbox
        self.stockList.delete(index)
        # Remove from internal list
        for i, stock in enumerate(self.stock_list):
            if stock.symbol == symbol:
                del self.stock_list[i]
                break
        self.headingLabel["text"] = "No stock selected"
        self.dailyDataList.delete("1.0", END)
        self.stockReport.delete("1.0", END)

    # Get data from web scraping.
    def scrape_web_data(self):
        """
        Ask the user for a date range and retrieve data for all stocks
        using the retrieve_stock_web() function.
        """
        if len(self.stock_list) == 0:
            messagebox.showwarning(
                "Get Data From Web", "Add at least one stock before retrieving data."
            )
            return

        dateFrom = simpledialog.askstring(
            "Starting Date", "Enter Starting Date (m/d/yy)"
        )
        if dateFrom is None:
            return
        dateTo = simpledialog.askstring(
            "Ending Date", "Enter Ending Date (m/d/yy)"
        )
        if dateTo is None:
            return

        try:
            record_count = stock_data.retrieve_stock_web(
                dateFrom, dateTo, self.stock_list
            )
        except RuntimeWarning:
            messagebox.showerror(
                "Cannot Get Data from Web", "Check PATH for Chrome Driver"
            )
            return
        except Exception as ex:
            messagebox.showerror(
                "Cannot Get Data from Web", "Unexpected error: " + str(ex)
            )
            return

        self.display_stock_data()
        messagebox.showinfo(
            "Get Data From Web", f"Data Retrieved ({record_count} records)."
        )

    # Import CSV stock history file.
    def importCSV_web_data(self):
        if self.stockList.curselection() == ():
            messagebox.showwarning(
                "Import CSV", "Select a stock before importing a CSV file."
            )
            return
        symbol = self.stockList.get(self.stockList.curselection())
        filename = filedialog.askopenfilename(
            title="Select " + symbol + " File to Import",
            filetypes=[("Yahoo Finance! CSV", "*.csv"), ("All Files", "*.*")],
        )
        if filename == "":
            return
        try:
            stock_data.import_stock_web_csv(self.stock_list, symbol, filename)
        except FileNotFoundError:
            messagebox.showerror("Import CSV", "File not found.")
            return
        except Exception as ex:
            messagebox.showerror("Import CSV", "Import failed: " + str(ex))
            return

        self.display_stock_data()
        messagebox.showinfo("Import Complete", symbol + " import complete")

    # Display stock price chart.
    def display_chart(self):
        if self.stockList.curselection() == ():
            messagebox.showwarning(
                "Show Chart", "Select a stock before displaying a chart."
            )
            return
        symbol = self.stockList.get(self.stockList.curselection())
        display_stock_chart(self.stock_list, symbol)


def main():
    app = StockApp()


if __name__ == "__main__":
    main()
