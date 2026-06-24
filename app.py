import os
from flask import Flask, render_template, request, jsonify, redirect, url_for
from utils.db import init_db, add_product, get_products, get_product, get_price_history, delete_product, get_stats
from utils.scraper import scrape_price, send_alert
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


def check_prices():
    products = get_products()
    for product in products:
        price = scrape_price(product["url"], product["css_selector"])
        if price is not None:
            old_price = product.get("current_price")
            if old_price and price < old_price:
                send_alert(product["name"], old_price, price, product["url"])
            from utils.db import update_price, add_alert
            update_price(product["id"], price)
            if old_price and price < old_price:
                add_alert(product["id"], f"Price dropped from {old_price} to {price}", "price_drop")
            elif product.get("target_price") and price <= product["target_price"]:
                send_alert(product["name"], product["target_price"], price, product["url"])
                add_alert(product["id"], f"Target price reached: {price}", "target_reached")


scheduler = BackgroundScheduler()
scheduler.add_job(check_prices, "interval", minutes=config.CHECK_INTERVAL_MINUTES)
scheduler.start()


@app.route("/")
def index():
    products = get_products()
    stats = get_stats()
    return render_template("index.html", products=products, stats=stats)


@app.route("/add", methods=["POST"])
def add():
    name = request.form.get("name")
    url = request.form.get("url")
    css_selector = request.form.get("css_selector")
    target_price = request.form.get("target_price")
    target_price = float(target_price) if target_price else None
    add_product(name, url, css_selector, target_price)
    return redirect(url_for("index"))


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = get_product(product_id)
    if not product:
        return redirect(url_for("index"))
    history = get_price_history(product_id)
    return render_template("product.html", product=product, history=history)


@app.route("/delete/<int:product_id>", methods=["POST"])
def delete(product_id):
    delete_product(product_id)
    return redirect(url_for("index"))


@app.route("/check/<int:product_id>", methods=["POST"])
def check_now(product_id):
    product = get_product(product_id)
    if not product:
        return jsonify({"error": "Not found"}), 404
    price = scrape_price(product["url"], product["css_selector"])
    if price is not None:
        from utils.db import update_price
        update_price(product_id, price)
        return jsonify({"price": price})
    return jsonify({"error": "Could not scrape price"}), 500


@app.route("/api/products")
def api_products():
    return jsonify(get_products())


@app.route("/api/history/<int:product_id>")
def api_history(product_id):
    return jsonify(get_price_history(product_id))


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 3000))
    app.run(host="0.0.0.0", port=port, debug=False)
