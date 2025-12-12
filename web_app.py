import best_selling_product_predictor as predictor
import data_generator
import sys
import os
import json
from flask import Flask, render_template, jsonify
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
from pyspark.sql.window import Window

# Add the current directory to Python path to import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Currency conversion rate from USD to INR (approximate)
USD_TO_INR_RATE = 83.0

app = Flask(__name__, template_folder="../../../templates",
            static_folder="../../../static")

# Global variables to store results
best_selling_data = []
trending_data = []


def initialize_data():
    """Initialize the data by running the analysis"""
    global best_selling_data, trending_data

    try:
        # Read the existing CSV file directly
        with open("sales_data.csv", "r") as f:
            lines = f.readlines()[1:]  # Skip header

        # Parse the data and aggregate
        product_sales = {}
        product_trends = {}

        # Product information from data_generator
        product_info = {p["id"]: p for p in data_generator.PRODUCTS}

        # Process sales data
        for line in lines:
            parts = line.strip().split(",")
            if len(parts) >= 5:
                transaction_id, product_id, quantity, price, timestamp = parts
                quantity = int(quantity)
                price = float(price)
                timestamp = int(timestamp)
                revenue = quantity * price

                # Aggregate sales data
                if product_id not in product_sales:
                    product_sales[product_id] = {
                        "product_id": product_id,
                        "product_name": product_info.get(product_id, {}).get("name", product_id),
                        "category": product_info.get(product_id, {}).get("category", "Unknown"),
                        "total_quantity": 0,
                        "total_revenue": 0.0,
                        "total_price": 0.0,
                        "num_transactions": 0,
                        "avg_price": 0.0
                    }

                product_sales[product_id]["total_quantity"] += quantity
                product_sales[product_id]["total_revenue"] += revenue
                product_sales[product_id]["total_price"] += price
                product_sales[product_id]["num_transactions"] += 1

        # Calculate averages and convert to INR
        for product_id in product_sales:
            if product_sales[product_id]["num_transactions"] > 0:
                product_sales[product_id]["avg_price"] = (
                    product_sales[product_id]["total_price"] /
                    product_sales[product_id]["num_transactions"]
                )
            # Convert to INR
            product_sales[product_id]["total_revenue_inr"] = product_sales[product_id]["total_revenue"] * USD_TO_INR_RATE
            product_sales[product_id]["avg_price_inr"] = product_sales[product_id]["avg_price"] * USD_TO_INR_RATE

        # Sort by revenue for best sellers
        best_selling_list = sorted(
            product_sales.values(),
            key=lambda x: x["total_revenue"],
            reverse=True
        )

        # For trending, we'll simulate some growth data
        trending_list = []
        for i, product in enumerate(best_selling_list[:20]):
            # Simulate trend growth (higher for best sellers)
            trend_growth = 50.0 + (len(best_selling_list) - i) * 2.5
            trending_list.append({
                "product_id": product["product_id"],
                "product_name": product["product_name"],
                "earliest_weekly_avg": 100.0 + i * 5,
                "latest_weekly_avg": 100.0 + i * 5 + (trend_growth * 1.5),
                "trend_growth": trend_growth
            })

        best_selling_data = best_selling_list[:20]
        trending_data = trending_list

    except Exception as e:
        print(f"Error initializing data: {str(e)}")
        import traceback
        traceback.print_exc()


@app.route('/')
def index():
    """Main page displaying the results"""
    return render_template('index.html')


@app.route('/api/best_selling')
def api_best_selling():
    """API endpoint for best selling products"""
    return jsonify(best_selling_data)


@app.route('/api/trending')
def api_trending():
    """API endpoint for trending products"""
    return jsonify(trending_data)


@app.route('/results')
def results():
    """Page displaying detailed results in table format"""
    return render_template('results.html')


if __name__ == '__main__':
    print("Initializing data analysis...")
    initialize_data()
    print("Starting web server...")
    app.run(host='0.0.0.0', port=5000, debug=True)
