# report_generator.py
# This module saves analysis results into CSV files inside output/reports/

import pandas as pd  # pandas helps us work with DataFrames and save CSV files
import os            # os helps us create folders and build file paths


# --- The folder where all report CSV files will be saved ---
REPORTS_FOLDER = "output/reports"


def make_reports_folder():
    """
    This small helper function creates the output/reports/ folder
    if it does not already exist.

    os.makedirs() creates the folder and any missing parent folders.
    exist_ok=True means: do not raise an error if the folder already exists.
    """
    os.makedirs(REPORTS_FOLDER, exist_ok=True)


def save_top_products_report(top_products_df):
    """
    This function saves the Top Products DataFrame into a CSV file.

    top_products_df : the DataFrame returned by top_selling_products() in analyzer.py
                      It contains product name, total quantity, total revenue,
                      and average revenue columns.
    """

    print("\n--- Saving Top Products Report ---")

    # --- Step 1: Check that the DataFrame is not empty ---
    # An empty DataFrame means there is no data to save
    if top_products_df is None or top_products_df.empty:
        print("  No data to save. Top products DataFrame is empty.")
        return

    # --- Step 2: Make sure the output folder exists ---
    make_reports_folder()

    # --- Step 3: Build the full file path ---
    # os.path.join() combines the folder and file name into one path
    # Example result: "output/reports/top_products.csv"
    file_path = os.path.join(REPORTS_FOLDER, "top_products.csv")

    # --- Step 4: Save the DataFrame as a CSV file ---
    # index=False means: do not write the row numbers (0, 1, 2...) into the file
    top_products_df.to_csv(file_path, index=False)

    # --- Step 5: Confirm the save with a message ---
    print(f"  Top Products report saved to: {file_path}")
    print(f"  Total rows saved: {len(top_products_df)}")


def save_monthly_revenue_report(monthly_df):
    """
    This function saves the Monthly Revenue DataFrame into a CSV file.

    monthly_df : the DataFrame returned by monthly_revenue() in analyzer.py
                 It contains year_month, total_revenue, and number_of_orders columns.
    """

    print("\n--- Saving Monthly Revenue Report ---")

    # --- Step 1: Check that the DataFrame is not empty ---
    if monthly_df is None or monthly_df.empty:
        print("  No data to save. Monthly revenue DataFrame is empty.")
        return

    # --- Step 2: Make sure the output folder exists ---
    make_reports_folder()

    # --- Step 3: Build the full file path ---
    file_path = os.path.join(REPORTS_FOLDER, "monthly_revenue.csv")

    # --- Step 4: Save the DataFrame as a CSV file ---
    monthly_df.to_csv(file_path, index=False)

    # --- Step 5: Confirm the save ---
    print(f"  Monthly Revenue report saved to: {file_path}")
    print(f"  Total months saved: {len(monthly_df)}")


def save_statistics_report(stats_dict, numpy_dict):
    """
    This function combines the statistics from analyze_sales() and numpy_stats()
    and saves them together into one neat CSV file.

    stats_dict  : the dictionary returned by analyze_sales() in analyzer.py
                  Contains total_records, total_revenue, average_revenue,
                  max_revenue, min_revenue.

    numpy_dict  : the dictionary returned by numpy_stats() in analyzer.py
                  Contains mean, median, std, max, min, range.
    """

    print("\n--- Saving Statistics Report ---")

    # --- Step 1: Check that both dictionaries have data ---
    if stats_dict is None or numpy_dict is None:
        print("  No data to save. Please run analyze_sales() and numpy_stats() first.")
        return

    # --- Step 2: Build a combined list of stats rows ---
    # Each row is a dictionary with a "Statistic" name and its "Value"
    # This format makes the CSV easy to read — one stat per row
    rows = [
        # --- From analyze_sales() ---
        {"Statistic": "Total Sales Records",  "Value": stats_dict["total_records"]},
        {"Statistic": "Total Revenue",        "Value": stats_dict["total_revenue"]},
        {"Statistic": "Average Revenue",      "Value": stats_dict["average_revenue"]},
        {"Statistic": "Maximum Revenue",      "Value": stats_dict["max_revenue"]},
        {"Statistic": "Minimum Revenue",      "Value": stats_dict["min_revenue"]},

        # --- From numpy_stats() ---
        {"Statistic": "NumPy Mean Revenue",   "Value": numpy_dict["mean"]},
        {"Statistic": "NumPy Median Revenue", "Value": numpy_dict["median"]},
        {"Statistic": "NumPy Std Deviation",  "Value": numpy_dict["std"]},
        {"Statistic": "NumPy Max Revenue",    "Value": numpy_dict["max"]},
        {"Statistic": "NumPy Min Revenue",    "Value": numpy_dict["min"]},
        {"Statistic": "NumPy Revenue Range",  "Value": numpy_dict["range"]}
    ]

    # --- Step 3: Convert the list of rows into a DataFrame ---
    # pd.DataFrame() turns a list of dictionaries into a table
    # Each dictionary becomes one row, keys become column names
    stats_df = pd.DataFrame(rows)

    # --- Step 4: Round all values to 2 decimal places ---
    # The "Value" column may have long decimals — we round for clean output
    stats_df["Value"] = stats_df["Value"].round(2)

    # --- Step 5: Make sure the output folder exists ---
    make_reports_folder()

    # --- Step 6: Build the full file path ---
    file_path = os.path.join(REPORTS_FOLDER, "statistics.csv")

    # --- Step 7: Save the DataFrame as a CSV file ---
    stats_df.to_csv(file_path, index=False)

    # --- Step 8: Confirm the save ---
    print(f"  Statistics report saved to: {file_path}")
    print(f"  Total statistics saved: {len(stats_df)}")


def save_all_reports(top_products_df, monthly_df, stats_dict, numpy_dict):
    """
    This is a convenience function that calls all three save functions
    in one go.

    Instead of calling each save function separately, you can call this
    single function and it will save all three reports at once.
    """

    print("\n========== Saving All Reports ==========")

    # Save each report one by one
    save_top_products_report(top_products_df)
    save_monthly_revenue_report(monthly_df)
    save_statistics_report(stats_dict, numpy_dict)

    print("\n  All reports saved successfully.")
    print(f"  Reports folder: {REPORTS_FOLDER}")


# Run a quick test when this file is executed directly
if __name__ == "__main__":

    # --- Create some sample data to test with ---
    print("Running a test of report_generator.py ...\n")

    # Sample top products DataFrame
    sample_top_products = pd.DataFrame({
        "product"        : ["Laptop", "Phone", "Tablet", "Monitor", "Keyboard"],
        "total_quantity" : [120, 200, 150, 80, 300],
        "total_revenue"  : [96000, 60000, 45000, 24000, 15000],
        "average_revenue": [800, 300, 300, 300, 50]
    })

    # Sample monthly revenue DataFrame
    sample_monthly = pd.DataFrame({
        "year_month"       : ["2024-01", "2024-02", "2024-03", "2024-04"],
        "total_revenue"    : [35000, 42000, 51000, 47000],
        "number_of_orders" : [120, 145, 170, 155]
    })

    # Sample stats dictionary (from analyze_sales)
    sample_stats = {
        "total_records"   : 590,
        "total_revenue"   : 175000,
        "average_revenue" : 296.61,
        "max_revenue"     : 1200,
        "min_revenue"     : 15
    }

    # Sample numpy dictionary (from numpy_stats)
    sample_numpy = {
        "mean"   : 296.61,
        "median" : 275.00,
        "std"    : 120.45,
        "max"    : 1200.00,
        "min"    : 15.00,
        "range"  : 1185.00
    }

    # Save all reports using the sample data
    save_all_reports(sample_top_products, sample_monthly, sample_stats, sample_numpy)
