# data_cleaner.py
# Cleans the loaded DataFrame so it is safe to analyze.
# Handles missing values, duplicates, currencies, date formats,
# and works efficiently on both tiny and very large files.

import pandas as pd   # pandas for working with the data table
import re             # re (regular expressions) helps us find patterns in text


def _clean_currency(value):
    """
    Removes currency symbols and formatting from a single value
    so it can be converted to a number.

    Examples:
      "$1,234.56"  →  1234.56
      "€ 500"      →  500.0
      "1.200,50"   →  1200.50   (European format with dot as thousands separator)
      "1,200.50"   →  1200.50   (US format)
      "abc"        →  NaN       (not a number at all)
    """

    # If the value is already a number, return it as-is
    if isinstance(value, (int, float)):
        return value

    # Convert to string so we can process it
    text = str(value).strip()

    # Remove common currency symbols and whitespace
    # re.sub() replaces anything matching the pattern with ""
    text = re.sub(r"[$€£¥₹₩₦₺₽\s]", "", text)

    # Handle European number format: "1.200,50" → "1200.50"
    # In European format: dot = thousands separator, comma = decimal
    # We detect this if there is a dot before a comma
    if re.search(r"\d\.\d{3},\d", text):
        text = text.replace(".", "")   # remove thousands dot
        text = text.replace(",", ".")  # make comma the decimal point

    else:
        # Handle US/standard format: remove commas used as thousands separators
        # "1,200.50" → "1200.50"
        text = text.replace(",", "")

    # Try to convert the cleaned text to a float number
    try:
        return float(text)
    except ValueError:
        # If it still cannot be converted, return NaN (Not a Number)
        return float("nan")


def _try_parse_dates(series):
    """
    Tries multiple date formats on a pandas Series (column).
    Returns a datetime Series if any format works, otherwise returns None.

    Handles formats like:
      2024-01-15      (ISO standard)
      01/15/2024      (US format)
      15/01/2024      (European format)
      15-Jan-2024     (written month)
      January 15 2024 (full written)
      20240115        (compact)
    """

    # List of date formats to try, from most common to least common
    formats = [
        "%Y-%m-%d",       # 2024-01-15
        "%d/%m/%Y",       # 15/01/2024  European
        "%m/%d/%Y",       # 01/15/2024  US
        "%Y/%m/%d",       # 2024/01/15
        "%d-%m-%Y",       # 15-01-2026
        "%m-%d-%Y",       # 01-15-2026
        "%d-%b-%Y",       # 15-Jan-2026
        "%d %B %Y",       # 15 January 2026
        "%B %d %Y",       # January 15 2026
        "%b %d, %Y",      # Jan 15, 2026
        "%Y%m%d",         # 20240115  compact
        "%d/%m/%y",       # 15/01/24  short year
        "%m/%d/%y",       # 01/15/24  short year US
    ]

    for fmt in formats:
        try:
            # errors="raise" means: fail immediately if any value does not match
            converted = pd.to_datetime(series, format=fmt, errors="raise")
            return converted   # worked — return the converted column
        except Exception:
            continue           # did not work — try the next format

    # None of the specific formats worked — try pandas' automatic detection
    try:
        converted = pd.to_datetime(series, infer_datetime_format=True, errors="coerce")
        # coerce means: turn bad values into NaT instead of crashing
        # Only accept this if at least 50% of values parsed successfully
        if converted.notna().mean() >= 0.5:
            return converted
    except Exception:
        pass

    # Nothing worked — return None to signal failure
    return None


def clean_data(df):
    """
    Cleans the DataFrame in careful steps.
    Works correctly on any size file from 100 rows to 1 million+ rows.

    Steps performed:
      1.  Standardise column names
      2.  Strip whitespace from text values
      3.  Remove completely empty rows
      4.  Remove exact duplicate rows
      5.  Clean currency symbols from numeric-looking columns
      6.  Convert numeric columns properly
      7.  Parse date columns using multiple formats
      8.  Fill missing numeric values with the median
      9.  Fill missing text values with "Unknown"
      10. Print a cleaning summary
    """

    # Save the original count so we can report how many rows were removed
    original_count = len(df)

    print("\n  Cleaning data...")

    # --- Step 1: Standardise column names ---
    # Convert all names to lowercase and replace spaces with underscores
    # Example: "Product Name" → "product_name"
    # Also remove any other special characters that could cause problems
    df.columns = (
        df.columns
        .str.strip()                          # remove leading/trailing spaces
        .str.lower()                          # make lowercase
        .str.replace(r"[^\w]", "_", regex=True)  # replace non-word chars with _
        .str.replace(r"_+", "_", regex=True)  # collapse multiple underscores
        .str.strip("_")                        # remove leading/trailing underscores
    )

    # --- Step 2: Strip whitespace from all text (object) columns ---
    # A cell containing "  Laptop  " becomes "Laptop"
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].str.strip()
            # Replace empty strings "" with NaN so they are treated as missing
            df[col] = df[col].replace("", pd.NA)

    # --- Step 3: Remove completely empty rows ---
    # A row where every single cell is empty has no useful information
    before = len(df)
    df = df.dropna(how="all")
    empty_removed = before - len(df)

    # --- Step 4: Remove exact duplicate rows ---
    # Keep only the first occurrence of any duplicated row
    before = len(df)
    df = df.drop_duplicates()
    dupes_removed = before - len(df)

    # --- Step 5: Clean currency symbols from columns that look numeric ---
    # We check text columns to see if their values contain numbers with symbols
    for col in df.columns:
        if df[col].dtype == object:

            # Take a sample of non-null values (up to 50) to test with
            sample = df[col].dropna().head(50)

            if len(sample) == 0:
                continue

            # Apply the currency cleaner to the sample
            cleaned_sample = sample.apply(_clean_currency)

            # If more than 70% of the sample converted successfully to numbers,
            # treat the whole column as numeric and clean it
            success_rate = cleaned_sample.notna().mean()
            if success_rate >= 0.7:
                df[col] = df[col].apply(_clean_currency)
                print(f"  Currency cleaned : '{col}'")

    # --- Step 6: Convert columns that should be numeric ---
    # After currency cleaning, some columns are still stored as text
    # pd.to_numeric() converts them; errors="coerce" turns bad values into NaN
    for col in df.columns:
        if df[col].dtype == object:
            converted = pd.to_numeric(df[col], errors="coerce")
            # Only switch to numeric if at least 70% of values converted fine
            if converted.notna().mean() >= 0.7:
                df[col] = converted
                print(f"  Converted to numeric : '{col}'")

    # --- Step 7: Parse date columns ---
    # We try to find and convert any column that looks like it contains dates
    for col in df.columns:
        if df[col].dtype == object:
            # Only attempt date parsing if the column name sounds date-related
            # OR if the values look like dates (contain digits and separators)
            col_lower = col.lower()
            name_suggests_date = any(word in col_lower for word in
                                     ["date", "time", "day", "month", "year",
                                      "order", "invoice", "sale", "period"])

            # Check a small sample to see if values look like dates
            sample = df[col].dropna().head(20).astype(str)
            looks_like_date = sample.str.match(
                r"\d{1,4}[\-/\.]\d{1,2}[\-/\.]\d{1,4}"
            ).mean() >= 0.5

            if name_suggests_date or looks_like_date:
                result = _try_parse_dates(df[col])
                if result is not None:
                    df[col] = result
                    print(f"  Parsed as datetime   : '{col}'")

    # --- Step 8: Fill missing numeric values with the median ---
    # Median is more robust than mean — not pulled by extreme outliers
    for col in df.columns:
        if df[col].dtype in ["int64", "float64", "Int64", "Float64"]:
            if df[col].isna().any():   # only act if there are missing values
                median_val = df[col].median()
                df[col] = df[col].fillna(median_val)

    # --- Step 9: Fill missing text values with "Unknown" ---
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].fillna("Unknown")

    # Also fill any remaining NaT in datetime columns with "Unknown" approach:
    # we leave datetime NaT as-is — monthly_revenue() handles those with dropna()

    # --- Step 10: Print a cleaning summary ---
    final_count  = len(df)
    total_removed = original_count - final_count

    print(f"\n  --- Cleaning Summary ---")
    print(f"  Original rows      : {original_count:,}")
    print(f"  Empty rows removed : {empty_removed:,}")
    print(f"  Duplicate rows removed : {dupes_removed:,}")
    print(f"  Total rows removed : {total_removed:,}")
    print(f"  Remaining rows     : {final_count:,}")

    return df


# Run a quick test when this file is executed directly
if __name__ == "__main__":
    file_path = input("Enter the CSV file path to test cleaning: ").strip()

    try:
        df = pd.read_csv(file_path, low_memory=False)
        cleaned = clean_data(df)
        print("\n  --- Cleaned Data (First 5 Rows) ---")
        print(cleaned.head())
    except FileNotFoundError:
        print("  File not found. Please check the path and try again.")
