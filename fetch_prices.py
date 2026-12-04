import csv
from datetime import datetime
import requests

url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin,ethereum&vs_currencies=usd"
data = requests.get(url, timeout=10).json()

row = [
    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    data["bitcoin"]["usd"],
    data["ethereum"]["usd"],
]

with open("prices.csv", "a", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(row)

print("Logged:", row)
