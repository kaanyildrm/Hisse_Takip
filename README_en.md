# 📈 Is Yatirim Stock Tracker

A command-line automation tool that fetches live stock data from [Is Yatirim](https://www.isyatirim.com.tr), including current prices, company profiles, financial values, return figures, and index memberships.

---

## 🚀 Features

| # | Feature | Description |
|---|---------|-------------|
| 1 | **Current Price** | Live price, percentage change, and trading volume |
| 2 | **Company Profile** | Identity and background information for a company |
| 3 | **Current Values** | Up-to-date financial valuation metrics |
| 4 | **Return Figures** | Daily, weekly, monthly, and year-to-date returns |
| 5 | **Index Memberships** | Which stock market indices the company belongs to |
| 6 | **Multi-Stock Comparison** | Compare prices across multiple tickers at once |
| 7 | **CSV Export** | Save any query result to a timestamped `.csv` file |

---

## 🛠️ Installation

### Requirements

- Python 3.8+
- `requests`
- `beautifulsoup4`

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/isyatirim-stock-tracker.git
cd isyatirim-stock-tracker

# 2. Install dependencies
pip install requests beautifulsoup4

# 3. Run the program
python isyat.py
```

---

## 💻 Usage

When you run the program, the following menu is displayed:

```
Welcome to the Is Yatirim Stock Tracker.

Please select an option:

[1] - Current Price
[2] - Company Profile
[3] - Current Values
[4] - Return Figures
[5] - Index Memberships
[6] - Multi-Stock Price Comparison
[7] - Exit

Your choice:
```

### Example: Single Stock Price

```
Your choice: 1
Please enter the stock ticker (e.g. THYAO): THYAO

── THYAO Current Price ──
  Price               : 285.50
  Change (%)          : +1.20
  Change (TL)         : +3.40
  Volume (TL)         : 1,234,567,890
  Volume (Units)      : 4,321,000

Would you like to save the results as CSV? (Y/N):
```

### Example: Multi-Stock Comparison

```
Your choice: 6
Enter tickers separated by commas (e.g. THYAO, ASELS, SISE): THYAO, ASELS, SISE

────────────────────────────────────────────────────────────
  [THYAO]
    Price               : 285.50
    Change (%)          : +1.20
    ...
  [ASELS]
    Price               : 53.10
    ...
```

### CSV Export

After every query you will be asked if you want to save the results. Files are saved in the same folder as the script with auto-generated names, for example:

```
THYAO_price_20260417_143022.csv
multi_stock_prices_20260417_143055.csv
```

---

## 📁 Project Structure

```
isyatirim-stock-tracker/
│
├── isyat.py        # Main program
├── README.md       # This file
└── .gitignore      # Files excluded from version control
```

---

## ⚠️ Disclaimer

This project is intended for **educational and personal use only**. Data is sourced from [isyatirim.com.tr](https://www.isyatirim.com.tr). It is the user's responsibility to comply with the site's terms of service. This tool does not constitute financial or investment advice.

---

## 🤝 Contributing

1. Fork this repository
2. Create a new branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m "Add your feature"`
4. Push the branch: `git push origin feature/your-feature`
5. Open a **Pull Request**

---

