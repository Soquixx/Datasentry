
import pandas as pd


def clean_dataset(
    df,
    remove_duplicates=False,
    trim_whitespace=False,
    case_columns=None,
    case_strategy="Keep unchanged",
    missing_strategy="Leave unchanged",
    date_columns=None,
    numeric_columns=None
):
    # Always work on a copy
    cleaned = df.copy()
    log = []

    case_columns = case_columns or []
    date_columns = date_columns or []
    numeric_columns = numeric_columns or []

    # 1. Remove duplicate rows
    if remove_duplicates:
        before = len(cleaned)
        cleaned = cleaned.drop_duplicates()
        removed = before - len(cleaned)

        log.append({
            "Operation": "Remove duplicates",
            "Affected Records": removed
        })

    # 2. Trim whitespace
    if trim_whitespace:

        text_columns = cleaned.select_dtypes(
            include=["object", "string"]
        ).columns

        affected = 0

        for column in text_columns:
            values = cleaned[column].dropna().astype(str)
            affected += int(
                values.ne(values.str.strip()).sum()
            )

            cleaned[column] = cleaned[column].apply(
                lambda x: x.strip() if isinstance(x, str) else x
            )

        log.append({
            "Operation": "Trim whitespace",
            "Affected Records": affected
        })

    # 3. Normalize selected text columns
    for column in case_columns:

        if column not in cleaned.columns:
            continue

        if case_strategy == "Keep unchanged":
            continue

        if case_strategy == "Lowercase":
            cleaned[column] = cleaned[column].apply(
                lambda x: x.lower() if isinstance(x, str) else x
            )

        elif case_strategy == "Title Case":
            cleaned[column] = cleaned[column].apply(
                lambda x: x.title() if isinstance(x, str) else x
            )

        elif case_strategy == "Uppercase":
            cleaned[column] = cleaned[column].apply(
                lambda x: x.upper() if isinstance(x, str) else x
            )

        log.append({
            "Operation": f"{case_strategy}: {column}",
            "Affected Records": int(cleaned[column].notna().sum())
        })

    # 4. Handle missing values
    if missing_strategy == "Drop rows with missing values":

        before = len(cleaned)
        cleaned = cleaned.dropna()

        log.append({
            "Operation": "Drop rows with missing values",
            "Affected Records": before - len(cleaned)
        })

    elif missing_strategy == "Fill numeric with median and text with mode":

        identifier_keywords = [
            "id", "code", "phone", "mobile",
            "postal", "zip", "roll", "registration"
        ]

        filled = 0

        for column in cleaned.columns:

            if not cleaned[column].isna().any():
                continue

            name = column.lower()

            # Do not automatically fill identifier columns
            if any(word in name for word in identifier_keywords):
                continue

            if pd.api.types.is_numeric_dtype(cleaned[column]):

                median = cleaned[column].median()

                if pd.notna(median):
                    count = int(cleaned[column].isna().sum())
                    cleaned[column] = cleaned[column].fillna(median)
                    filled += count

            else:

                mode = cleaned[column].mode(dropna=True)

                if not mode.empty:
                    count = int(cleaned[column].isna().sum())
                    cleaned[column] = cleaned[column].fillna(mode.iloc[0])
                    filled += count

        log.append({
            "Operation": "Fill missing values",
            "Affected Records": filled
        })

    # 5. Convert selected columns to dates
    for column in date_columns:

        if column in cleaned.columns:

            before = cleaned[column].notna().sum()

            converted = pd.to_datetime(
                cleaned[column],
                errors="coerce"
            )

            cleaned[column] = converted

            failed = int(before - converted.notna().sum())

            log.append({
                "Operation": f"Convert to datetime: {column}",
                "Affected Records": int(converted.notna().sum()),
                "Conversion Failures": failed
            })

    # 6. Convert selected columns to numeric
    for column in numeric_columns:

        if column in cleaned.columns:

            before = cleaned[column].notna().sum()

            converted = pd.to_numeric(
                cleaned[column],
                errors="coerce"
            )

            cleaned[column] = converted

            failed = int(before - converted.notna().sum())

            log.append({
                "Operation": f"Convert to numeric: {column}",
                "Affected Records": int(converted.notna().sum()),
                "Conversion Failures": failed
            })

    return cleaned, pd.DataFrame(log)
