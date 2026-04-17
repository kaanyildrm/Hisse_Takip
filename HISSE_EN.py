import requests
from bs4 import BeautifulSoup
import time
import re
import csv
from datetime import datetime


class Stock:
    def __init__(self):
        self.running = True
        # Reuse a single session for all requests (faster, more efficient)
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

    # ─────────────────────────────────────────────
    #  MAIN PROGRAM FLOW
    # ─────────────────────────────────────────────

    def program(self):
        choice = self.menu()
        actions = {
            "1": ("Fetching current prices...", self.current_price),
            "2": ("Fetching company profile...", self.company_profile),
            "3": ("Fetching current values...", self.current_values),
            "4": ("Fetching return figures...", self.returns),
            "5": ("Fetching index memberships...", self.index_membership),
            "6": ("Fetching multiple stock prices...", self.multi_price),
            "7": ("Exiting...", self.exit),
        }
        if choice in actions:
            message, function = actions[choice]
            print(f"\n{message}\n")
            time.sleep(1)
            function()

    def menu(self):
        options = (
            "\nWelcome to the Is Yatirim Stock Tracker."
            "\n\nPlease select an option:\n"
            "\n[1] - Current Price"
            "\n[2] - Company Profile"
            "\n[3] - Current Values"
            "\n[4] - Return Figures"
            "\n[5] - Index Memberships"
            "\n[6] - Multi-Stock Price Comparison"
            "\n[7] - Exit"
            "\n\nYour choice: "
        )

        while True:
            try:
                choice = input(options).strip()
                if not re.fullmatch(r"[1-7]", choice):
                    raise ValueError("Please enter a number between 1 and 7.")
            except ValueError as error:
                print(f"\n[ERROR] {error}\n")
                time.sleep(1)
            else:
                return choice

    # ─────────────────────────────────────────────
    #  HELPER METHODS
    # ─────────────────────────────────────────────

    def _get(self, url):
        """Performs a safe HTTP GET request and returns a BeautifulSoup parser.
        Catches all common network errors gracefully instead of crashing."""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, "html.parser")
        except requests.exceptions.ConnectionError:
            print("[ERROR] Could not connect to the internet.")
        except requests.exceptions.Timeout:
            print("[ERROR] The server did not respond (timeout).")
        except requests.exceptions.HTTPError as e:
            print(f"[ERROR] HTTP error: {e}")
        except requests.exceptions.RequestException as e:
            print(f"[ERROR] Unexpected network error: {e}")
        return None

    def _get_ticker(self):
        """Prompts the user for a stock ticker and returns it in uppercase."""
        return input("Please enter the stock ticker (e.g. THYAO): ").strip().upper()

    def _save_csv(self, filename, headers, rows):
        """Saves the given rows to a timestamped CSV file in the current directory."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        full_name = f"{filename}_{timestamp}.csv"
        try:
            with open(full_name, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)
            print(f"\n[SUCCESS] Data saved to '{full_name}'.")
        except OSError as e:
            print(f"[ERROR] Could not save file: {e}")

    def _go_back(self):
        """Asks the user whether to return to the main menu or exit the program.
        Uses a simple return instead of recursion to avoid stack overflow."""
        while True:
            x = input("\nPress [M] to return to the main menu, or [C] to exit: ").strip().upper()
            if x == "M":
                print("\nReturning to main menu...\n")
                time.sleep(1)
                return
            elif x == "C":
                self.exit()
            else:
                print("Invalid input. Please press [M] or [C].")

    # ─────────────────────────────────────────────
    #  FEATURES
    # ─────────────────────────────────────────────

    def current_price(self):
        """Fetches the current price, change, and volume data for a single stock."""
        while True:
            ticker = self._get_ticker()
            url = "https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/default.aspx"
            parser = self._get(url)
            if parser is None:
                self._go_back()
                return
            try:
                row = parser.find(
                    "a",
                    {"href": f"/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={ticker}"}
                ).parent.parent.find_all("td")

                labels = ["Price", "Change (%)", "Change (TL)", "Volume (TL)", "Volume (Units)"]
                values = []
                for i in range(1, 6):
                    # Column 2 (Change %) uses a <span> tag, all others use direct text
                    text = row[i].span.get_text(strip=True) if i == 2 else row[i].get_text(strip=True)
                    values.append(text)

                print(f"\n── {ticker} Current Price ──")
                for label, value in zip(labels, values):
                    print(f"  {label:<20}: {value}")

                save = input("\nWould you like to save the results as CSV? (Y/N): ").strip().upper()
                if save == "Y":
                    self._save_csv(f"{ticker}_price", ["Ticker"] + labels, [[ticker] + values])
                break

            except AttributeError:
                print(f"[ERROR] '{ticker}' not found. Please enter a valid ticker.")
                time.sleep(1)

        self._go_back()

    def multi_price(self):
        """Fetches and compares current prices for multiple stocks in one query."""
        entry = input("Enter tickers separated by commas (e.g. THYAO, ASELS, SISE): ")
        tickers = [s.strip().upper() for s in entry.split(",") if s.strip()]

        if not tickers:
            print("[ERROR] Please enter at least one ticker.")
            self._go_back()
            return

        # Only one HTTP request needed — all tickers are on the same page
        url = "https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/default.aspx"
        parser = self._get(url)
        if parser is None:
            self._go_back()
            return

        labels = ["Price", "Change (%)", "Change (TL)", "Volume (TL)", "Volume (Units)"]
        all_rows = []

        print(f"\n{'─'*60}")
        for ticker in tickers:
            try:
                row = parser.find(
                    "a",
                    {"href": f"/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={ticker}"}
                ).parent.parent.find_all("td")

                values = []
                for i in range(1, 6):
                    text = row[i].span.get_text(strip=True) if i == 2 else row[i].get_text(strip=True)
                    values.append(text)

                print(f"\n  [{ticker}]")
                for label, value in zip(labels, values):
                    print(f"    {label:<20}: {value}")
                all_rows.append([ticker] + values)

            except AttributeError:
                print(f"  [{ticker}] - Not found or invalid ticker.")

        print(f"{'─'*60}")

        if all_rows:
            save = input("\nWould you like to save the results as CSV? (Y/N): ").strip().upper()
            if save == "Y":
                self._save_csv("multi_stock_prices", ["Ticker"] + labels, all_rows)

        self._go_back()

    def company_profile(self):
        """Fetches the company identity and profile information from the stock card page."""
        while True:
            ticker = self._get_ticker()
            url = f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={ticker}"
            parser = self._get(url)
            if parser is None:
                self._go_back()
                return
            try:
                div = parser.find("div", {"id": "ctl00_ctl58_g_6618a196_7edb_4964_a018_a88cc6875488"})
                if not div:
                    raise AttributeError
                rows = div.find_all("tr")
                print(f"\n── {ticker} Company Profile ──")
                data = []
                for row in rows:
                    field = row.th.get_text(strip=True)
                    value = row.td.get_text(strip=True)
                    print(f"  {field:<30}: {value}")
                    data.append([field, value])

                save = input("\nWould you like to save the results as CSV? (Y/N): ").strip().upper()
                if save == "Y":
                    self._save_csv(f"{ticker}_profile", ["Field", "Value"], data)
                break

            except AttributeError:
                print(f"[ERROR] '{ticker}' not found. Please enter a valid ticker.")
                time.sleep(1)

        self._go_back()

    def current_values(self):
        """Fetches the current financial valuation metrics for a stock."""
        while True:
            ticker = self._get_ticker()
            url = f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={ticker}"
            parser = self._get(url)
            if parser is None:
                self._go_back()
                return
            try:
                div = parser.find("div", {"id": "ctl00_ctl58_g_76ae4504_9743_4791_98df_dce2ca95cc0d"})
                if not div:
                    raise AttributeError
                rows = div.find_all("tr")
                print(f"\n── {ticker} Current Values ──")
                data = []
                for row in rows:
                    field = row.th.get_text(strip=True)
                    value = row.td.get_text(strip=True)
                    print(f"  {field:<30}: {value}")
                    data.append([field, value])

                save = input("\nWould you like to save the results as CSV? (Y/N): ").strip().upper()
                if save == "Y":
                    self._save_csv(f"{ticker}_current_values", ["Field", "Value"], data)
                break

            except AttributeError:
                print(f"[ERROR] '{ticker}' not found. Please enter a valid ticker.")
                time.sleep(1)

        self._go_back()

    def returns(self):
        """Fetches daily, weekly, monthly, and year-to-date return figures for a stock."""
        while True:
            ticker = self._get_ticker()
            url = f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={ticker}"
            parser = self._get(url)
            if parser is None:
                self._go_back()
                return
            try:
                div = parser.find("div", {"id": "ctl00_ctl58_g_aa8fd74f_f3b0_41b2_9767_ea6f3a837982"})
                if not div:
                    raise AttributeError
                rows = div.find("table").find("tbody").find_all("tr")
                print(f"\n── {ticker} Return Figures ──")
                labels = ["Unit", "Daily (%)", "Weekly (%)", "Monthly (%)", "YTD (%)"]
                all_rows = []
                for row in rows:
                    cols = row.find_all("td")
                    if len(cols) >= 5:
                        # Use get_text() on each column (fixes the original .strin typo bug)
                        values = [cols[i].get_text(strip=True) for i in range(5)]
                        for label, value in zip(labels, values):
                            print(f"  {label:<20}: {value}")
                        print()
                        all_rows.append(values)

                save = input("Would you like to save the results as CSV? (Y/N): ").strip().upper()
                if save == "Y":
                    self._save_csv(f"{ticker}_returns", labels, all_rows)
                break

            except AttributeError:
                print(f"[ERROR] '{ticker}' not found. Please enter a valid ticker.")
                time.sleep(1)

        self._go_back()

    def index_membership(self):
        """Fetches the list of stock market indices that the given stock belongs to."""
        while True:
            ticker = self._get_ticker()
            url = f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={ticker}"
            parser = self._get(url)
            if parser is None:
                self._go_back()
                return
            try:
                div = parser.find("div", {"id": "ctl00_ctl58_g_655a851d_3b9f_45b0_a2d4_b287d18715c9"})
                if not div:
                    raise AttributeError
                th_labels = div.find_all("th")
                td_values = div.find_all("td")
                print(f"\n── {ticker} Index Memberships ──")
                data = []
                for th, td in zip(th_labels, td_values):
                    field = th.get_text(strip=True)
                    value = td.get_text(strip=True)
                    print(f"  {field:<30}: {value}")
                    data.append([field, value])

                save = input("\nWould you like to save the results as CSV? (Y/N): ").strip().upper()
                if save == "Y":
                    self._save_csv(f"{ticker}_indices", ["Index", "Value"], data)
                break

            except AttributeError:
                print(f"[ERROR] '{ticker}' not found or no index data available.")
                time.sleep(1)

        self._go_back()

    def exit(self):
        """Exits the program cleanly."""
        print("\nExiting the program. Goodbye!\n")
        self.running = False
        exit()


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    tracker = Stock()
    while tracker.running:
        tracker.program()
