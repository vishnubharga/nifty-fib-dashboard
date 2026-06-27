import streamlit as st
from kiteconnect import KiteConnect
import pandas as pd
from datetime import datetime, timedelta
import requests
import time

# ======================
# CONFIG (ADD YOUR KEYS)
# ======================


# 2. API SETUP (REPLACE OLD HARD-CODED KEYS HERE)
API_KEY = st.secrets["API_KEY"]
ACCESS_TOKEN = st.secrets["ACCESS_TOKEN"]

kite = KiteConnect(api_key=API_KEY)
kite.set_access_token(ACCESS_TOKEN)

# 3. YOUR FUNCTIONS START HERE
def get_atm():
    ...

def fib():
    ...

# 4. MAIN LOGIC
def run():
    ...


BOT_TOKEN = "8915783338:AAEnhQtsWe3-ulvSG_w38Y5RbmmapLtzcWI"
CHAT_ID = "899699527"

# ======================
# TELEGRAM
# ======================
def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, data={"chat_id": CHAT_ID, "text": msg}, timeout=10)
    except Exception as e:
        print("Telegram error:", e)

# ======================
# FIB LEVELS
# ======================
def fib(high, low):
    diff = high - low
    return {
        "236": high - diff * 0.236,
        "382": high - diff * 0.382,
        "50": high - diff * 0.5,
        "618": high - diff * 0.618,
    }

# ======================
# ATM
# ======================
def get_atm():
    ltp = kite.ltp("NSE:NIFTY 50")["NSE:NIFTY 50"]["last_price"]
    return round(ltp / 50) * 50

# ======================
# ONLY 5 STRIKES (ATM ±2)
# ======================
def get_strikes(atm):
    return [atm + i * 50 for i in range(-2, 3)]

# ======================
# MAIN LOOP
# ======================
last_signal = {}

def run():
    try:
        nfo = kite.instruments("NFO")
    except Exception as e:
        print("Instrument error:", e)
        return

    atm = get_atm()
    strikes = set(get_strikes(atm))

    options = [
        i for i in nfo
        if i.get("segment") == "NFO-OPT"
        and i.get("name") == "NIFTY"
        and i.get("strike") in strikes
    ]

    for opt in options:
        try:
            symbol = opt["tradingsymbol"]

            hist = kite.historical_data(
                opt["instrument_token"],
                datetime.now().date() - timedelta(days=5),
                datetime.now().date(),
                "day"
            )

            if not hist:
                continue

            day = hist[-1]
            levels = fib(day["high"], day["low"])

            ltp = kite.ltp(f"NFO:{symbol}")[f"NFO:{symbol}"]["last_price"]

            signal = "NO TRADE"

            if ltp > levels["618"]:
                signal = "BUY"
            elif ltp < levels["382"]:
                signal = "SELL"

            if last_signal.get(symbol) == signal:
                continue

            last_signal[symbol] = signal

            if signal != "NO TRADE":
                msg = f"""
📊 NIFTY WRITER SIGNAL

Strike: {opt['strike']}
Type: {opt['instrument_type']}
Expiry: {opt['expiry']}

LTP: {ltp}
High: {day['high']}
Low: {day['low']}
Close: {day['close']}

Sell Below C30: {levels['618']}
Buy Above C30: {levels['382']}

🚨 SIGNAL: {signal}
"""
                send(msg)
                print(msg)

        except Exception as e:
            print("Error:", opt.get("tradingsymbol"), e)

    print("Cycle complete")

# ======================
# LOOP (15 MIN)
# ======================
while True:
    run()
    time.sleep(900)
