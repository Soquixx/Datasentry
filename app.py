
import streamlit as st
import pandas as pd

from modules.profiler import profile_dataset
from modules.quality import analyze_quality
from modules.anomaly import analyze_anomalies

st.set_page_config(
    page_title="DataSentry",
    page_icon="🔍",
    layout="wide"
)

st.title("DataSentry")
st.caption("Know your data before you trust your data.")

st.divider()

st.subheader("Upload your dataset")

uploaded_file = st.file_uploader(
    "Choose a CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        df = pd.read_csv(uploaded_file)

        if df.empty:
            st.warning("The uploaded CSV contains no records.")
            st.stop()

        st.success("Dataset uploaded successfully!")

        result = profile_dataset(df)

        st.subheader("Dataset Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Rows", result["rows"])
        col2.metric("Total Columns", result["columns"])
        col3.metric("Duplicate Rows", result["duplicates"])
        col4.metric("Missing Values", result["missing_total"])

        st.caption(
            f"Memory usage: {result['memory']} KB"
        )

        st.divider()

        st.subheader("Column Analysis")
        st.dataframe(
            result["profile"],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Dataset Preview")

        st.dataframe(
            df.head(10),
            use_container_width=True
        )
        # DATA QUALITY ANALYSIS

        st.divider()
        st.header("Data Quality Analysis")

        quality = analyze_quality(df)

        st.subheader("Missing Value Analysis")

        col1, col2 = st.columns(2)

        col1.metric(
            "Rows with Missing Values",
            quality["missing_row_count"]
        )

        col2.metric(
            "Duplicate Records",
            quality["duplicate_count"]
        )

        if not quality["missing"].empty:

            st.write("### Missing Values by Column")

            st.dataframe(
                quality["missing"],
                use_container_width=True,
                hide_index=True
            )

            st.write("### Records with Missing Values")

            st.dataframe(
                quality["missing_rows"].head(20),
                use_container_width=True
            )

        else:
            st.success("No missing values detected!")

        st.divider()

        st.subheader("Duplicate Record Analysis")

        if quality["duplicate_count"] > 0:

            st.warning(
                f"{quality['duplicate_count']} duplicate rows detected."
            )

            st.dataframe(
                quality["duplicate_rows"].head(20),
                use_container_width=True
            )

        else:
            st.success("No duplicate rows detected!")

        
        # ANOMALY DETECTION

        st.divider()
        st.header("Anomaly & Inconsistency Detection")

        anomalies = analyze_anomalies(df)

        col1, col2 = st.columns(2)

        col1.metric(
            "Numerical Outliers",
            anomalies["outlier_count"]
        )

        col2.metric(
            "Columns with Formatting Issues",
            len(anomalies["formatting"])
        )

        # Numerical outliers

        st.subheader("Numerical Outlier Detection")

        if not anomalies["outliers"].empty:

            st.warning(
                f"{anomalies['outlier_count']} potential outliers detected."
            )

            st.dataframe(
                anomalies["outliers"],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.success("No numerical outliers detected.")

        # Formatting inconsistencies

        st.subheader("Text Formatting Inconsistencies")

        if not anomalies["formatting"].empty:

            st.dataframe(
                anomalies["formatting"],
                use_container_width=True,
                hide_index=True
            )

        else:
            st.success("No text formatting issues detected.")



    except pd.errors.EmptyDataError:
        st.error("The uploaded CSV is empty.")

    except UnicodeDecodeError:
        st.error("Unable to decode this file. Check its encoding.")

    except pd.errors.ParserError:
        st.error("Invalid CSV structure. Please check your file.")

    except Exception as e:
        st.error(f"Unable to process dataset: {e}")

else:
    st.info("Upload a CSV file to begin your data quality analysis.")
