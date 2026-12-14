
import pandas as pd


def compare_datasets(original, cleaned):

    # Missing value counts
    original_missing = original.isna().sum()
    cleaned_missing = cleaned.isna().sum()

    # Compare common columns
    common_columns = original.columns.intersection(
        cleaned.columns
    )

    missing_changes = pd.DataFrame({
        "Column": common_columns,
        "Original Missing": [
            int(original_missing[col])
            for col in common_columns
        ],
        "Cleaned Missing": [
            int(cleaned_missing[col])
            for col in common_columns
        ]
    })

    missing_changes["Change"] = (
        missing_changes["Cleaned Missing"]
        - missing_changes["Original Missing"]
    )

    # Calculate missing value changes
    new_missing = int(
        missing_changes["Change"].clip(lower=0).sum()
    )

    missing_reduced = int(
        (-missing_changes["Change"]).clip(lower=0).sum()
    )

    # Detect data type changes
    dtype_changes = []

    for column in common_columns:

        before = str(original[column].dtype)
        after = str(cleaned[column].dtype)

        if before != after:

            dtype_changes.append({
                "Column": column,
                "Original Type": before,
                "Cleaned Type": after
            })

    dtype_df = pd.DataFrame(dtype_changes)

    # Duplicate analysis
    original_duplicates = int(original.duplicated().sum())
    cleaned_duplicates = int(cleaned.duplicated().sum())

    # Dataset comparison
    comparison = pd.DataFrame({
        "Metric": [
            "Total Rows",
            "Total Columns",
            "Missing Cells",
            "Duplicate Rows"
        ],
        "Original": [
            len(original),
            len(original.columns),
            int(original_missing.sum()),
            original_duplicates
        ],
        "Cleaned": [
            len(cleaned),
            len(cleaned.columns),
            int(cleaned_missing.sum()),
            cleaned_duplicates
        ]
    })

    return {
        "comparison": comparison,
        "dtype_changes": dtype_df,
        "missing_changes": missing_changes,
        "new_missing": new_missing,
        "missing_reduced": missing_reduced,
        "resolved_missing": missing_reduced,
        "rows_removed": len(original) - len(cleaned),
        "duplicates_reduced": (
            original_duplicates - cleaned_duplicates
        )
    }
