import requests
from bs4 import BeautifulSoup
import time
import telegram

# === Telegram setup ===
BOT_TOKEN = "7528897652:AAGw8BftsuSQ5o_uhQbwEfbCDti0b5U-6cw"
CHAT_ID = 5634337283  # numeric, no @

bot = telegram.Bot(token=BOT_TOKEN)
URL = "https://agile-cliffs-23967.herokuapp.com/binance"

def send_alert(symbol, net_vol):
    text = f"🚨 {symbol} Net Volume: {net_vol}"
    requests.get(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        params={"chat_id": CHAT_ID, "text": text}
    )

def check_signals():
    try:
        response = requests.get(URL)
        soup = BeautifulSoup(response.text, 'html.parser')

        alerts = []
        rows = soup.find_all("tr")
        for row in rows:
            cells = row.find_all("td")
            if len(cells) < 3:  # make sure there are enough columns
                continue

            coin = cells[0].get_text(strip=True)
            color = cells[0].get('style') or ""
            ping_count = cells[1].get_text(strip=True)
            net_vol_text = cells[2].get_text(strip=True).replace("%", "")
            try:
                net_vol = float(net_vol_text)
            except ValueError:
                net_vol = 0.0

            if "yellow" in color.lower() or "red" in color.lower():
                ping_emoji = "⚠️" if "yellow" in color.lower() else "🚨"
                alerts.append(
                    f"{ping_emoji} {coin} ping\n"
                    f"Pings: {ping_count}\n"
                    f"Net Vol: {net_vol:.2f}%"
                )

        return alerts

    except Exception as e:
        print(f"Error checking signals: {e}")
        return []

def main():
    while True:
        signals = check_signals()
        if signals:
            for signal in signals:
                bot.send_message(chat_id=CHAT_ID, text=signal)
        time.sleep(60)  # Check every minute

if __name__ == "__main__":
    send_alert("BOT", "is now working ✅")
    main()
