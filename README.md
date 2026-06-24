# PriceHawk

Track prices on any website. Get alerts when they drop.

![PriceHawk](https://img.shields.io/badge/Status-Active-brightgreen) ![Python](https://img.shields.io/badge/Python-3.9+-blue) ![License](https://img.shields.io/badge/License-MIT-green)

## Features

- **Track any product** — works with Amazon, eBay, AliExpress, and any website
- **Auto-monitoring** — checks prices every 30 minutes
- **Price alerts** — get notified via email or Telegram when prices drop
- **Price history** — see trends with beautiful charts
- **100% local** — no API fees, no subscriptions, no tracking
- **Free hosting** — deploy on Railway or Render for free

## Quick Start

```bash
# Clone the repo
git clone https://github.com/yourusername/pricehawk.git
cd pricehawk

# Install dependencies
pip install -r requirements.txt

# Run
python app.py
```

Open http://localhost:3000

## How to Use

1. Find a product you want to track
2. Right-click the price → Inspect Element
3. Copy the CSS selector (e.g., `.price`, `.a-price-whole`)
4. Add the product in PriceHawk
5. Get alerts when prices drop!

## CSS Selector Cheat Sheet

| Site | Selector |
|------|----------|
| Amazon | `.a-price-whole` |
| eBay | `.x-price-primary span` |
| AliExpress | `.product-price-value` |
| Rozetka | `.product-prices__big` |
| Prom.ua | `.b-price` |

## Telegram Alerts

1. Create a bot via [@BotFather](https://t.me/BotFather)
2. Get your chat ID via [@userinfobot](https://t.me/userinfobot)
3. Add to `.env`:
```
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

## Deploy (Free)

### Railway
1. Push to GitHub
2. Go to [railway.app](https://railway.app)
3. New Project → Deploy from GitHub
4. Done!

### Render
1. Push to GitHub
2. Go to [render.com](https://render.com)
3. New Web Service → Connect GitHub
4. Build: `pip install -r requirements.txt`
5. Start: `python app.py`

## Tech Stack

- Python 3
- Flask
- BeautifulSoup4
- SQLite
- APScheduler

## License

MIT

## Contributing

Pull requests welcome! For major changes, open an issue first.
