# main.py
# This is the main entry point of the Sales Data Analysis System.
# It connects all modules together and shows a clean menu to the user.

# --- Import all our custom modules ---
from data_loader      import load_csv                    # loads the CSV file
from data_cleaner     import clean_data                  # cleans the data
from analyzer         import (
    detect_columns,                                      # finds important columns
    analyze_sales,                                       # calculates revenue + stats
    top_selling_products,                                # finds best products
    monthly_revenue,                                     # groups revenue by month
    product_highlights,                                  # best/worst products
    numpy_stats                                          # NumPy statistics
)
from visualizer       import (
    plot_revenue_histogram,                              # histogram chart
    plot_monthly_revenue_line,                           # line chart
    plot_top_products_bar,                               # bar chart
    plot_revenue_pie_chart                               # pie chart
)
from report_generator import save_all_reports            # saves CSV reports


# =============================================================================
# GLOBAL VARIABLES
# These variables store our data and results so every menu option can use them.
# They start as None — meaning nothing has been loaded yet.
# =============================================================================
df             = None   # the raw loaded DataFrame
cleaned_df     = None   # the cleaned DataFrame
columns        = None   # detected column names dictionary
stats          = None   # sales statistics dictionary (from analyze_sales)
numpy_results  = None   # NumPy statistics dictionary
top_products   = None   # top products DataFrame
monthly_df     = None   # monthly revenue DataFrame


def print_header():
    """Prints the program header at the top of the screen."""
    print("\n" + "=" * 55)
    print("       SALES DATA ANALYSIS SYSTEM")
    print("=" * 55)


def print_menu():
    """Prints the main menu options for the user to choose from."""
    print("\n--- MAIN MENU ---")
    print("  1. Load CSV File")
    print("  2. Clean Data")
    print("  3. Detect Columns & Calculate Revenue")
    print("  4. Analyze Sales & Show Statistics")
    print("  5. Show Charts")
    print("  6. Export Reports to CSV")
    print("  0. Exit")
    print("-" * 30)


def check_loaded():
    """
    Helper function that checks if a CSV file has been loaded.
    Returns True if data is loaded, False if not.
    We call this before any step that needs data to exist first.
    """
    if cleaned_df is None:
        print("\n  Please load and clean a CSV file first (Option 1 & 2).")
        return False
    return True


def check_columns():
    """
    Helper function that checks if columns have been detected.
    Returns True if columns are detected, False if not.
    """
    if columns is None:
        print("\n  Please detect columns first (Option 3).")
        return False
    return True


def check_analyzed():
    """
    Helper function that checks if sales have been analyzed.
    Returns True if analysis is done, False if not.
    """
    if stats is None:
        print("\n  Please analyze sales first (Option 4).")
        return False
    return True


# =============================================================================
# STEP 1 — Load CSV File
# =============================================================================
def step_load():
    """
    Loads the CSV file using data_loader.py.
    Stores the result in the global 'df' variable.
    """
    # 'global' tells Python we want to update the variable outside this function
    global df

    print("\n--- Step 1: Load CSV File ---")

    # Call load_csv() from data_loader.py — it asks the user for a file path
    result = load_csv()

    # If loading was successful, result will be a DataFrame (not None)
    if result is not None:
        df = result
        print("\n  File loaded successfully.")
    else:
        print("\n  File could not be loaded. Please try again.")


# =============================================================================
# STEP 2 — Clean Data
# =============================================================================
def step_clean():
    """
    Cleans the loaded data using data_cleaner.py.
    Stores the cleaned result in the global 'cleaned_df' variable.
    """
    global cleaned_df

    print("\n--- Step 2: Clean Data ---")

    # We cannot clean data that hasn't been loaded yet
    if df is None:
        print("  Please load a CSV file first (Option 1).")
        return

    # Call clean_data() from data_cleaner.py
    cleaned_df = clean_data(df)

    print("\n  Data cleaned successfully.")


# =============================================================================
# STEP 3 — Detect Columns & Calculate Revenue
# =============================================================================
def step_detect_and_revenue():
    """
    Detects important columns and calculates the Revenue column.
    Uses detect_columns() and analyze_sales() from analyzer.py.
    """
    global columns, cleaned_df, stats

    print("\n--- Step 3: Detect Columns & Calculate Revenue ---")

    # Need cleaned data before we can detect columns
    if not check_loaded():
        return

    # Step 3a: Detect the important columns (product, quantity, price, date)
    columns = detect_columns(cleaned_df)

    # Step 3b: Create the revenue column (Quantity × Price) if it does not exist
    # analyze_sales() also returns basic stats — we store those for later
    cleaned_df, stats = analyze_sales(cleaned_df, columns)

    print("\n  Columns detected and Revenue calculated successfully.")


# =============================================================================
# STEP 4 — Analyze Sales & Show Statistics
# =============================================================================
def step_analyze():
    """
    Runs the full analysis:
    - Top selling products
    - Monthly revenue
    - Product highlights (best/worst)
    - NumPy statistics
    """
    global top_products, monthly_df, numpy_results

    print("\n--- Step 4: Analyze Sales & Show Statistics ---")

    # Need columns to be detected first
    if not check_loaded():
        return
    if not check_columns():
        return

    # --- 4a: Top selling products ---
    top_products = top_selling_products(cleaned_df, columns)

    # --- 4b: Monthly revenue ---
    monthly_df = monthly_revenue(cleaned_df, columns)

    # --- 4c: Product highlights (best/worst by quantity and revenue) ---
    product_highlights(cleaned_df, columns)

    # --- 4d: NumPy statistics ---
    numpy_results = numpy_stats(cleaned_df)

    print("\n  Full analysis complete.")


# =============================================================================
# STEP 5 — Show Charts
# =============================================================================
def step_charts():
    """
    Displays a sub-menu so the user can choose which chart to view.
    Calls the matching chart function from visualizer.py.
    """

    print("\n--- Step 5: Show Charts ---")

    # Charts need analysis data — check everything is ready
    if not check_loaded():
        return
    if not check_columns():
        return
    if not check_analyzed():
        return

    # Show chart sub-menu
    print("\n  Which chart would you like to see?")
    print("  A. Revenue Distribution Histogram")
    print("  B. Monthly Revenue Line Chart")
    print("  C. Top 10 Products Bar Chart")
    print("  D. Revenue Share Pie Chart")
    print("  E. All Charts")
    print("  X. Back to Main Menu")

    # Ask the user to pick a chart
    chart_choice = input("\n  Enter your choice: ").strip().upper()

    if chart_choice == "A":
        plot_revenue_histogram(cleaned_df)

    elif chart_choice == "B":
        # Monthly revenue line chart needs the monthly DataFrame
        if monthly_df is None:
            print("  Please run Option 4 (Analyze Sales) first.")
        else:
            plot_monthly_revenue_line(monthly_df)

    elif chart_choice == "C":
        # Bar chart needs the top products DataFrame
        if top_products is None:
            print("  Please run Option 4 (Analyze Sales) first.")
        else:
            plot_top_products_bar(top_products)

    elif chart_choice == "D":
        # Pie chart needs the top products DataFrame
        if top_products is None:
            print("  Please run Option 4 (Analyze Sales) first.")
        else:
            plot_revenue_pie_chart(top_products)

    elif chart_choice == "E":
        # Show all four charts one after another
        print("\n  Showing all charts one by one...")
        plot_revenue_histogram(cleaned_df)
        if monthly_df is not None:
            plot_monthly_revenue_line(monthly_df)
        if top_products is not None:
            plot_top_products_bar(top_products)
            plot_revenue_pie_chart(top_products)

    elif chart_choice == "X":
        # Go back to the main menu
        print("  Returning to main menu.")

    else:
        print("  Invalid choice. Please enter A, B, C, D, E, or X.")


# =============================================================================
# STEP 6 — Export Reports
# =============================================================================
def step_export():
    """
    Saves all analysis results into CSV files using report_generator.py.
    Files are saved inside output/reports/
    """

    print("\n--- Step 6: Export Reports to CSV ---")

    # Need analysis to be done before we can export anything
    if not check_loaded():
        return
    if not check_columns():
        return
    if not check_analyzed():
        return

    # Call save_all_reports() from report_generator.py
    # It saves top products, monthly revenue, and statistics as CSV files
    save_all_reports(top_products, monthly_df, stats, numpy_results)


# =============================================================================
# MAIN PROGRAM LOOP
# =============================================================================
def main():
    """
    This is the main function that runs the entire program.
    It shows the menu and keeps running until the user chooses to exit.
    """

    # Print the program header once at the start
    print_header()
    print("\n  Welcome to the Sales Data Analysis System.")
    print("  Follow the menu steps in order (1 → 2 → 3 → 4 → 5 → 6).")

    # Keep the program running in a loop until the user exits
    while True:

        # Show the menu
        print_menu()

        # Ask the user to pick an option
        choice = input("  Enter your choice: ").strip()

        # Match the choice to the correct function
        if choice == "1":
            step_load()

        elif choice == "2":
            step_clean()

        elif choice == "3":
            step_detect_and_revenue()

        elif choice == "4":
            step_analyze()

        elif choice == "5":
            step_charts()

        elif choice == "6":
            step_export()

        elif choice == "0":
            # Exit the program
            print("\n  Thank you for using the Sales Data Analysis System.")
            print("  Goodbye!\n")
            break   # break exits the while loop and ends the program

        else:
            # The user typed something that is not in the menu
            print("\n  Invalid choice. Please enter a number from the menu.")


# --- Run the program ---
# This line means: only run main() if this file is executed directly.
# If another file imports main.py, main() will NOT run automatically.
if __name__ == "__main__":
    main()
