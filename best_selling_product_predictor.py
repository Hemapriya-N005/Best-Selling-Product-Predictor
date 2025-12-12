import data_generator
import sys
import os
import math
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *
from pyspark.sql.window import Window

# Add the current directory to Python path to import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))


# Create a DataFrame from the PRODUCTS data

def create_product_df(spark):
    """Create a DataFrame from the PRODUCTS data"""
    product_data = [(p["id"], p["name"], p["category"], p["base_price"])
                    for p in data_generator.PRODUCTS]
    product_schema = StructType([
        StructField("product_id", StringType(), True),
        StructField("product_name", StringType(), True),
        StructField("category", StringType(), True),
        StructField("base_price", DoubleType(), True)
    ])
    return spark.createDataFrame(product_data, schema=product_schema)


def load_data(spark, file_path):
    """Load sales data from CSV file"""
    # Define schema for the sales data
    schema = StructType([
        StructField("transaction_id", StringType(), True),
        StructField("product_id", StringType(), True),
        StructField("quantity", IntegerType(), True),
        StructField("price", DoubleType(), True),
        StructField("timestamp", LongType(), True)
    ])

    # Check if file exists, if not generate sample data
    if not os.path.exists(file_path):
        print(f"Data file {file_path} not found. Generating sample data...")
        data_generator.generate_data(50000, file_path)

    # Load data
    print(f"Loading sales data from {file_path}...")
    sales_df = spark.read.option(
        "header", "true").schema(schema).csv(file_path)

    # Clean data
    clean_sales_df = sales_df.filter(col("quantity") > 0) \
                             .filter(col("price") > 0) \
                             .dropna()

    print(f"Loaded {clean_sales_df.count()} valid sales records")
    return clean_sales_df


def analyze_best_selling_products(sales_df, product_df):
    """Analyze and identify best selling products"""
    print("Analyzing best selling products...")

    # Join sales data with product information
    sales_with_product_info = sales_df.join(
        product_df, on="product_id", how="left")

    # Calculate total sales value and quantity for each product
    product_performance = sales_with_product_info.groupBy("product_id", "product_name", "category") \
        .agg(
            sum("quantity").alias("total_quantity"),
            sum(expr("quantity * price")).alias("total_revenue"),
            avg("price").alias("avg_price"),
            count("*").alias("num_transactions")
    ) \
        .orderBy(desc("total_revenue"))

    return product_performance


def predict_future_trends(sales_df, product_df):
    """Predict future trends based on historical data"""
    print("Predicting future trends...")

    # Join sales data with product information
    sales_with_product_info = sales_df.join(
        product_df, on="product_id", how="left")

    # Convert timestamp to date for time series analysis
    sales_with_date = sales_with_product_info.withColumn(
        "date",
        from_unixtime(col("timestamp") / 1000, "yyyy-MM-dd")
    )

    # Group by date and product to get daily sales
    daily_sales = sales_with_date.groupBy("date", "product_id", "product_name") \
        .agg(
            sum("quantity").alias("daily_quantity"),
            sum(expr("quantity * price")).alias("daily_revenue")
    )

    # Calculate moving average for trend detection
    window_spec = Window.partitionBy("product_id").orderBy(
        "date").rowsBetween(-6, 0)  # 7-day window
    trending_products = daily_sales.withColumn(
        "weekly_avg_quantity",
        avg("daily_quantity").over(window_spec)
    ).filter(col("date") >= date_sub(current_date(), 30))  # Last 30 days

    # Identify products with increasing trends
    latest_trends = trending_products.groupBy("product_id", "product_name") \
        .agg(
            max("weekly_avg_quantity").alias("latest_weekly_avg"),
            min("weekly_avg_quantity").alias("earliest_weekly_avg")
    ) \
        .withColumn(
            "trend_growth",
            (col("latest_weekly_avg") - col("earliest_weekly_avg")) /
        col("earliest_weekly_avg") * 100
    ) \
        .filter(col("earliest_weekly_avg") > 0) \
        .orderBy(desc("trend_growth"))

    return latest_trends


def display_results(best_selling_df, limit=10):
    """Display the best selling products"""
    print("\n=== TOP BEST SELLING PRODUCTS ===")
    print("{:<12} {:<25} {:<15} {:<15} {:<15} {:<20}".format(
        "Product ID", "Product Name", "Total Qty", "Total Revenue", "Avg Price", "Transactions"))
    print("-" * 100)

    results = best_selling_df.limit(limit).collect()
    for row in results:
        print("{:<12} {:<25} {:<15} ${:<14,.2f} ${:<14,.2f} {:<20}".format(
            row['product_id'],
            row['product_name'][:24],  # Truncate long names
            row['total_quantity'],
            row['total_revenue'],
            row['avg_price'],
            row['num_transactions']
        ))


def display_predictions(predictions_df, limit=10):
    """Display predicted trends"""
    print("\n=== PREDICTED TRENDING PRODUCTS ===")
    print("{:<12} {:<25} {:<20} {:<20} {:<15}".format(
        "Product ID", "Product Name", "Earliest Avg", "Latest Avg", "Growth (%)"))
    print("-" * 90)

    predictions = predictions_df.limit(limit).collect()
    for row in predictions:
        print("{:<12} {:<25} {:<20.2f} {:<20.2f} {:<15.2f}".format(
            row['product_id'],
            row['product_name'][:24],  # Truncate long names
            row['earliest_weekly_avg'],
            row['latest_weekly_avg'],
            row['trend_growth']
        ))


def main():
    # Create Spark session
    spark = SparkSession.builder \
        .appName("Best Selling Product Predictor") \
        .master("local[*]") \
        .getOrCreate()

    try:
        # Get data file path from command line arguments or use default
        data_file = sys.argv[1] if len(sys.argv) > 1 else "sales_data.csv"

        # Load data
        sales_df = load_data(spark, data_file)

        # Create product DataFrame
        product_df = create_product_df(spark)

        # Analyze best selling products
        best_selling_products = analyze_best_selling_products(
            sales_df, product_df)

        # Display results
        display_results(best_selling_products)

        # Predict future trends
        predictions = predict_future_trends(sales_df, product_df)
        display_predictions(predictions)

    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
