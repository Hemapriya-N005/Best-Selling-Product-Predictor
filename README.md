# Best Selling Product Predictor

A Spark-based application to predict best-selling products using PySpark and Python with a web interface.

## Overview

This project analyzes sales data to identify best-selling products and predicts future trends. It can automatically generate sample data if no data file is provided. The results are displayed in a web interface for easy visualization, including product names and categories.

## Features

- Automatic sample data generation with realistic product information
- Best-selling product identification based on revenue and quantity
- Trend prediction using time-series analysis
- Web-based interface for visualizing results with product names
- Interactive charts and tables showing product details
- Responsive design for desktop and mobile devices

## Prerequisites

- Python 3.6+
- Java 8 or higher (for Spark - optional for web version)

## Installation

1. Clone or download this repository
2. Install the required Python packages:
   ```
   pip install -r requirements.txt
   ```

## Usage

### Running the Terminal Application

To run the best-selling product predictor in terminal mode:

```bash
python src/main/python/best_selling_product_predictor.py
```

To run with a specific data file:

```bash
python src/main/python/best_selling_product_predictor.py path/to/your/sales_data.csv
```

### Running the Web Application

To run the web-based interface:

```bash
python src/main/python/web_app.py
```

Or use the convenience scripts:

```bash
python run_web.py
```

On Windows:

```bash
run_web.bat
```

Once the server starts, open your browser and go to:

- http://localhost:5000 for the dashboard
- http://localhost:5000/results for detailed results

### Generating Sample Data

To generate sample data manually:

```bash
python src/main/python/data_generator.py [number_of_records] [output_file]
```

Example:

```bash
python src/main/python/data_generator.py 50000 sales_data.csv
```

## How It Works

1. **Data Loading**: The application loads sales data from a CSV file. If no file is found, it automatically generates sample data with realistic product information.

2. **Analysis**:

   - Calculates total quantity sold and revenue for each product
   - Identifies best-selling products based on revenue
   - Performs time-series analysis to detect trends

3. **Prediction**:

   - Uses moving averages to identify products with growing trends
   - Calculates growth percentages for trending products

4. **Visualization**:
   - Displays results in interactive charts and tables with product names
   - Provides business insights through key metrics

## Output

The web interface displays:

1. Dashboard with charts showing top best-selling products and trending products (with names)
2. Detailed results page with sortable tables including product names and categories
3. Key business metrics

## Project Structure

```
best-selling-product-predictor/
├── src/
│   └── main/
│       └── python/
│           ├── best_selling_product_predictor.py  # Main analysis logic
│           ├── data_generator.py                  # Sample data generator
│           └── web_app.py                         # Web server
├── templates/                                     # HTML templates
├── static/                                        # Static assets (if any)
├── requirements.txt                               # Python dependencies
├── run.py                                         # Terminal app runner
├── run_web.py                                     # Web app runner
├── run.bat                                        # Terminal app runner (Windows)
├── run_web.bat                                    # Web app runner (Windows)
└── README.md                                     # This file
```

## Customization

You can customize the product catalog by modifying the `PRODUCTS` list in `data_generator.py`.

## License

This project is open source and available under the MIT License.
