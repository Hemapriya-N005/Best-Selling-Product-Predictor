#!/usr/bin/env python3

"""
Convenience script to run the Best Selling Product Predictor application
"""

import subprocess
import sys
import os


def main():
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))

    # Construct the path to the main application
    app_path = os.path.join(script_dir, "src", "main",
                            "python", "best_selling_product_predictor.py")

    # Prepare the command
    cmd = [sys.executable, app_path] + sys.argv[1:]

    # Run the application
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running the application: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
        sys.exit(0)


if __name__ == "__main__":
    main()
