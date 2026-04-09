# 📈 Stock Watchlist App

A full-stack web application that lets you track stocks with live market data, real-time price updates, and a price alert system — built with Python, Flask, SQLite, and vanilla JavaScript.

![Stock Watchlist App](https://img.shields.io/badge/Python-3.x-blue) ![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey) ![SQLite](https://img.shields.io/badge/Database-SQLite-orange) ![Finnhub](https://img.shields.io/badge/API-Finnhub-green)

---

## 🖥️ Features

- **Live Stock Quotes** — Real-time price data powered by the Finnhub financial API
- **Search Stocks** — Search by symbol or company name (e.g. AAPL, Tesla)
- **Watchlist Management** — Add and remove stocks from your personal watchlist
- **Live Ticker Tape** — Scrolling ticker showing all watched stocks and their movement
- **Portfolio Summary** — At-a-glance view of gainers, losers, best and worst performers
- **Price Alerts** — Set above/below price targets and get notified when triggered
- **Auto Refresh** — Prices update automatically every 30 seconds
- **Persistent Storage** — Watchlist and alerts saved to SQLite database across sessions

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Live Data | Finnhub Financial API |
| Security | python-dotenv (.env) |
| Version Control | Git, GitHub |

---

## 📁 Project Structure

```
stock-watchlist/
├── app.py               # Flask REST API backend (10 endpoints)
├── watchlist.db         # SQLite database (auto-generated)
├── .env                 # API key (not committed to GitHub)
├── .gitignore           # Excludes .env and database
├── README.md
└── static/
    └── index.html       # Single-page frontend
```

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/devonboone-dev/stock-watchlist.git
cd stock-watchlist
```

### 2. Install Dependencies

```bash
pip3 install flask requests python-dotenv
```

### 3. Get a Free Finnhub API Key

1. Go to [https://finnhub.io](https://finnhub.io)
2. Click **Get free API key**
3. Sign up with your email — no credit card required
4. Copy your API key from the dashboard

### 4. Create Your .env File

```bash
echo "FINNHUB_API_KEY=your_api_key_here" > .env
```

### 5. Run the App

```bash
python3 app.py
```

### 6. Open in Browser

```
http://127.0.0.1:8080
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/watchlist` | Get all watched stocks with live quotes |
| POST | `/api/watchlist` | Add a stock to the watchlist |
| DELETE | `/api/watchlist/<symbol>` | Remove a stock from the watchlist |
| GET | `/api/quote/<symbol>` | Get a live quote for a single stock |
| GET | `/api/search?q=<query>` | Search for stocks by symbol or name |
| GET | `/api/alerts` | Get all price alerts |
| POST | `/api/alerts` | Create a new price alert |
| DELETE | `/api/alerts/<id>` | Delete a price alert |
| GET | `/api/alerts/check` | Check if any alerts have been triggered |

---

## 🔒 Security

- API keys are stored in a `.env` file and never committed to GitHub
- `.gitignore` excludes `.env`, `watchlist.db`, and `__pycache__`

---

## 👨‍💻 Author

**Devon Boone**
- GitHub: [@devonboone-dev](https://github.com/devonboone-dev)
- LinkedIn: [linkedin.com/in/devon-boone-22415b107](https://www.linkedin.com/in/devon-boone-22415b107/)
