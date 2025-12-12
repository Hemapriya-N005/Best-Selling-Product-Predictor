import csv
import random
import time
import math
import sys

# Sample products
PRODUCTS = [
    {"id": "P001", "name": "iPhone 13",
        "category": "Electronics", "base_price": 799.99},
    {"id": "P002", "name": "Samsung Galaxy S21",
        "category": "Electronics", "base_price": 699.99},
    {"id": "P003", "name": "MacBook Pro",
        "category": "Electronics", "base_price": 1299.99},
    {"id": "P004", "name": "Dell XPS 13",
        "category": "Electronics", "base_price": 999.99},
    {"id": "P005", "name": "Nike Air Max",
        "category": "Footwear", "base_price": 129.99},
    {"id": "P006", "name": "Adidas Ultraboost",
        "category": "Footwear", "base_price": 139.99},
    {"id": "P007", "name": "Levi's 501 Jeans",
        "category": "Clothing", "base_price": 59.99},
    {"id": "P008", "name": "Calvin Klein T-Shirt",
        "category": "Clothing", "base_price": 29.99},
    {"id": "P009", "name": "Harry Potter Book Set",
        "category": "Books", "base_price": 89.99},
    {"id": "P010", "name": "Kindle Paperwhite",
        "category": "Electronics", "base_price": 139.99},
    {"id": "P011", "name": "Instant Pot",
        "category": "Home & Kitchen", "base_price": 89.99},
    {"id": "P012", "name": "Keurig Coffee Maker",
        "category": "Home & Kitchen", "base_price": 99.99},
    {"id": "P013", "name": "Yoga Mat", "category": "Sports", "base_price": 29.99},
    {"id": "P014", "name": "Bluetooth Speaker",
        "category": "Electronics", "base_price": 79.99},
    {"id": "P015", "name": "Kitchen Knife Set",
        "category": "Home & Kitchen", "base_price": 149.99}
]


def generate_sales_data(num_records):
    """Generate sample sales data"""
    sales = []
    now = time.time() * 1000  # Current time in milliseconds

    for i in range(num_records):
        product = random.choice(PRODUCTS)

        # Simulate seasonality and trends
        seasonal_factor = 1.0 + 0.5 * \
            math.sin(now / (1000.0 * 60 * 60 * 24 * 30))  # Monthly pattern
        # Slight upward trend
        trend_factor = 1.0 + (now - 1609459200000) / \
            (1000.0 * 60 * 60 * 24 * 365) * 0.1

        quantity = max(1, int(random.randint(1, 10) *
                       seasonal_factor * trend_factor))
        price = product["base_price"] * \
            (0.8 + random.random() * 0.4)  # Price variations
        timestamp = int(now - random.randint(0, 30 * 24 *
                        60 * 60 * 1000))  # Up to 30 days ago

        sale = {
            "transaction_id": f"T{100000 + i}",
            "product_id": product["id"],
            "quantity": quantity,
            "price": round(price, 2),
            "timestamp": timestamp
        }
        sales.append(sale)

    return sales


def save_sales_data_to_csv(filename, sales):
    """Save sales data to CSV file"""
    with open(filename, 'w', newline='') as csvfile:
        fieldnames = ['transaction_id', 'product_id',
                      'quantity', 'price', 'timestamp']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for sale in sales:
            writer.writerow(sale)


def main():
    """Main function to generate sample data"""
    num_records = 10000
    filename = "sales_data.csv"

    # Parse command line arguments if provided
    if len(sys.argv) > 1:
        num_records = int(sys.argv[1])
    if len(sys.argv) > 2:
        filename = sys.argv[2]

    print(f"Generating {num_records} sales records...")
    sales = generate_sales_data(num_records)
    save_sales_data_to_csv(filename, sales)
    print(f"Sales data saved to {filename}")

# Allow calling the function directly with arguments


def generate_data(num_records=10000, filename="sales_data.csv"):
    """Generate sample data with specified parameters"""
    print(f"Generating {num_records} sales records...")
    sales = generate_sales_data(num_records)
    save_sales_data_to_csv(filename, sales)
    print(f"Sales data saved to {filename}")


if __name__ == "__main__":
    main()
