import os
import time
import requests
from bs4 import BeautifulSoup
import telegram

# === Load from Railway Variables ===
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")  # String, Railway stores vars as strings
URL = os.getenv("TARGET_URL", "https://agile-cliffs-23967.herokuapp.com/binance")

# === Telegram bot instance ===
bot = telegram.Bot(token=BOT_TOKEN)


def send_alert(symbol, net_vol):
    """Send alert message to Telegram."""
    text = f"🚨 {symbol} Net Volume: {net_vol}"
    try:
        bot.send_message(chat_id=CHAT_ID, text=text)
        print(f"[SENT] {text}")
    except Exception as e:
        print(f"[ERROR] Failed to send alert: {e}")


def check_signals():
    """Scrape page for signals and return matching alerts."""
    try:
        response = requests.get(URL, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        alerts = []
        rows = soup.find_all("tr")
        for row in rows:
            cells = row.find_all("td")
            if not cells:
                continue

            coin = cells[0].get_text(strip=True)
            color = (cells[0].get("style") or "").lower()

            if "yellow" in color or "red" in color:
                alerts.append(f"⚠️ Alert: {coin} has a {color} ping")

        return alerts

    except Exception as e:
        print(f"[ERROR] check_signals: {e}")
        return []


def main():
    """Main monitoring loop."""
    send_alert("BOT", "is working ✅")  # Startup test alert

    while True:
        signals = check_signals()
        if signals:
            for signal in signals:
                try:
                    bot.send_message(chat_id=CHAT_ID, text=signal)
                except Exception as e:
                    print(f"[ERROR] sending signal: {e}")
        time.sleep(60)  # Check every minute


if __name__ == "__main__":
    # Ensure required vars are set
    if not BOT_TOKEN or not CHAT_ID:
        print("[FATAL] BOT_TOKEN and CHAT_ID must be set in Railway Variables.")
        exit(1)
    main()
