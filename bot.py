import requests
import pandas as pd
import time
import telegram
from datetime import datetime

# ====== SETTINGS ======
ALPHA_VANTAGE_API_KEY = "MCHOM7FKNFXPJTEE"  # ضع مفتاحك هنا
BOT_TOKEN = "8443614197:AAFF5awBt6UX3ZAcxsosWuDkVUUq8GOmuRg"             # ضع توكن بوت تيليجرام هنا
CHAT_ID = "6814152338"                 # ضع رقم الشات هنا

SYMBOL = "XAUUSD"
INTERVAL = "15min"

bot = telegram.Bot(token=BOT_TOKEN)

def get_gold_data():
    url = (
        "https://www.alphavantage.co/query?"
        f"function=FX_INTRADAY&from_symbol=XAU&to_symbol=USD"
        f"&interval={INTERVAL}&apikey={ALPHA_VANTAGE_API_KEY}"
    )
    r = requests.get(url).json()
    data = r[f"Time Series FX ({INTERVAL})"]
    df = pd.DataFrame(data).T.astype(float)
    df.columns = ["open", "high", "low", "close"]
    return df

def analyze():
    df = get_gold_data()

    df["ema200"] = df["close"].ewm(span=200).mean()
    df["rsi"] = 100 - (100 / (1 + df["close"].diff().clip(lower=0).rolling(14).mean() /
                               df["close"].diff().clip(upper=0).abs().rolling(14).mean()))

    last = df.iloc[-1]
    price = last["close"]

    if price > last["ema200"] and last["rsi"] > 55:
        return "BUY", price
    elif price < last["ema200"] and last["rsi"] < 45:
        return "SELL", price
    return None

def send_signal(signal, price):
    msg = f"""
🟡 GOLD XAUUSD
⏱️ 15 MIN

📢 SIGNAL: {signal}
💰 PRICE: {price:.2f}

🕒 {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}
"""
    bot.send_message(chat_id=CHAT_ID, text=msg)

while True:
    try:
        result = analyze()
        if result:
            side, price = result
            send_signal(side, price)
        time.sleep(900)  # كل 15 دقيقة
    except Exception as e:
        print(e)
        time.sleep(60)
