#!/usr/bin/env python3
"""
Best Buy Canada - RTX 5080/5090 FE 库存监控
适用于 GitHub Actions，每5分钟运行一次
"""

import os
import json
import requests
from datetime import datetime
from pathlib import Path

PUSHOVER_USER_KEY  = os.environ.get("PUSHOVER_USER_KEY", "")
PUSHOVER_API_TOKEN = os.environ.get("PUSHOVER_API_TOKEN", "")

PRODUCTS = [
    {
        "name": "RTX 5080 FE",
        "url": "https://www.bestbuy.ca/en-ca/product/nvidia-geforce-rtx-5080-16gb-gddr7-video-card/18931347",
        "sku": "18931347",
    },
    {
        "name": "RTX 5090 FE",
        "url": "https://www.bestbuy.ca/en-ca/product/nvidia-geforce-rtx-5090-32gb-gddr7-video-card/18931348",
        "sku": "18931348",
    },
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-CA,en;q=0.9",
}

AVAILABILITY_API = (
    "https://www.bestbuy.ca/ecomm-api/availability/products"
    "?skus={sku}&accept=application/json&accept-language=en-CA"
)

STATE_FILE = "stock_state.json"


def load_state() -> dict:
    if Path(STATE_FILE).exists():
        with open(STATE_FILE) as f:
            return json.load(f)
    return {p["sku"]: False for p in PRODUCTS}


def save_state(state: dict):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)


def check_stock(sku: str) -> bool:
    try:
        resp = requests.get(
            AVAILABILITY_API.format(sku=sku),
            headers=HEADERS, timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        availabilities = data.get("availabilities", [])
        if not availabilities:
            return False
        item = availabilities[0]
        ship_ok   = item.get("shipping", {}).get("quantityRemaining", 0) > 0
        pickup_ok = item.get("pickup", {}).get("purchasable", False)
        return ship_ok or pickup_ok
    except Exception as e:
        print(f"  [API错误] {e}")
        return False


def send_pushover(title: str, message: str, url: str):
    r = requests.post(
        "https://api.pushover.net/1/messages.json",
        data={
            "token":     PUSHOVER_API_TOKEN,
            "user":      PUSHOVER_USER_KEY,
            "title":     title,
            "message":   message,
            "url":       url,
            "url_title": "立刻去 Best Buy 抢！",
            "priority":  1,
            "sound":     "siren",
        },
        timeout=10,
    )
    print(f"  Pushover: {'✅ 成功' if r.status_code == 200 else f'⚠️ {r.text}'}")


def main():
    print(f"=== 库存检查 {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')} ===")
    last_state = load_state()
    new_state  = {}

    for p in PRODUCTS:
        in_stock     = check_stock(p["sku"])
        was_in_stock = last_state.get(p["sku"], False)
        print(f"{p['name']}: {'🟢 有货' if in_stock else '🔴 无货'}")

        # 仅在状态从无货→有货时推送
        if in_stock and not was_in_stock:
            send_pushover(
                title=f"🚨 {p['name']} 有货了！",
                message=f"Best Buy Canada 现在可以购买 {p['name']}，快去抢！",
                url=p["url"],
            )
        new_state[p["sku"]] = in_stock

    save_state(new_state)
    print("=== 完成 ===")


if __name__ == "__main__":
    main()
