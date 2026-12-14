
import pandas as pd


def analyze_types(df):

    results = []

    identifier_keywords = [
        "id", "code", "phone", "mobile",
        "postal", "zip", "roll", "registration"
    ]

    date_keywords = [
        "date", "time", "dob", "birth"
    ]

    for column in df.columns:

        series = df[column]
        current_type = str(series.dtype)

        if current_type != "object" and not pd.api.types.is_string_dtype(series):
            continue

        values = series.dropna().astype(str).str.strip()
        values = values[values != ""]

        if values.empty:
            continue

        column_name = column.lower()

        is_identifier = any(
            word in column_name
            for word in identifier_keywords
        )

        is_date_column = any(
            word in column_name
            for word in date_keywords
        )

        # Avoid converting identifiers into numbers
        if is_identifier:
            continue

        # Check date-like columns first
        if is_date_column:

            converted = pd.to_datetime(
                values,
                errors="coerce"
            )

            success_rate = converted.notna().mean() * 100

            if success_rate >= 80:

                results.append({
                    "Column": column,
                    "Current Type": current_type,
                    "Suggested Type": "Date / DateTime",
                    "Convertible Values (%)": round(
                        success_rate, 2
                    )
                })

            continue

        # Check numeric-like text columns
        converted = pd.to_numeric(
            values,
            errors="coerce"
        )

        success_rate = converted.notna().mean() * 100

        if success_rate >= 90:

            results.append({
                "Column": column,
                "Current Type": current_type,
                "Suggested Type": "Numeric",
                "Convertible Values (%)": round(
                    success_rate, 2
                )
            })

    return pd.DataFrame(results)
