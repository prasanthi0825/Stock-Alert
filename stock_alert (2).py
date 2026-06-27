import os
import requests
import time
import smtplib
from email.mime.text import MIMEText
import sys
import signal

# === CONFIGURATION ===
STOCK_SYMBOL = "AAPL"  # Example: Apple stock
PRICE_THRESHOLD = 200  # Change to your desired notification price
CHECK_INTERVAL = 60    # Check interval in seconds

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "loukyasatyamanikanta@gmail.com")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "sekw bcho qylr vafy")  # Use App Password if Gmail blocks login
TO_EMAIL = os.getenv("TO_EMAIL", "prasanthichellaboyina@gmail.com")

ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "68OM1G6E88X7L7P4")

notification_sent = False

def signal_handler(sig, frame):
    print("\nExiting stock alert script gracefully...")
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)

def get_stock_price(symbol):
    url = f"https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol={symbol}&interval=1min&apikey={ALPHA_VANTAGE_API_KEY}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if "Time Series (1min)" in data:
            latest_time = next(iter(data["Time Series (1min)"]))
            price_str = data["Time Series (1min)"][latest_time]["1. open"]
            return float(price_str)
        else:
            print("API Error or limit reached:", data.get("Note") or data.get("Error Message") or data)
            return None
    except requests.exceptions.RequestException as e:
        print("Request error:", e)
        return None

def send_email(subject, body):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = TO_EMAIL

    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
            print("✅ Email sent successfully!")
    except Exception as e:
        print("❌ Failed to send email:", e)

def main():
    global notification_sent
    print(f"📈 Monitoring {STOCK_SYMBOL}... Threshold: ${PRICE_THRESHOLD}")
    print("Press Ctrl+C to exit.\n")

    while True:
        price = get_stock_price(STOCK_SYMBOL)
        if price is not None:
            print(f"[{time.ctime()}] {STOCK_SYMBOL} Price: ${price}")
            if price > PRICE_THRESHOLD:
                if not notification_sent:
                    send_email(
                        subject=f"📢 Stock Alert: {STOCK_SYMBOL}",
                        body=f"The current price of {STOCK_SYMBOL} is ${price}, which is above your threshold of ${PRICE_THRESHOLD}."
                    )
                    notification_sent = True
                else:
                    print("🔁 Notification already sent.")
            else:
                if notification_sent:
                    print("🔽 Price fell below threshold. Resetting alert.")
                notification_sent = False
        else:
            print("⚠️ Failed to get price. Retrying...")
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
