
import pandas as pd


def analyze_quality(df):

    # Work on a copy; never modify the original dataframe
    data = df.copy()

    # Treat empty and whitespace-only cells as missing
    data = data.replace(r"^\s*$", pd.NA, regex=True)

    # Missing value analysis
    missing = pd.DataFrame({
        "Column": data.columns,
        "Missing Values": data.isna().sum().values,
        "Missing (%)": (
            data.isna().mean().values * 100
        ).round(2),
    })

    missing = missing[
        missing["Missing Values"] > 0
    ].sort_values(
        "Missing (%)",
        ascending=False
    )

    # Rows containing at least one missing value
    missing_rows = data[data.isna().any(axis=1)]

    # Duplicate analysis
    duplicate_mask = data.duplicated(keep=False)
    duplicate_rows = data[duplicate_mask]

    duplicate_count = data.duplicated().sum()

    return {
        "missing": missing,
        "missing_rows": missing_rows,
        "missing_row_count": len(missing_rows),
        "duplicate_rows": duplicate_rows,
        "duplicate_count": int(duplicate_count),
        "duplicate_record_count": len(duplicate_rows)
    }
