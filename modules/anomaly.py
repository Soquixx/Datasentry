
import pandas as pd


def analyze_anomalies(df):

    data = df.copy()

    # 1. Numerical outlier detection using IQR
    numerical_outliers = []

    numeric_columns = data.select_dtypes(
        include="number"
    ).columns

    for column in numeric_columns:

        values = data[column].dropna()

        if len(values) < 4:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)

        iqr = q3 - q1

        if iqr == 0:
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        mask = (
            (data[column] < lower_bound) |
            (data[column] > upper_bound)
        )

        for index, value in data.loc[mask, column].items():

            numerical_outliers.append({
                "Row Index": index,
                "Column": column,
                "Value": value,
                "Lower Bound": round(lower_bound, 2),
                "Upper Bound": round(upper_bound, 2)
            })

    outliers_df = pd.DataFrame(numerical_outliers)

    # 2. Text formatting inconsistency detection
    formatting_issues = []

    text_columns = data.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:

        values = data[column].dropna().astype(str)

        whitespace_count = int(
            values.ne(values.str.strip()).sum()
        )

        normalized = values.str.strip().str.casefold()

        # Count normalized values with multiple original forms
        variants = pd.DataFrame({
            "Normalized": normalized,
            "Original": values
        })

        case_variant_groups = (
            variants.groupby("Normalized")["Original"]
            .nunique()
        )

        inconsistent_groups = int(
            (case_variant_groups > 1).sum()
        )

        if whitespace_count > 0 or inconsistent_groups > 0:

            formatting_issues.append({
                "Column": column,
                "Whitespace Issues": whitespace_count,
                "Case Inconsistency Groups": inconsistent_groups
            })

    formatting_df = pd.DataFrame(formatting_issues)

    return {
        "outliers": outliers_df,
        "outlier_count": len(outliers_df),
        "formatting": formatting_df
    }
