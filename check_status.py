from datetime import datetime
import requests

url = "https://httpbin.org/get"
resp = requests.get(url, timeout=10)
line = f"{datetime.now().isoformat()} | status={resp.status_code}\n"

with open("log.txt", "a", encoding="utf-8") as f:
    f.write(line)

print("Saved:", line.strip())
