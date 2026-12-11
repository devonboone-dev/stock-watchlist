"""
Stock Watchlist App
===================
A full-stack Flask app that lets users track stocks
with live price data from the Finnhub API.

Storage: uses PostgreSQL when the DATABASE_URL environment variable is set
(e.g. on Render), and falls back to a local SQLite file otherwise.
"""

from flask import Flask, request, jsonify, send_from_directory
import sqlite3
import os
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILENAME = os.path.join(BASE_DIR, "watchlist.db")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")
FINNHUB_BASE = "https://finnhub.io/api/v1"
DATABASE_URL = os.getenv("DATABASE_URL")
USE_POSTGRES = bool(DATABASE_URL)

if USE_POSTGRES:
    import psycopg
    from psycopg.rows import dict_row
    IntegrityError = psycopg.IntegrityError
else:
    IntegrityError = sqlite3.IntegrityError


# ── DB SETUP ──────────────────────────────────────────────────────────────────

def get_connection():
    if USE_POSTGRES:
        return psycopg.connect(DATABASE_URL, row_factory=dict_row)
    conn = sqlite3.connect(DB_FILENAME)
    conn.row_factory = sqlite3.Row
    return conn


def run_query(sql, params=(), fetch=None):
    """
    Run one SQL statement and commit.
    Write queries with ? placeholders; they are converted for PostgreSQL.
    fetch: None, "one", or "all". Rows come back as dicts.
    """
    if USE_POSTGRES:
        sql = sql.replace("?", "%s")
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        if fetch == "one":
            row = cur.fetchone()
            result = dict(row) if row else None
        elif fetch == "all":
            result = [dict(r) for r in cur.fetchall()]
        else:
            result = None
        conn.commit()
        return result
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    id_col = "SERIAL PRIMARY KEY" if USE_POSTGRES else "INTEGER PRIMARY KEY AUTOINCREMENT"
    run_query(f"""
        CREATE TABLE IF NOT EXISTS watchlist (
            id          {id_col},
            symbol      TEXT    NOT NULL UNIQUE,
            name        TEXT    NOT NULL,
            added_at    TEXT    NOT NULL
        )
    """)
    run_query(f"""
        CREATE TABLE IF NOT EXISTS alerts (
            id           {id_col},
            symbol       TEXT    NOT NULL,
            target_price REAL    NOT NULL,
            direction    TEXT    NOT NULL,
            created_at   TEXT    NOT NULL,
            triggered    INTEGER NOT NULL DEFAULT 0
        )
    """)


# Create tables at import time so this also works under gunicorn,
# which never runs the __main__ block below.
init_db()


# ── SERVE FRONTEND ────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory(os.path.join(BASE_DIR, "static"), "index.html")


# ── FINNHUB HELPERS ───────────────────────────────────────────────────────────

def get_quote(symbol):
    """Fetch live quote from Finnhub."""
    try:
        res = requests.get(
            f"{FINNHUB_BASE}/quote",
            params={"symbol": symbol, "token": FINNHUB_API_KEY},
            timeout=5
        )
        data = res.json()
        if data.get("c", 0) == 0:
            return None
        return {
            "price":   round(data["c"], 2),
            "change":  round(data["d"], 2),
            "pct":     round(data["dp"], 2),
            "high":    round(data["h"], 2),
            "low":     round(data["l"], 2),
            "open":    round(data["o"], 2),
            "prev":    round(data["pc"], 2),
        }
    except Exception:
        return None


def search_symbol(query):
    """Search for stock symbols via Finnhub."""
    try:
        res = requests.get(
            f"{FINNHUB_BASE}/search",
            params={"q": query, "token": FINNHUB_API_KEY},
            timeout=5
        )
        results = res.json().get("result", [])
        return [
            {"symbol": r["symbol"], "name": r["description"]}
            for r in results[:6]
            if r.get("type") == "Common Stock"
        ]
    except Exception:
        return []


# ── WATCHLIST API ─────────────────────────────────────────────────────────────

@app.route("/api/watchlist", methods=["GET"])
def get_watchlist():
    stocks = run_query("SELECT * FROM watchlist ORDER BY added_at DESC", fetch="all")

    results = []
    for stock in stocks:
        quote = get_quote(stock["symbol"])
        results.append({**stock, "quote": quote})

    return jsonify(results)


@app.route("/api/watchlist", methods=["POST"])
def add_stock():
    data = request.get_json()
    symbol = data.get("symbol", "").upper().strip()
    name   = data.get("name", symbol).strip()

    if not symbol:
        return jsonify({"error": "Symbol is required"}), 400

    # Validate symbol exists
    quote = get_quote(symbol)
    if not quote:
        return jsonify({"error": f"Could not find stock: {symbol}"}), 404

    try:
        run_query(
            "INSERT INTO watchlist (symbol, name, added_at) VALUES (?, ?, ?)",
            (symbol, name, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        return jsonify({"message": f"{symbol} added to watchlist", "quote": quote}), 201
    except IntegrityError:
        return jsonify({"error": f"{symbol} is already in your watchlist"}), 409


@app.route("/api/watchlist/<symbol>", methods=["DELETE"])
def remove_stock(symbol):
    symbol = symbol.upper()
    row = run_query("SELECT id FROM watchlist WHERE symbol=?", (symbol,), fetch="one")
    if not row:
        return jsonify({"error": "Stock not found"}), 404
    run_query("DELETE FROM watchlist WHERE symbol=?", (symbol,))
    run_query("DELETE FROM alerts WHERE symbol=?", (symbol,))
    return jsonify({"message": f"{symbol} removed"})


@app.route("/api/quote/<symbol>", methods=["GET"])
def get_stock_quote(symbol):
    quote = get_quote(symbol.upper())
    if not quote:
        return jsonify({"error": "Could not fetch quote"}), 404
    return jsonify(quote)


@app.route("/api/search", methods=["GET"])
def search():
    query = request.args.get("q", "")
    if not query:
        return jsonify([])
    return jsonify(search_symbol(query))


# ── ALERTS API ────────────────────────────────────────────────────────────────

@app.route("/api/alerts", methods=["GET"])
def get_alerts():
    alerts = run_query("SELECT * FROM alerts ORDER BY created_at DESC", fetch="all")
    return jsonify(alerts)


@app.route("/api/alerts", methods=["POST"])
def add_alert():
    data = request.get_json()
    symbol       = data.get("symbol", "").upper()
    target_price = float(data.get("target_price", 0))
    direction    = data.get("direction", "above")  # above or below

    if not symbol or target_price <= 0:
        return jsonify({"error": "Invalid alert data"}), 400
    if direction not in ("above", "below"):
        return jsonify({"error": "Direction must be above or below"}), 400

    run_query(
        "INSERT INTO alerts (symbol, target_price, direction, created_at) VALUES (?,?,?,?)",
        (symbol, target_price, direction, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    return jsonify({"message": f"Alert set for {symbol}"}), 201


@app.route("/api/alerts/<int:alert_id>", methods=["DELETE"])
def delete_alert(alert_id):
    run_query("DELETE FROM alerts WHERE id=?", (alert_id,))
    return jsonify({"message": "Alert deleted"})


@app.route("/api/alerts/check", methods=["GET"])
def check_alerts():
    """Check which alerts have been triggered by current prices."""
    alerts = run_query("SELECT * FROM alerts WHERE triggered=0", fetch="all")

    triggered = []
    for alert in alerts:
        quote = get_quote(alert["symbol"])
        if not quote:
            continue
        price = quote["price"]
        hit = (
            (alert["direction"] == "above" and price >= alert["target_price"]) or
            (alert["direction"] == "below" and price <= alert["target_price"])
        )
        if hit:
            run_query("UPDATE alerts SET triggered=1 WHERE id=?", (alert["id"],))
            triggered.append({**alert, "current_price": price})

    return jsonify(triggered)


# ── MAIN ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 40)
    print("  Stock Watchlist App")
    print(f"  Database: {'PostgreSQL' if USE_POSTGRES else 'SQLite (' + DB_FILENAME + ')'}")
    print("  Open: http://127.0.0.1:8080")
    print("=" * 40)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)), debug=False)
