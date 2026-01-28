import requests
import pandas as pd
import time
from datetime import datetime

# ====== SETTINGS ======
ALPHA_VANTAGE_API_KEY = "MCHOM7FKNFXPJTEE"
BOT_TOKEN = "8443614197:AAFF5awBt6UX3ZAcxsosWuDkVUUq8GOmuRg"
CHAT_ID = "6814152338"

SYMBOL = "XAUUSD"
INTERVAL = "15min"

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": CHAT_ID,
        "text": message
    }
    requests.post(url, data=data)

def get_gold_data():
    url = (
        "https://www.alphavantage.co/query?"
        f"function=FX_INTRADAY&from_symbol=XAU&to_symbol=USD"
        f"&interval={INTERVAL}&apikey={ALPHA_VANTAGE_API_KEY}"
    )
    r = requests.get(url).json()
    if f"Time Series FX ({INTERVAL})" not in r:
        return None

    df = pd.DataFrame(r[f"Time Series FX ({INTERVAL})"]).T.astype(float)
    df.columns = ["open", "high", "low", "close"]
    return df

def analyze():
    df = get_gold_data()
    if df is None or len(df) < 200:
        return None

    df["ema200"] = df["close"].ewm(span=200).mean()
    last = df.iloc[-1]

    if last["close"] > last["ema200"]:
        return "BUY", last["close"]
    elif last["close"] < last["ema200"]:
        return "SELL", last["close"]

    return None

while True:
    try:
        result = analyze()
        if result:
            side, price = result
            msg = f"""
🟡 GOLD XAUUSD
⏱️ 15 MIN

📢 SIGNAL: {side}
💰 PRICE: {price:.2f}
🕒 {datetime.utcnow().strftime('%H:%M UTC')}
"""
            send_telegram(msg)

        time.sleep(900)  # كل 15 دقيقة
    except Exception as e:
        print(e)
        time.sleep(60)
