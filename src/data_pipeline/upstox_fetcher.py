import requests
import csv
from datetime import datetime, timezone, timedelta
import time

BASE_URL = "https://service.upstox.com/chart/open/v3/candles"

params = {
    "instrumentKey": "NSE_EQ|INE062A01020",
    "interval": "I1",
    "limit": 1900
}

IST = timezone(timedelta(hours=5, minutes=30))

session = requests.Session()
now = datetime.now(IST)

# go back 1 day (safe anchor)
anchor_time = now - timedelta(days=1)

# align to market time
anchor_time = anchor_time.replace(hour=15, minute=0, second=0, microsecond=0)

start_timestamp = int(anchor_time.timestamp() * 1000)

# open csv once
with open("raw_stock.csv", "w", newline="") as f:
    writer = csv.writer(f)

    writer.writerow([
        "date",
        "time",
        "open",
        "high",
        "low",
        "close",
        "volume"
    ])

    while True:

        params["from"] = start_timestamp

        print("\nFetching from:", start_timestamp)

        ist_time = datetime.fromtimestamp(
            start_timestamp / 1000, tz=timezone.utc
        ).astimezone(IST)

        print("IST Time:", ist_time.strftime("%d-%m-%Y %H:%M:%S"))

        # retry logic
        while True:
            try:
                r = session.get(BASE_URL, params=params, timeout=20)
                r.raise_for_status()
                data = r.json()
                break
            except requests.exceptions.RequestException as e:
                print("Network error:", e)
                print("Retrying in 5 seconds...")
                time.sleep(5)

        candles = data.get("data", {}).get("candles", [])

        print("Candles received:", len(candles))

        if not candles:
            print("No more data found. Stopping.")
            break

        for c in reversed(candles):
            ts, open_, high, low, close, volume, _ = c

            dt = datetime.fromtimestamp(
                ts / 1000, tz=timezone.utc
            ).astimezone(IST)

            writer.writerow([
                dt.strftime("%d-%m-%Y"),
                dt.strftime("%H:%M"),
                open_,
                high,
                low,
                close,
                volume
            ])

        prev_ts = data["data"]["meta"].get("prevTimestamp")

        if not prev_ts:
            print("No prevTimestamp available. Finished.")
            break

        start_timestamp = prev_ts

        # small delay to avoid hammering API
        time.sleep(2)

print("\nScraping finished. Data saved to raw_stock.csv")