from kiteconnect import KiteConnect
import pandas as pd
import datetime

# ======================
# API SETUP
# ======================
API_KEY = "26zz3lhnxqlq6w17"
ACCESS_TOKEN = "HH9ll0SZK7XA4f1I05YlLrPLL1XTDP0I"

kite = KiteConnect(api_key=API_KEY)
kite.set_access_token(ACCESS_TOKEN)

nfo = kite.instruments("NFO")

# ======================
# PREVIOUS DAY DATA
# ======================
def get_prev_day():
    data = kite.historical_data(
        instrument_token=256265,
        from_date=datetime.date.today() - datetime.timedelta(days=10),
        to_date=datetime.date.today(),
        interval="day"
    )

    df = pd.DataFrame(data)
    return df.iloc[-1]  # previous completed day

# ======================
# FIB FUNCTION
# ======================
def fib(high, low):
    diff = high - low
    return {
        "fib_236": high - diff * 0.236,
        "fib_382": high - diff * 0.382,
        "fib_50": high - diff * 0.5,
        "fib_618": high - diff * 0.618,
    }

# ======================
# ATM STRIKE
# ======================
def get_atm():
    ltp = kite.ltp("NSE:NIFTY 50")["NSE:NIFTY 50"]["last_price"]
    return round(ltp / 50) * 50

# ======================
# OPTION STRIKES
# ======================
def get_options(atm):
    strikes = [atm + i * 50 for i in range(-3, 4)]

    opts = []
    for ins in nfo:
        if ins["name"] == "NIFTY" and ins["segment"] == "NFO-OPT":
            if ins["strike"] in strikes:
                opts.append(ins)

    return opts

# ======================
# MAIN
# ======================
prev = get_prev_day()

data_date = prev["date"].date()
prev_high = prev["high"]
prev_low = prev["low"]
prev_close = prev["close"]

fib_levels = fib(prev_high, prev_low)

print("DATA DATE:", data_date)
print("FIB LEVELS:", fib_levels)

atm = get_atm()
options = get_options(atm)

result = []

# ======================
# LOOP OPTIONS
# ======================
for opt in options:
    try:
        # Previous day candle of this option
        hist = kite.historical_data(
            instrument_token=opt["instrument_token"],
            from_date=datetime.date.today() - datetime.timedelta(days=10),
            to_date=datetime.date.today(),
            interval="day"
        )

        if len(hist) == 0:
            continue

        option_day = hist[-1]

        high = option_day["high"]
        low = option_day["low"]
        close = option_day["close"]
        option_date = option_day["date"].date()

        # Fibonacci for THIS OPTION
        fib_levels = fib(high, low)

        # Current LTP
        ltp = kite.ltp(f"NFO:{opt['tradingsymbol']}")[f"NFO:{opt['tradingsymbol']}"]["last_price"]

        signal = "NO TRADE"

        # Example signals
        if ltp > fib_levels["fib_618"]:
            signal = "BUY"

        elif ltp < fib_levels["fib_382"]:
            signal = "SELL"

        result.append({
    "option_date": option_date,
    "run_time": datetime.datetime.now(),
    "strike": opt["strike"],
    "type": opt["instrument_type"],
    "expiry": opt["expiry"],

    "ltp": round(ltp, 2),
    "high": round(high, 2),
    "low": round(low, 2),
    "close": round(close, 2),

    "fib_236": round(fib_levels["fib_236"], 2),
    "fib_382": round(fib_levels["fib_382"], 2),
    "fib_50": round(fib_levels["fib_50"], 2),
    "fib_618": round(fib_levels["fib_618"], 2),

    "signal": signal
})

    except Exception as e:
        print(opt["tradingsymbol"], e)
# ======================
# SAVE TO EXCEL
# ======================
df = pd.DataFrame(result)

num_cols = ["ltp","high","low","close","fib_236","fib_382","fib_50","fib_618"]
df[num_cols] = df[num_cols].round(2)

df.to_excel("nifty_options_prevday_fib.xlsx", index=False)

print("DONE - EXCEL GENERATED")
print(df)