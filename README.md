# 📈 Stock Watchlist App

A full-stack web application that lets you track stocks with live market data, real-time price updates, and a price alert system — built with Python, Flask, PostgreSQL/SQLite, and vanilla JavaScript.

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
- **Persistent Storage** — Watchlist and alerts saved to PostgreSQL in production, with SQLite for local development

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | PostgreSQL (production), SQLite (local) |
| Frontend | HTML, CSS, JavaScript |
| Live Data | Finnhub Financial API |
| Security | python-dotenv (.env) |
| Deployment | Render, Gunicorn |
| Version Control | Git, GitHub |

---

## 📁 Project Structure

```
stock-watchlist/
├── app.py               # Flask REST API backend (9 endpoints)
├── requirements.txt     # Python dependencies
├── watchlist.db         # Local SQLite database (auto-generated, not committed)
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
pip3 install -r requirements.txt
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

With no `DATABASE_URL` set, the app stores data in a local `watchlist.db` SQLite file.

---

## ☁️ Deploying to Render

Render's free web services have no persistent disk, so a SQLite file is wiped on every redeploy or restart. In production the app uses PostgreSQL instead: when the `DATABASE_URL` environment variable is set, it connects to Postgres and creates its tables automatically.

1. Create a PostgreSQL database (Render Postgres, or a free external provider such as Neon or Supabase) and copy its connection URL.
2. In the Render web service, set these environment variables:
   - `FINNHUB_API_KEY` — your Finnhub key
   - `DATABASE_URL` — the Postgres connection URL (use Render's **Internal Database URL** if the database is on Render)
3. Set the commands:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `gunicorn app:app`

Render supplies the port through the `PORT` variable, which Gunicorn picks up automatically.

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
- The database connection URL is read from the `DATABASE_URL` environment variable, never hard-coded

---

## 👨‍💻 Author

**Devon Boone**
- GitHub: [@devonboone-dev](https://github.com/devonboone-dev)
- LinkedIn: [linkedin.com/in/devon-boone-22415b107](https://www.linkedin.com/in/devon-boone-22415b107/)
