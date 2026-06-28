# data_loader.py
# Loads any CSV file robustly — handles large files, bad encodings,
# wrong separators, and gives friendly error messages.

import pandas as pd   # pandas reads and works with tabular data
import os             # os checks if the file path actually exists


def load_csv(file_path="C:\\Users\\Acer\\OneDrive\\Desktop\\Sales Data Analysis System\\data\\messy_sales_dataset.csv"):
    """
    Asks the user for a CSV file path, then loads it into a DataFrame.
    Handles common problems automatically:
      - File not found
      - Wrong separator (, ; | tab)
      - Bad text encoding
      - Completely empty file
      - Very large files (1 million+ rows)
    Returns the DataFrame on success, or None on failure.
    """

    # --- Step 1: Ask the user for the file path ---
    # strip() removes any accidental spaces the user may have typed
   # file_path = input("\n  Enter the CSV file path: ").strip()

    # --- Step 2: Remove surrounding quotes if the user copy-pasted the path ---
    # Some systems wrap paths in quotes, e.g. "data/sales.csv"
    # We strip those so pandas can open the file correctly
    file_path = file_path.strip('"').strip("'")

    # --- Step 3: Check if the file actually exists before opening it ---
    if not os.path.exists(file_path):
        print(f"\n  ERROR: File not found at '{file_path}'")
        print("  Please check the path and try again.")
        return None

    # --- Step 4: Check that the file has a .csv extension ---
    if not file_path.lower().endswith(".csv"):
        print("\n  WARNING: The file does not end in .csv")
        print("  Attempting to read it anyway...")

    # --- Step 5: Check if the file is completely empty (0 bytes) ---
    if os.path.getsize(file_path) == 0:
        print("\n  ERROR: The file is completely empty (0 bytes).")
        print("  Please choose a file that contains data.")
        return None

    # --- Step 6: Try to load the file ---
    # We try different separators because not all CSV files use commas.
    # Some use semicolons (;), pipes (|), or tabs (\t).
    # We also try different text encodings because files from different
    # countries or programs may use different character sets.

    # List of separators to try in order
    separators = [",", ";", "|", "\t"]

    # List of encodings to try in order
    # utf-8       : standard modern encoding
    # latin-1     : common in older European files
    # cp1252      : common in Windows files
    encodings = ["utf-8", "latin-1", "cp1252"]

    df = None  # will hold our loaded data once successful

    for encoding in encodings:
        for sep in separators:
            try:
                # low_memory=False lets pandas read the whole file before
                # deciding column types — prevents mixed-type warnings
                df = pd.read_csv(file_path, sep=sep,
                                 encoding=encoding, low_memory=False)

                # A successful load but with only 1 column usually means
                # we used the wrong separator — try the next one
                if df.shape[1] <= 1 and len(separators) > 1:
                    df = None
                    continue

                # If we reach here, loading worked — stop trying
                print(f"\n  File loaded using encoding='{encoding}', separator='{sep}'")
                break

            except UnicodeDecodeError:
                # This encoding did not work, try the next one
                continue
            except pd.errors.ParserError:
                # pandas could not parse this combination — try the next
                continue
            except Exception as e:
                # Any other unexpected error
                print(f"\n  Unexpected error while reading file: {e}")
                return None

        if df is not None:
            break  # stop the outer encoding loop too

    # --- Step 7: If nothing worked, report failure ---
    if df is None:
        print("\n  ERROR: Could not read the file.")
        print("  Make sure it is a valid CSV file with comma, semicolon,")
        print("  pipe, or tab separators.")
        return None

    # --- Step 8: Check if the loaded data is empty (has columns but no rows) ---
    if df.empty:
        print("\n  ERROR: The file has column headers but no data rows.")
        print("  Please use a file that contains actual data.")
        return None

    # --- Step 9: Display a summary of what was loaded ---
    row_count    = df.shape[0]
    column_count = df.shape[1]

    print("\n  --- File Summary ---")
    print(f"  Rows loaded    : {row_count:,}")   # comma separator for large numbers
    print(f"  Columns found  : {column_count}")
    print(f"  Column names   : {list(df.columns)}")

    # For large files, showing 5 rows is enough — avoid printing millions of lines
    print("\n  --- First 5 Rows ---")
    print(df.head())

    print("\n  --- Data Types ---")
    print(df.dtypes)

    # Friendly note for large files
    if row_count > 100_000:
        print(f"\n  Note: Large file detected ({row_count:,} rows).")
        print("  Processing may take a little longer than usual.")

    return df


# Run a quick test when this file is executed directly
if __name__ == "__main__":
    result = load_csv()
    if result is not None:
        print("\n  Load test passed successfully.")
