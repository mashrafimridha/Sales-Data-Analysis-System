# analyzer.py
# This module detects important sales columns and performs all analysis.

import pandas as pd   # pandas for working with the data table
import numpy as np    # numpy for fast math calculations


# --- Extended lists of possible column names ---
# The more names we list, the more CSV formats we can handle automatically

PRODUCT_NAMES  = [
    "product", "product_name", "product name", "item", "item_name",
    "item name", "name", "description", "product_description",
    "goods", "merchandise", "sku", "product_id", "prod"
]

QUANTITY_NAMES = [
    "quantity", "qty", "sold", "units", "unit_sold", "units_sold",
    "count", "pieces", "pcs", "amount_sold", "no_of_units",
    "number_of_units", "volume", "num_sold"
]

PRICE_NAMES = [
    "price", "unit_price", "unit price", "selling_price", "selling price",
    "amount", "cost", "rate", "sale_price", "retail_price",
    "value", "unit_cost", "price_per_unit", "per_unit_price"
]

DATE_NAMES = [
    "date", "order_date", "order date", "invoice_date", "invoice date",
    "sale_date", "sale date", "transaction_date", "purchase_date",
    "created_at", "created_date", "timestamp", "datetime",
    "sales_date", "day", "period"
]


def find_column(df, possible_names, label):
    """
    Searches the DataFrame for a column matching any name in possible_names.
    Also does partial (fuzzy) matching as a fallback — for example,
    a column called 'sale_price_usd' will still match the 'price' keyword.

    If nothing is found automatically, the user is asked to choose manually.

    df             : the data table (DataFrame)
    possible_names : list of known names to look for
    label          : friendly name like "Product" used in messages
    """

    # Get all actual column names (already lowercase from data_cleaner.py)
    all_columns = list(df.columns)
    all_lower   = [col.lower() for col in all_columns]

    # --- Pass 1: Exact name match ---
    # Check if any possible name matches a column name exactly
    for name in possible_names:
        name_lower = name.lower().replace(" ", "_")
        if name_lower in all_lower:
            real_col = all_columns[all_lower.index(name_lower)]
            print(f"  Auto-detected '{label}' column : '{real_col}' (exact match)")
            return real_col

    # --- Pass 2: Partial / keyword match ---
    # Check if any possible name appears as a part of a column name
    # Example: "price" matches "unit_price_usd"
    for name in possible_names:
        name_lower = name.lower().replace(" ", "_")
        for i, col in enumerate(all_lower):
            if name_lower in col:
                real_col = all_columns[i]
                print(f"  Auto-detected '{label}' column : '{real_col}' (partial match)")
                return real_col

    # --- Pass 3: Manual selection ---
    # Auto-detection failed — show available columns and ask the user
    print(f"\n  Could not auto-detect the '{label}' column.")
    print(f"  Here are the available columns in your file:")
    for i, col in enumerate(all_columns):
        print(f"    {i + 1}. {col}")

    print(f"\n  You can type the column name or its number from the list above.")

    while True:
        user_input = input(f"  Enter column for '{label}': ").strip()

        # Allow the user to type a number to pick a column
        if user_input.isdigit():
            index = int(user_input) - 1   # convert to 0-based index
            if 0 <= index < len(all_columns):
                chosen = all_columns[index]
                print(f"  Selected: '{chosen}'")
                return chosen
            else:
                print(f"  Number out of range. Please enter 1 to {len(all_columns)}.")
                continue

        # Allow typing the column name directly
        if user_input in all_columns:
            return user_input

        # Case-insensitive fallback — "Price" matches "price"
        lower_input = user_input.lower()
        for col in all_columns:
            if col.lower() == lower_input:
                return col

        print(f"  '{user_input}' was not found. Please try again.")


def detect_columns(df):
    """
    Detects Product, Quantity, Price, and Date columns.
    Falls back to user input if auto-detection fails for any column.
    """

    print("\n--- Detecting Sales Columns ---")

    product_col  = find_column(df, PRODUCT_NAMES,  "Product")
    quantity_col = find_column(df, QUANTITY_NAMES, "Quantity")
    price_col    = find_column(df, PRICE_NAMES,    "Price")
    date_col     = find_column(df, DATE_NAMES,     "Date")

    print("\n--- Column Detection Summary ---")
    print(f"  Product  column : {product_col}")
    print(f"  Quantity column : {quantity_col}")
    print(f"  Price    column : {price_col}")
    print(f"  Date     column : {date_col}")

    # Store all detected column names in a dictionary
    # A dictionary lets us access them by name easily later
    # Example: columns["product"] gives us the product column name
    columns = {
        "product"  : product_col,
        "quantity" : quantity_col,
        "price"    : price_col,
        "date"     : date_col
    }

    # Return the dictionary so other modules (like visualizer.py) can use it
    return columns


def analyze_sales(df, columns):
    """
    This function calculates key sales statistics.

    df      : the cleaned data table (DataFrame)
    columns : the dictionary of detected column names from detect_columns()
    """

    print("\n--- Analyzing Sales Data ---")

    # Get the quantity and price column names from the dictionary
    quantity_col = columns["quantity"]
    price_col    = columns["price"]

    # --- Step 1: Check if a Revenue column already exists ---
    # We look through all column names (lowercased) to find "revenue"
    all_columns_lower = [col.lower() for col in df.columns]

    if "revenue" in all_columns_lower:
        # Revenue column already exists, find its real name
        revenue_col = df.columns[all_columns_lower.index("revenue")]
        print(f"  Revenue column already exists: '{revenue_col}'")

    else:
        # Revenue column does NOT exist, so we create it
        # Revenue = Quantity × Price  (multiply each row's quantity by its price)
        print("  Revenue column not found. Creating it using Quantity × Price ...")

        # Make sure both columns are numeric before multiplying
        # pd.to_numeric() converts the column to numbers
        # errors="coerce" turns any non-numeric value into NaN (empty)
        df[quantity_col] = pd.to_numeric(df[quantity_col], errors="coerce")
        df[price_col]    = pd.to_numeric(df[price_col],    errors="coerce")

        # Create the new Revenue column by multiplying Quantity × Price row by row
        df["revenue"] = df[quantity_col] * df[price_col]

        # Use "revenue" as our revenue column name going forward
        revenue_col = "revenue"
        print("  Revenue column created successfully.")

    # --- Step 2: Calculate statistics from the Revenue column ---

    # Total Revenue: add up all revenue values
    total_revenue = df[revenue_col].sum()

    # Average Revenue: the mean value across all records
    average_revenue = df[revenue_col].mean()

    # Maximum Revenue: the single highest revenue value
    max_revenue = df[revenue_col].max()

    # Minimum Revenue: the single lowest revenue value
    min_revenue = df[revenue_col].min()

    # Total Sales Records: how many rows are in the data
    total_records = len(df)

    # --- Step 3: Print all the statistics ---
    print("\n--- Sales Summary ---")
    print(f"  Total Sales Records : {total_records}")
    print(f"  Total Revenue       : {total_revenue:,.2f}")   # comma-separated, 2 decimal places
    print(f"  Average Revenue     : {average_revenue:,.2f}")
    print(f"  Maximum Revenue     : {max_revenue:,.2f}")
    print(f"  Minimum Revenue     : {min_revenue:,.2f}")

    # Return the updated DataFrame (now with revenue column) and the stats
    # Storing stats in a dictionary makes them easy to use in other modules
    stats = {
        "total_records"   : total_records,
        "total_revenue"   : total_revenue,
        "average_revenue" : average_revenue,
        "max_revenue"     : max_revenue,
        "min_revenue"     : min_revenue
    }

    return df, stats


# Run a quick test when this file is executed directly
if __name__ == "__main__":
    # Ask the user for a CSV file path
    file_path = input("Enter the CSV file path to test the analyzer: ")

    try:
        # Load the CSV file into a DataFrame
        df = pd.read_csv(file_path)

        # Convert column names to lowercase with underscores (same as data_cleaner.py)
        df.columns = df.columns.str.lower().str.replace(" ", "_")

        # Step 1: Detect the important columns
        detected_columns = detect_columns(df)

        # Step 2: Analyze the sales data using detected columns
        df, stats = analyze_sales(df, detected_columns)

        # Step 3: Find and display the top-selling products
        top_products = top_selling_products(df, detected_columns)

        # Step 4: Calculate and display monthly revenue
        monthly = monthly_revenue(df, detected_columns)

        # Step 5: Display product highlights
        highlights = product_highlights(df, detected_columns)

        # Step 6: Calculate NumPy revenue statistics
        numpy_results = numpy_stats(df)

    except FileNotFoundError:
        print("File not found. Please check the path and try again.")


def top_selling_products(df, columns):
    """
    This function finds the top-selling products by grouping the data.

    df      : the DataFrame that already has a 'revenue' column (from analyze_sales)
    columns : the dictionary of detected column names from detect_columns()
    """

    print("\n--- Top Selling Products ---")

    # Get the product and quantity column names from the dictionary
    product_col  = columns["product"]
    quantity_col = columns["quantity"]

    # --- Step 1: Group the data by Product ---
    # groupby() collects all rows that have the same product name together
    # Then we calculate 3 things for each product group:
    #   - Total Quantity Sold  : add up all quantity values
    #   - Total Revenue        : add up all revenue values
    #   - Average Revenue      : find the mean revenue per sale
    grouped = df.groupby(product_col).agg(
        total_quantity  = (quantity_col, "sum"),   # sum of quantity for each product
        total_revenue   = ("revenue",    "sum"),   # sum of revenue for each product
        average_revenue = ("revenue",    "mean")   # average revenue for each product
    )

    # --- Step 2: Sort by Total Revenue (highest first) ---
    # ascending=False means we want the biggest number at the top
    grouped = grouped.sort_values(by="total_revenue", ascending=False)

    # --- Step 3: Reset the index ---
    # After groupby, the product name becomes the index (row label)
    # reset_index() turns it back into a normal column so it prints nicely
    grouped = grouped.reset_index()

    # --- Step 4: Round the decimal columns to 2 decimal places ---
    # This makes the numbers cleaner and easier to read
    grouped["total_revenue"]   = grouped["total_revenue"].round(2)
    grouped["average_revenue"] = grouped["average_revenue"].round(2)

    # --- Step 5: Count how many unique products we have ---
    total_products = len(grouped)
    print(f"  Total unique products found: {total_products}")

    # --- Step 6: Display Top 10 ---
    # .head(10) gives us the first 10 rows (already sorted by revenue)
    print("\n  --- Top 10 Products by Revenue ---")
    print(grouped.head(10).to_string(index=False))  # index=False hides the row numbers

    # --- Step 7: Display Top 20 only if we have at least 20 products ---
    if total_products >= 20:
        print("\n  --- Top 20 Products by Revenue ---")
        print(grouped.head(20).to_string(index=False))
    else:
        # If there are fewer than 20 products, let the user know
        print(f"\n  Not enough products for a Top 20 list (only {total_products} found).")
        print(f"  Showing all {total_products} products instead:")
        print(grouped.to_string(index=False))

    # Return the grouped DataFrame so other modules (like visualizer.py) can use it
    return grouped


def monthly_revenue(df, columns):
    """
    This function calculates the total revenue and number of orders
    for each month, sorted in correct calendar order.

    df      : the DataFrame that already has a 'revenue' column (from analyze_sales)
    columns : the dictionary of detected column names from detect_columns()
    """

    print("\n--- Monthly Revenue Analysis ---")

    # Get the date column name from the dictionary
    date_col = columns["date"]

    # --- Step 1: Make sure the date column is in datetime format ---
    # datetime is a special format pandas uses to understand dates properly
    # errors="coerce" turns any value that cannot be converted into NaT (empty date)
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    # --- Step 2: Drop rows where the date could not be read ---
    # If a date value was invalid, it became NaT after the step above
    # We remove those rows so they don't cause errors
    df = df.dropna(subset=[date_col])

    # --- Step 3: Extract the Year and Month from the date column ---
    # dt.to_period("M") converts a full date like "2024-03-15" into "2024-03"
    # This groups all days in March 2024 together under one label
    df["year_month"] = df[date_col].dt.to_period("M")

    # --- Step 4: Group by Year-Month and calculate stats ---
    # For each unique year-month we calculate:
    #   - Total Revenue : sum of all revenue values in that month
    #   - Number of Orders : count of how many rows (orders) are in that month
    monthly = df.groupby("year_month").agg(
        total_revenue   = ("revenue", "sum"),    # add up all revenue for the month
        number_of_orders= ("revenue", "count")   # count the number of orders
    )

    # --- Step 5: Sort months in correct calendar order ---
    # Because we used Period ("2024-01", "2024-02", ...) pandas can sort them
    # in the correct January → February → March order automatically
    monthly = monthly.sort_index()

    # --- Step 6: Reset the index ---
    # After groupby, year_month becomes the index (row label)
    # reset_index() turns it back into a regular column so it prints nicely
    monthly = monthly.reset_index()

    # --- Step 7: Convert year_month from Period back to a readable string ---
    # This makes the output look like "2024-01" instead of a Period object
    monthly["year_month"] = monthly["year_month"].astype(str)

    # --- Step 8: Round revenue to 2 decimal places ---
    monthly["total_revenue"] = monthly["total_revenue"].round(2)

    # --- Step 9: Print the monthly revenue table ---
    print("\n  Month        | Total Revenue | Number of Orders")
    print("  " + "-" * 48)

    # Loop through each row and print it in a readable format
    for index, row in monthly.iterrows():
        print(f"  {row['year_month']}   |  {row['total_revenue']:>12,.2f} |  {row['number_of_orders']}")

    # Also print a quick summary
    print(f"\n  Total months tracked : {len(monthly)}")
    print(f"  Best month by revenue: {monthly.loc[monthly['total_revenue'].idxmax(), 'year_month']}")
    print(f"  Least month by revenue: {monthly.loc[monthly['total_revenue'].idxmin(), 'year_month']}")

    # Return the monthly DataFrame so visualizer.py can use it to draw charts
    return monthly


def product_highlights(df, columns):
    """
    This function finds and displays four key product highlights:
      - Best Selling Product   (highest total quantity sold)
      - Worst Selling Product  (lowest total quantity sold)
      - Highest Revenue Product (highest total revenue earned)
      - Lowest Revenue Product  (lowest total revenue earned)

    df      : the DataFrame that already has a 'revenue' column (from analyze_sales)
    columns : the dictionary of detected column names from detect_columns()
    """

    print("\n--- Product Highlights ---")

    # Get the product and quantity column names from the dictionary
    product_col  = columns["product"]
    quantity_col = columns["quantity"]

    # --- Step 1: Group all rows by product name ---
    # This collects all rows with the same product together
    # Then we calculate total quantity sold and total revenue for each product
    grouped = df.groupby(product_col).agg(
        total_quantity = (quantity_col, "sum"),  # add up all quantities per product
        total_revenue  = ("revenue",    "sum")   # add up all revenue per product
    )

    # --- Step 2: Reset the index ---
    # After groupby, the product name becomes the index (row label)
    # reset_index() turns it back into a regular column
    grouped = grouped.reset_index()

    # --- Step 3: Round revenue to 2 decimal places for clean display ---
    grouped["total_revenue"] = grouped["total_revenue"].round(2)

    # --- Step 4: Find the Best Selling Product (highest quantity) ---
    # idxmax() returns the row index of the highest value in total_quantity
    best_qty_index   = grouped["total_quantity"].idxmax()

    # Use that index to get the full row of the best selling product
    best_selling_row = grouped.loc[best_qty_index]

    # --- Step 5: Find the Worst Selling Product (lowest quantity) ---
    # idxmin() returns the row index of the lowest value in total_quantity
    worst_qty_index   = grouped["total_quantity"].idxmin()

    # Use that index to get the full row of the worst selling product
    worst_selling_row = grouped.loc[worst_qty_index]

    # --- Step 6: Find the Highest Revenue Product ---
    # idxmax() on total_revenue gives us the row with the most revenue
    highest_rev_index = grouped["total_revenue"].idxmax()

    # Use that index to get the full row
    highest_rev_row   = grouped.loc[highest_rev_index]

    # --- Step 7: Find the Lowest Revenue Product ---
    # idxmin() on total_revenue gives us the row with the least revenue
    lowest_rev_index  = grouped["total_revenue"].idxmin()

    # Use that index to get the full row
    lowest_rev_row    = grouped.loc[lowest_rev_index]

    # --- Step 8: Display all four highlights clearly ---

    print("\n  ╔══════════════════════════════════════════════════╗")
    print("  ║              PRODUCT HIGHLIGHTS                  ║")
    print("  ╠══════════════════════════════════════════════════╣")

    # Best Selling Product
    print("  ║  🏆 Best Selling Product (by Quantity)           ║")
    print(f"  ║     Product  : {str(best_selling_row[product_col]):<35}║")
    print(f"  ║     Quantity : {str(int(best_selling_row['total_quantity'])):<35}║")
    print(f"  ║     Revenue  : {str(best_selling_row['total_revenue']):<35}║")
    print("  ╠══════════════════════════════════════════════════╣")

    # Worst Selling Product
    print("  ║  📉 Worst Selling Product (by Quantity)          ║")
    print(f"  ║     Product  : {str(worst_selling_row[product_col]):<35}║")
    print(f"  ║     Quantity : {str(int(worst_selling_row['total_quantity'])):<35}║")
    print(f"  ║     Revenue  : {str(worst_selling_row['total_revenue']):<35}║")
    print("  ╠══════════════════════════════════════════════════╣")

    # Highest Revenue Product
    print("  ║  💰 Highest Revenue Product                      ║")
    print(f"  ║     Product  : {str(highest_rev_row[product_col]):<35}║")
    print(f"  ║     Revenue  : {str(highest_rev_row['total_revenue']):<35}║")
    print(f"  ║     Quantity : {str(int(highest_rev_row['total_quantity'])):<35}║")
    print("  ╠══════════════════════════════════════════════════╣")

    # Lowest Revenue Product
    print("  ║  🔻 Lowest Revenue Product                       ║")
    print(f"  ║     Product  : {str(lowest_rev_row[product_col]):<35}║")
    print(f"  ║     Revenue  : {str(lowest_rev_row['total_revenue']):<35}║")
    print(f"  ║     Quantity : {str(int(lowest_rev_row['total_quantity'])):<35}║")
    print("  ╚══════════════════════════════════════════════════╝")

    # --- Step 9: Return all four results as a dictionary ---
    # This makes it easy for other modules to use these results
    highlights = {
        "best_selling"    : best_selling_row,
        "worst_selling"   : worst_selling_row,
        "highest_revenue" : highest_rev_row,
        "lowest_revenue"  : lowest_rev_row
    }

    return highlights


def numpy_stats(df):
    """
    This function uses NumPy to calculate detailed revenue statistics.

    NumPy is a math library that works very fast on lists of numbers.
    We convert the revenue column into a NumPy array, then use NumPy
    functions to calculate each statistic.

    df : the DataFrame that already has a 'revenue' column (from analyze_sales)
    """

    print("\n--- NumPy Revenue Statistics ---")

    # --- Step 1: Check that the revenue column exists ---
    # If analyze_sales() was not called before this, revenue may be missing
    if "revenue" not in df.columns:
        print("  Revenue column not found. Please run analyze_sales() first.")
        return None

    # --- Step 2: Drop any empty (NaN) revenue values ---
    # NaN means "Not a Number" — an empty or missing value
    # NumPy cannot calculate stats on missing values, so we remove them first
    clean_revenue = df["revenue"].dropna()

    # --- Step 3: Convert the revenue column into a NumPy array ---
    # A NumPy array is like a Python list but much faster for math
    # .values gives us the raw numbers from the pandas column
    revenue_array = clean_revenue.values

    # --- Step 4: Calculate Mean Revenue ---
    # Mean = sum of all values divided by the number of values
    # Example: [10, 20, 30] → (10+20+30) / 3 = 20.0
    mean_revenue = np.mean(revenue_array)

    # --- Step 5: Calculate Median Revenue ---
    # Median = the middle value when all values are sorted in order
    # Example: [10, 20, 30] → middle value = 20
    # If there are two middle values, NumPy averages them
    # Median is useful because it is not affected by very high or very low outliers
    median_revenue = np.median(revenue_array)

    # --- Step 6: Calculate Standard Deviation ---
    # Standard Deviation tells us how spread out the revenue values are
    # A small value means most revenues are close to the mean
    # A large value means revenues vary a lot (some very high, some very low)
    # Example: [20, 20, 20] → std = 0.0  (no variation)
    #          [5, 20, 100] → std = large (lot of variation)
    std_revenue = np.std(revenue_array)

    # --- Step 7: Calculate Maximum Revenue ---
    # Maximum = the single highest revenue value in the entire dataset
    max_revenue = np.max(revenue_array)

    # --- Step 8: Calculate Minimum Revenue ---
    # Minimum = the single lowest revenue value in the entire dataset
    min_revenue = np.min(revenue_array)

    # --- Step 9: Calculate Revenue Range ---
    # Range = Maximum - Minimum
    # This tells us the total gap between the highest and lowest revenue
    # A large range means there is a big difference between best and worst sales
    revenue_range = max_revenue - min_revenue

    # --- Step 10: Print all values neatly ---
    print()
    print("  ┌─────────────────────────────────────────────┐")
    print("  │         NUMPY REVENUE STATISTICS            │")
    print("  ├─────────────────────────────────────────────┤")
    print(f"  │  Mean Revenue       : {mean_revenue:>20,.2f}  │")
    print(f"  │  Median Revenue     : {median_revenue:>20,.2f}  │")
    print(f"  │  Std Deviation      : {std_revenue:>20,.2f}  │")
    print(f"  │  Maximum Revenue    : {max_revenue:>20,.2f}  │")
    print(f"  │  Minimum Revenue    : {min_revenue:>20,.2f}  │")
    print(f"  │  Revenue Range      : {revenue_range:>20,.2f}  │")
    print("  ├─────────────────────────────────────────────┤")
    print(f"  │  Total values used  : {len(revenue_array):>20,}  │")
    print("  └─────────────────────────────────────────────┘")

    # --- Step 11: Print a simple interpretation of the std deviation ---
    # This helps the user understand what the std deviation means
    print()
    if std_revenue < mean_revenue * 0.3:
        # If std is less than 30% of the mean, revenue is fairly consistent
        print("  Insight: Revenue values are fairly consistent across records.")
    else:
        # If std is large, there is a wide variation in revenue
        print("  Insight: Revenue varies widely — some records are much higher or lower than average.")

    # --- Step 12: Store all stats in a dictionary and return it ---
    # This makes it easy for other modules (like report_generator.py) to use
    numpy_results = {
        "mean"    : round(mean_revenue,  2),
        "median"  : round(median_revenue, 2),
        "std"     : round(std_revenue,   2),
        "max"     : round(max_revenue,   2),
        "min"     : round(min_revenue,   2),
        "range"   : round(revenue_range, 2)
    }

    return numpy_results
