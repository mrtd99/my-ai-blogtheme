import json
import os
import requests

KEY = os.environ["TWELVE_KEY"]
TG_TOKEN = os.environ["TG_TOKEN"]
TG_CHAT = os.environ["TG_CHAT"]


def send(text):
    requests.post(
        f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
        data={"chat_id": TG_CHAT, "text": text},
        timeout=20,
    )


with open("levels.json") as f:
    data = json.load(f)

active = [a for a in data["alerts"] if a.get("active", True)]
symbols = sorted({a["symbol"] for a in active})

prices = {}
for s in symbols:
    try:
        r = requests.get(
            "https://api.twelvedata.com/price",
            params={"symbol": s, "apikey": KEY},
            timeout=20,
        ).json()
        if "price" in r:
            prices[s] = float(r["price"])
        else:
            print(s, "error:", r)
    except Exception as e:
        print(s, "failed:", e)

changed = False
for a in active:
    p = prices.get(a["symbol"])
    if p is None:
        continue
    hit = p >= a["level"] if a["direction"] == "above" else p <= a["level"]
    if hit:
        word = "فوق" if a["direction"] == "above" else "تحت"
        send(f"🔔 {a['symbol']} وصل {p}\nالتنبيه: {word} {a['level']}")
        a["active"] = False
        changed = True

if changed:
    with open("levels.json", "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
      
