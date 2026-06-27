from kiteconnect import KiteConnect
import datetime
import requests
import pandas as pd
import time

# ======================
# ZERODHA SETUP
# ======================
API_KEY = "26zz3lhnxqlq6w17"
ACCESS_TOKEN = "HH9ll0SZK7XA4f1I05YlLrPLL1XTDP0I"

kite = KiteConnect(api_key=API_KEY)
kite.set_access_token(ACCESS_TOKEN)

# ======================
# TELEGRAM SETUP
# ======================
BOT_TOKEN = "8915783338:AAEnhQtsWe3-ulvSG_w38Y5RbmmapLtzcWI"
CHAT_ID = "899699527"

def send(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": msg})

# ======================
# FIB FUNCTION
# ======================
def fib(high, low):
    diff = high - low
    return {
        "fib_382": high - diff * 0.382,
        "fib_50": high - diff * 0.5,
        "fib_618": high - diff * 0.618
    }

# ======================
# PREVIOUS DAY DATA
# ======================
def get_prev_day():
    data = kite.historical_data(
        instrument_token=256265,   # NIFTY 50
        from_date=datetime.date.today() - datetime.timedelta(days=10),
        to_date=datetime.date.today(),
        interval="day"
    )
    df = pd.DataFrame(data)
    return df.iloc[-1]

# ======================
# 30 MIN CANDLE DATA (CONFIRMATION)
# ======================
def get_30min_candle():
    data = kite.historical_data(
        instrument_token=256265,
        from_date=datetime.date.today() - datetime.timedelta(days=2),
        to_date=datetime.date.today(),
        interval="30minute"
    )
    df = pd.DataFrame(data)
    return df.iloc[-1]   # latest completed 30min candle

# ======================
# LTP
# ======================
def get_ltp():
    return kite.ltp("NSE:NIFTY 50")["NSE:NIFTY 50"]["last_price"]

# ======================
# MAIN LOGIC
# ======================
def run():

    # ===== Previous Day Fib =====
    prev = get_prev_day()
    prev_high = prev["high"]
    prev_low = prev["low"]

    levels = fib(prev_high, prev_low)

    # ===== Live Data =====
    ltp = get_ltp()

    # ===== 30min Confirmation Candle =====
    candle = get_30min_candle()
    candle_close = candle["close"]

    # ======================
    # SIMPLE RULES
    # ======================
    signal = "NO TRADE"

    # BUY condition
    if ltp > levels["fib_618"] and candle_close > levels["fib_618"]:
        signal = "BUY"

    # SELL condition
    elif ltp < levels["fib_382"] and candle_close < levels["fib_382"]:
        signal = "SELL"

    # ======================
    # TELEGRAM MESSAGE
    # ======================
    msg = f"""
📊 NIFTY FIB STRATEGY

Prev High: {round(prev_high,2)}
Prev Low: {round(prev_low,2)}

LTP: {round(ltp,2)}
30min Close: {round(candle_close,2)}

Fib 0.382: {round(levels['fib_382'],2)}
Fib 0.618: {round(levels['fib_618'],2)}

RULE:
BUY  → Above 0.618 + 30min close confirmation
SELL → Below 0.382 + 30min close confirmation

📌 SIGNAL: {signal}
"""

    send(msg)
    print(msg)

# ======================
# RUN EVERY 30 MIN
# ======================
while True:
    run()
    time.sleep(1800)