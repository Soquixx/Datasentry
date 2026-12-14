
import pandas as pd


def compare_datasets(original, cleaned):

    original_missing = int(original.isna().sum().sum())
    cleaned_missing = int(cleaned.isna().sum().sum())

    original_duplicates = int(
        original.duplicated().sum()
    )

    cleaned_duplicates = int(
        cleaned.duplicated().sum()
    )

    common_columns = [
        col for col in original.columns
        if col in cleaned.columns
    ]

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

    comparison = pd.DataFrame({
        "Metric": [
            "Total Rows",
            "Total Columns",
            "Missing Values",
            "Duplicate Rows"
        ],
        "Original": [
            len(original),
            len(original.columns),
            original_missing,
            original_duplicates
        ],
        "Cleaned": [
            len(cleaned),
            len(cleaned.columns),
            cleaned_missing,
            cleaned_duplicates
        ]
    })

    return {
        "comparison": comparison,
        "dtype_changes": dtype_df,
        "rows_removed": len(original) - len(cleaned),
        "missing_reduced": original_missing - cleaned_missing,
        "duplicates_reduced": (
            original_duplicates - cleaned_duplicates
        )
    }
