
import pandas as pd


def profile_dataset(df):
    rows, columns = df.shape

    missing_values = df.isnull().sum()
    missing_percentage = (missing_values / rows * 100).round(2)

    profile = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": missing_values.values,
        "Missing (%)": missing_percentage.values,
        "Unique Values": df.nunique().values
    })

    duplicate_count = df.duplicated().sum()

    return {
        "rows": rows,
        "columns": columns,
        "duplicates": int(duplicate_count),
        "missing_total": int(missing_values.sum()),
        "memory": round(df.memory_usage(deep=True).sum() / 1024, 2),
        "profile": profile
    }
