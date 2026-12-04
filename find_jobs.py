import csv
from datetime import datetime
import xml.etree.ElementTree as ET
import requests

FEED_URL = "https://weworkremotely.com/remote-jobs.rss"
KEYWORDS = ("python", "data", "automation", "scraper", "assistant", "support")

resp = requests.get(FEED_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
resp.raise_for_status()

root = ET.fromstring(resp.text)
matches = []

for item in root.findall("./channel/item"):
    title = (item.findtext("title") or "").strip()
    link = (item.findtext("link") or "").strip()
    if any(k in title.lower() for k in KEYWORDS):
        matches.append([datetime.now().strftime("%Y-%m-%d %H:%M"), title, link])

with open("jobs.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["checked_at", "job_title", "url"])
    writer.writerows(matches)

print(f"Saved {len(matches)} matching jobs to jobs.csv")
