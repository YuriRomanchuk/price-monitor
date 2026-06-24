import requests
from bs4 import BeautifulSoup
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASS, ALERT_EMAIL
import smtplib
from email.mime.text import MIMEText
import re
import time
import random

USER_AGENTS = [
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]

SITE_SELECTORS = {
    "amazon": [".a-price-whole", ".a-price .a-offscreen", "#priceblock_ourprice"],
    "ebay": [".x-price-primary span", ".prc"],
    "aliexpress": [".product-price-value", ".uniform-banner-box-price"],
    "rozetka": [".product-prices__big", "meta[itemprop='price']"],
    "prom.ua": [".b-price", "[itemprop='price']"],
}


def detect_site(url):
    url_lower = url.lower()
    if "amazon" in url_lower:
        return "amazon"
    elif "ebay" in url_lower:
        return "ebay"
    elif "aliexpress" in url_lower:
        return "aliexpress"
    elif "rozetka" in url_lower:
        return "rozetka"
    elif "prom.ua" in url_lower:
        return "prom"
    return None


def scrape_price(url, css_selector=None):
    selectors_to_try = []
    if css_selector:
        selectors_to_try.append(css_selector)

    site = detect_site(url)
    if site and site in SITE_SELECTORS:
        selectors_to_try.extend(SITE_SELECTORS[site])

    if not selectors_to_try:
        selectors_to_try = [".price", ".price_color", "[itemprop='price']", "meta[property='og:price:amount']"]

    for attempt in range(3):
        try:
            headers = {
                "User-Agent": random.choice(USER_AGENTS),
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.9",
            }
            if attempt > 0:
                time.sleep(random.uniform(1, 3))

            response = requests.get(url, headers=headers, timeout=20, allow_redirects=True)
            if response.status_code == 403:
                continue
            response.raise_for_status()

            soup = BeautifulSoup(response.text, "html.parser")

            for selector in selectors_to_try:
                try:
                    element = soup.select_one(selector)
                    if element:
                        if element.name == "meta":
                            text = element.get("content", "")
                        else:
                            text = element.get_text(strip=True)
                        numbers = re.findall(r'[\d]+[.,]?\d*', text.replace(",", ""))
                        if numbers:
                            price_str = numbers[0].replace(",", ".")
                            return float(price_str)
                except Exception:
                    continue

            return None
        except Exception as e:
            print(f"Scrape attempt {attempt + 1} error: {e}")
            continue
    return None


def send_telegram(message):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "HTML"})
        return True
    except Exception:
        return False


def send_email(subject, body):
    if not SMTP_USER or not ALERT_EMAIL:
        return False
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = SMTP_USER
        msg["To"] = ALERT_EMAIL
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        return True
    except Exception:
        return False


def send_alert(product_name, old_price, new_price, url):
    drop = old_price - new_price
    percent = (drop / old_price) * 100 if old_price > 0 else 0
    message = f"Price drop!\n\n{product_name}\n{old_price} -> {new_price}\nDrop: {percent:.1f}%\n{url}"
    send_telegram(message)
    send_email(f"Price Alert: {product_name}", message)
