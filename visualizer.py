# visualizer.py
# This module creates charts and graphs from the sales data using Matplotlib.

import matplotlib.pyplot as plt  # matplotlib is the library we use to draw charts
import os                        # os helps us work with folders and file paths


# --- Output folder where all charts will be saved ---
CHARTS_FOLDER = "output/charts"


def make_charts_folder():
    """
    This small helper function makes sure the output/charts folder exists.
    If the folder already exists, nothing happens.
    If it does not exist, it creates it.
    """
    # os.makedirs creates the folder and any missing parent folders
    # exist_ok=True means: do not raise an error if the folder already exists
    os.makedirs(CHARTS_FOLDER, exist_ok=True)


def plot_revenue_histogram(df):
    """
    This function draws a histogram of the Revenue column.

    A histogram shows how revenue values are distributed —
    for example, how many sales were between 0-100, 100-200, and so on.

    df : the DataFrame that already has a 'revenue' column (from analyze_sales)
    """

    print("\n--- Drawing Revenue Distribution Histogram ---")

    # --- Step 1: Make sure the revenue column exists ---
    if "revenue" not in df.columns:
        print("  Revenue column not found. Please run analyze_sales() first.")
        return

    # --- Step 2: Drop empty revenue values ---
    # We remove NaN (missing) values so the chart has no gaps or errors
    clean_revenue = df["revenue"].dropna()

    # --- Step 3: Create a new figure (the blank canvas for our chart) ---
    # figsize sets the width and height of the chart in inches
    plt.figure(figsize=(10, 6))

    # --- Step 4: Draw the histogram ---
    # clean_revenue : the data we want to plot
    # bins=30       : divide the data into 30 equal-width groups (bars)
    #                 more bins = more detail, fewer bins = simpler view
    # color         : the fill color of the bars
    # edgecolor     : the border color around each bar (makes them easier to read)
    # alpha         : transparency of the bars (0.0 = invisible, 1.0 = solid)
    plt.hist(
        clean_revenue,
        bins=30,
        color="steelblue",
        edgecolor="white",
        alpha=0.85
    )

    # --- Step 5: Add a title to the chart ---
    # fontsize sets how big the title text is
    # fontweight="bold" makes the title text bold
    # pad adds spacing between the title and the chart
    plt.title(
        "Revenue Distribution",
        fontsize=16,
        fontweight="bold",
        pad=15
    )

    # --- Step 6: Add a label to the X-axis (horizontal axis) ---
    # The X-axis shows the revenue value ranges
    plt.xlabel(
        "Revenue",
        fontsize=13
    )

    # --- Step 7: Add a label to the Y-axis (vertical axis) ---
    # The Y-axis shows how many records fall in each revenue range
    plt.ylabel(
        "Number of Records",
        fontsize=13
    )

    # --- Step 8: Add a grid to make the chart easier to read ---
    # axis="y"    : only draw horizontal grid lines (behind the bars)
    # linestyle   : "--" means dashed lines
    # alpha       : 0.6 makes the grid lines slightly transparent
    plt.grid(
        axis="y",
        linestyle="--",
        alpha=0.6
    )

    # --- Step 9: Make sure the chart layout looks clean ---
    # tight_layout() automatically adjusts spacing so nothing is cut off
    plt.tight_layout()

    # --- Step 10: Save the chart as an image file ---
    # This saves the chart to the output/charts folder before showing it
    make_charts_folder()
    save_path = os.path.join(CHARTS_FOLDER, "revenue_histogram.png")
    plt.savefig(save_path, dpi=150)  # dpi=150 makes the saved image high quality
    print(f"  Chart saved to: {save_path}")

    # --- Step 11: Show the chart on screen ---
    # plt.show() opens a window displaying the chart
    # Everything above just built the chart — this line is what displays it
    plt.show()

    # --- Step 12: Close the figure to free up memory ---
    # After showing, we close the figure so it does not stay open in the background
    plt.close()

    print("  Histogram displayed successfully.")


# Run a quick test when this file is executed directly
if __name__ == "__main__":
    import pandas as pd

    # Ask the user for a CSV file path
    file_path = input("Enter the CSV file path to test the histogram: ")

    try:
        # Load the file
        df = pd.read_csv(file_path)

        # Clean up column names (same as data_cleaner.py does)
        df.columns = df.columns.str.lower().str.replace(" ", "_")

        # Try to find quantity and price columns to create revenue
        # This is a simple version just for testing
        if "revenue" not in df.columns:
            print("  No 'revenue' column found. Attempting to create one...")

            # Look for common quantity and price column names
            qty_col   = next((c for c in df.columns if c in ["quantity", "qty", "units", "sold"]), None)
            price_col = next((c for c in df.columns if c in ["price", "unit_price", "selling_price", "amount"]), None)

            if qty_col and price_col:
                df[qty_col]   = pd.to_numeric(df[qty_col],   errors="coerce")
                df[price_col] = pd.to_numeric(df[price_col], errors="coerce")
                df["revenue"] = df[qty_col] * df[price_col]
                print("  Revenue column created.")
            else:
                print("  Could not find quantity or price columns. Please check your CSV.")
                exit()

        # Draw the histogram
        plot_revenue_histogram(df)

    except FileNotFoundError:
        print("File not found. Please check the path and try again.")


def plot_monthly_revenue_line(monthly_df):
    """
    This function draws a line chart showing total revenue for each month.

    A line chart is perfect for showing trends over time —
    for example, whether revenue is going up or down month by month.

    monthly_df : the DataFrame returned by monthly_revenue() in analyzer.py
                 It must have 'year_month' and 'total_revenue' columns.
    """

    print("\n--- Drawing Monthly Revenue Line Chart ---")

    # --- Step 1: Check that the required columns exist ---
    if "year_month" not in monthly_df.columns or "total_revenue" not in monthly_df.columns:
        print("  Required columns not found. Please run monthly_revenue() first.")
        return

    # --- Step 2: Get the month labels for the X-axis ---
    # These are strings like "2024-01", "2024-02", etc.
    months = monthly_df["year_month"]

    # --- Step 3: Get the revenue values for the Y-axis ---
    revenue = monthly_df["total_revenue"]

    # --- Step 4: Create a new figure (blank canvas) ---
    # figsize=(12, 6) makes the chart wide enough so month labels don't overlap
    plt.figure(figsize=(12, 6))

    # --- Step 5: Draw the line chart ---
    # months        : values along the X-axis (horizontal)
    # revenue       : values along the Y-axis (vertical)
    # color         : the color of the line
    # linewidth     : how thick the line is (2.5 is a clear, visible thickness)
    # marker="o"    : puts a small circle dot at each data point on the line
    # markersize    : how big each dot marker is
    # markerfacecolor : the fill color inside each dot marker
    # markeredgecolor : the border color around each dot marker
    # markeredgewidth : how thick the border around each dot is
    plt.plot(
        months,
        revenue,
        color="steelblue",
        linewidth=2.5,
        marker="o",
        markersize=7,
        markerfacecolor="white",
        markeredgecolor="steelblue",
        markeredgewidth=2
    )

    # --- Step 6: Add a shaded area below the line ---
    # fill_between() fills the space between the line and the X-axis
    # alpha=0.15 makes the shading very light so it does not distract
    # This makes it easier to see the overall trend at a glance
    plt.fill_between(
        months,
        revenue,
        alpha=0.15,
        color="steelblue"
    )

    # --- Step 7: Add a title ---
    plt.title(
        "Monthly Revenue Trend",
        fontsize=16,
        fontweight="bold",
        pad=15
    )

    # --- Step 8: Add X-axis label ---
    # The X-axis shows months so we label it "Month"
    plt.xlabel(
        "Month",
        fontsize=13
    )

    # --- Step 9: Add Y-axis label ---
    # The Y-axis shows revenue amounts
    plt.ylabel(
        "Total Revenue",
        fontsize=13
    )

    # --- Step 10: Rotate the month labels on the X-axis ---
    # By default, labels are horizontal and overlap each other
    # rotation=45 tilts them 45 degrees so they are readable
    # ha="right" means "horizontal alignment = right"
    # This anchors the rotated text neatly below each tick mark
    plt.xticks(
        rotation=45,
        ha="right",
        fontsize=10
    )

    # --- Step 11: Add a grid to make values easier to read ---
    # axis="y"   : only horizontal grid lines (behind the chart)
    # linestyle  : "--" means dashed lines
    # alpha      : 0.6 makes the grid slightly transparent
    plt.grid(
        axis="y",
        linestyle="--",
        alpha=0.6
    )

    # --- Step 12: Add a small value label above each dot marker ---
    # This lets the user see the exact revenue for each month
    for index, row in monthly_df.iterrows():
        plt.text(
            row["year_month"],          # X position: the month label
            row["total_revenue"],       # Y position: the revenue value
            f"{row['total_revenue']:,.0f}",  # text to show (no decimals, with commas)
            ha="center",                # center the text horizontally on the dot
            va="bottom",               # place the text just above the dot
            fontsize=8,
            color="dimgray"
        )

    # --- Step 13: Clean up the layout so nothing is cut off ---
    plt.tight_layout()

    # --- Step 14: Save the chart as an image file ---
    make_charts_folder()
    save_path = os.path.join(CHARTS_FOLDER, "monthly_revenue_line.png")
    plt.savefig(save_path, dpi=150)  # dpi=150 gives a high quality saved image
    print(f"  Chart saved to: {save_path}")

    # --- Step 15: Show the chart on screen ---
    plt.show()

    # --- Step 16: Close the figure to free memory ---
    plt.close()

    print("  Line chart displayed successfully.")


def plot_top_products_bar(top_products_df):
    """
    This function draws a horizontal bar chart showing the Top 10 products
    ranked by total revenue.

    A horizontal bar chart is perfect for product comparisons because
    product names can be long — placing them on the Y-axis gives them
    plenty of room to display cleanly.

    top_products_df : the DataFrame returned by top_selling_products() in analyzer.py
                      It must have a product name column and 'total_revenue' column.
    """

    print("\n--- Drawing Top 10 Products Bar Chart ---")

    # --- Step 1: Check that the DataFrame has the revenue column ---
    if "total_revenue" not in top_products_df.columns:
        print("  'total_revenue' column not found. Please run top_selling_products() first.")
        return

    # --- Step 2: Take only the Top 10 rows ---
    # The DataFrame is already sorted by revenue (highest first) from top_selling_products()
    # .head(10) gives us the first 10 rows which are the top 10 by revenue
    top10 = top_products_df.head(10).copy()

    # --- Step 3: Find the product column name ---
    # The first column in the grouped DataFrame is always the product column
    # We use .columns[0] to get its name dynamically instead of hardcoding it
    product_col = top10.columns[0]

    # --- Step 4: Reverse the row order ---
    # By default the highest value would appear at the bottom of the chart
    # iloc[::-1] flips the rows so the highest revenue bar appears at the TOP
    top10 = top10.iloc[::-1]

    # --- Step 5: Get product names and revenue values as separate lists ---
    product_names = top10[product_col].tolist()   # list of product name strings
    revenue_values = top10["total_revenue"].tolist()  # list of revenue numbers

    # --- Step 6: Create a new figure (blank canvas) ---
    # figsize=(12, 7) makes the chart tall enough to show 10 bars with spacing
    plt.figure(figsize=(12, 7))

    # --- Step 7: Draw the horizontal bars ---
    # barh() draws horizontal bars (h = horizontal)
    # product_names  : Y-axis labels (one per bar)
    # revenue_values : X-axis values (the length of each bar)
    # color          : fill color of each bar
    # edgecolor      : border color around each bar
    # height         : thickness of each bar (0.6 leaves space between bars)
    bars = plt.barh(
        product_names,
        revenue_values,
        color="steelblue",
        edgecolor="white",
        height=0.6
    )

    # --- Step 8: Add value labels at the end of each bar ---
    # We loop through each bar and write its revenue value just past the bar end
    for bar in bars:
        # bar.get_width() gives us the revenue value (the length of the bar)
        bar_value = bar.get_width()

        # bar.get_y() + bar.get_height() / 2 finds the vertical center of the bar
        bar_center_y = bar.get_y() + bar.get_height() / 2

        # plt.text() places the label on the chart
        # bar_value + small_offset : positions the text just to the right of the bar
        # bar_center_y             : vertically centered on the bar
        # va="center"              : vertical alignment = center
        # ha="left"                : horizontal alignment = left (text starts after bar)
        # fontsize=9               : small enough to fit without overlapping
        plt.text(
            bar_value + (max(revenue_values) * 0.01),  # small gap after the bar end
            bar_center_y,
            f"{bar_value:,.0f}",    # format: commas, no decimal places
            va="center",
            ha="left",
            fontsize=9,
            color="dimgray"
        )

    # --- Step 9: Add a title ---
    plt.title(
        "Top 10 Products by Revenue",
        fontsize=16,
        fontweight="bold",
        pad=15
    )

    # --- Step 10: Add X-axis label ---
    # The X-axis shows revenue amounts (the bar lengths)
    plt.xlabel(
        "Total Revenue",
        fontsize=13
    )

    # --- Step 11: Add Y-axis label ---
    # The Y-axis shows product names
    plt.ylabel(
        "Product",
        fontsize=13
    )

    # --- Step 12: Add a vertical grid (behind the bars) ---
    # axis="x" draws vertical grid lines that help read bar lengths
    plt.grid(
        axis="x",
        linestyle="--",
        alpha=0.6
    )

    # --- Step 13: Push the X-axis limit slightly right ---
    # This creates extra space after the longest bar so labels are not cut off
    # max(revenue_values) * 1.15 adds 15% extra space to the right
    plt.xlim(0, max(revenue_values) * 1.15)

    # --- Step 14: Clean up layout so nothing is cut off ---
    plt.tight_layout()

    # --- Step 15: Save the chart as an image file ---
    make_charts_folder()
    save_path = os.path.join(CHARTS_FOLDER, "top10_products_bar.png")
    plt.savefig(save_path, dpi=150)  # dpi=150 gives a high-quality saved image
    print(f"  Chart saved to: {save_path}")

    # --- Step 16: Show the chart on screen ---
    plt.show()

    # --- Step 17: Close the figure to free memory ---
    plt.close()

    print("  Bar chart displayed successfully.")


def plot_revenue_pie_chart(top_products_df):
    """
    This function draws a pie chart showing each top product's share
    of total revenue.

    The Top 5 products each get their own slice.
    All remaining products are combined into one single "Others" slice.

    top_products_df : the DataFrame returned by top_selling_products() in analyzer.py
                      It must have a product name column and 'total_revenue' column.
    """

    print("\n--- Drawing Revenue Share Pie Chart ---")

    # --- Step 1: Check that the revenue column exists ---
    if "total_revenue" not in top_products_df.columns:
        print("  'total_revenue' column not found. Please run top_selling_products() first.")
        return

    # --- Step 2: Find the product column name ---
    # The first column in the grouped DataFrame is always the product column
    product_col = top_products_df.columns[0]

    # --- Step 3: Separate Top 5 products from the rest ---
    # .head(5) gives us the first 5 rows (already sorted highest revenue first)
    top5 = top_products_df.head(5).copy()

    # .tail() with a negative number skips the first 5 and gives us everything after
    # This is all the "other" products beyond the top 5
    rest = top_products_df.iloc[5:]

    # --- Step 4: Get labels and values for the Top 5 slices ---
    # labels is the list of product names shown in the legend
    labels = top5[product_col].tolist()

    # values is the list of revenue amounts for each top 5 product
    values = top5["total_revenue"].tolist()

    # --- Step 5: Calculate the "Others" slice ---
    # Add up the total revenue of all products beyond the top 5
    others_total = rest["total_revenue"].sum()

    # Only add the "Others" slice if there are actually products beyond the top 5
    if others_total > 0:
        labels.append("Others")       # add "Others" as the last label
        values.append(others_total)   # add the combined revenue as the last value

    # --- Step 6: Define slice colors ---
    # We use a list of colors — one for each slice
    # The last color (lightgray) is for the "Others" slice
    colors = [
        "#4C72B0",   # dark blue
        "#55A868",   # green
        "#C44E52",   # red
        "#8172B2",   # purple
        "#CCB974",   # golden yellow
        "#d3d3d3"    # light gray for "Others"
    ]

    # --- Step 7: Create the figure ---
    # figsize=(10, 7) gives enough space for the chart and the legend
    plt.figure(figsize=(10, 7))

    # --- Step 8: Draw the pie chart ---
    # values       : the revenue numbers — determines how large each slice is
    # labels       : None here because we use a separate legend instead
    # colors       : the color list we defined above
    # autopct      : shows percentages on each slice
    #                "%.1f%%" means: show 1 decimal place followed by a % sign
    # startangle   : rotates the chart so the first slice starts at the top (90°)
    # pctdistance  : how far from the center the percentage text is placed
    #                0.82 places it near the outer edge of each slice
    # wedgeprops   : extra styling for each slice
    #                "edgecolor": "white" adds a white border between slices
    #                "linewidth": 2 makes the border visible
    wedges, texts, autotexts = plt.pie(
        values,
        labels=None,
        colors=colors[:len(values)],
        autopct="%.1f%%",
        startangle=90,
        pctdistance=0.82,
        wedgeprops={"edgecolor": "white", "linewidth": 2}
    )

    # --- Step 9: Style the percentage text inside each slice ---
    # We loop through each percentage label and make it bold and white
    for autotext in autotexts:
        autotext.set_fontsize(10)
        autotext.set_fontweight("bold")
        autotext.set_color("white")

    # --- Step 10: Add a legend outside the pie chart ---
    # The legend shows which color belongs to which product
    # loc="center left"   : place the legend on the left side
    # bbox_to_anchor      : (x, y) shifts the legend outside the chart area
    # title               : a small heading above the legend
    plt.legend(
        wedges,
        labels,
        title="Products",
        loc="center left",
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=10
    )

    # --- Step 11: Add a title ---
    plt.title(
        "Revenue Share by Top 5 Products",
        fontsize=16,
        fontweight="bold",
        pad=20
    )

    # --- Step 12: Clean up layout ---
    # We pass rect=(0, 0, 0.85, 1) to leave room for the legend on the right
    plt.tight_layout(rect=(0, 0, 0.85, 1))

    # --- Step 13: Save the chart ---
    make_charts_folder()
    save_path = os.path.join(CHARTS_FOLDER, "revenue_pie_chart.png")
    plt.savefig(save_path, dpi=150)
    print(f"  Chart saved to: {save_path}")

    # --- Step 14: Show the chart on screen ---
    plt.show()

    # --- Step 15: Close the figure to free memory ---
    plt.close()

    print("  Pie chart displayed successfully.")
