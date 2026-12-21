# gpu-monitor

Checks Best Buy Canada every 5 minutes for RTX 5080 and 5090 Founders Edition stock, and sends a phone alert through Pushover when one is available to buy.

## How it works

- A GitHub Actions cron job runs `bestbuy_monitor.py` every 5 minutes.
- For each SKU, the script calls Best Buy's availability API and checks online shipping and in-store pickup.
- When a product becomes available, it sends a high-priority Pushover notification with a link to the product page.

## Setup

1. Fork this repository.
2. Add `PUSHOVER_USER_KEY` and `PUSHOVER_API_TOKEN` as repository secrets (Settings > Secrets and variables > Actions).
3. Enable GitHub Actions. You can also start a run by hand from the Actions tab.

## Stack

Python · requests · GitHub Actions · Pushover
