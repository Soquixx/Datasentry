
import io
import hashlib
from pathlib import Path

import streamlit as st
import pandas as pd

from modules.profiler import profile_dataset
from modules.quality import analyze_quality
from modules.anomaly import analyze_anomalies
from modules.type_inference import analyze_types
from modules.cleaner import clean_dataset
from modules.comparison import compare_datasets


# PAGE CONFIGURATION

st.set_page_config(
    page_title="DataSentry Studio",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# THEME MANAGEMENT

if "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = True

header_left, header_right = st.columns(
    [5, 1],
    vertical_alignment="center"
)

with header_right:
    st.toggle(
        "Dark mode",
        key="dark_mode"
    )

dark_mode = st.session_state["dark_mode"]

if dark_mode:
    theme = """
    :root {
        color-scheme: dark;
        --bg: #101419;
        --surface: #191f27;
        --surface-hover: #222c37;
        --text: #edf2f7;
        --muted: #9ba7b4;
        --border: #2b3542;
        --accent: #42d6a4;
        --input-bg: #191f27;
    }
    """
else:
    theme = """
    :root {
        color-scheme: light;
        --bg: #f5f7fb;
        --surface: #ffffff;
        --surface-hover: #eef2f8;
        --text: #172033;
        --muted: #667085;
        --border: #e1e6ee;
        --accent: #2563eb;
        --input-bg: #ffffff;
    }
    """

css_path = Path(__file__).parent / "assets" / "style.css"
css = css_path.read_text(encoding="utf-8")

st.markdown(
    f"""
    <style>
    {css}

    {theme}
    </style>
    """,
    unsafe_allow_html=True
)

# APPLICATION HEADER
with header_left:
    st.markdown(
        """
        <div class="brand-name">
            DataSentry<span class="brand-dot">.</span>
        </div>
        <div class="brand-description">
            Know your data before you trust your data.
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()


# DATASET UPLOAD

st.markdown("### Your workspace")

uploaded_file = st.file_uploader(
    "Upload a CSV dataset to begin analysis",
    type=["csv"],
    help="Your original file is not modified."
)

if uploaded_file is None:

    st.markdown(
        """
        <div style="
            background:var(--surface);
            border:1px dashed var(--border);
            border-radius:16px;
            padding:55px 20px;
            text-align:center;
            margin-top:15px;
        ">
            <div style="font-size:38px;">⌁</div>
            <h3>Start with your data</h3>
            <p style="color:var(--muted);">
                Upload a CSV file to profile, inspect,
                clean and validate your dataset.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.stop()


# LOAD AND ANALYZE DATASET

try:

    file_bytes = uploaded_file.getvalue()

    dataset_key = hashlib.sha256(
        file_bytes
    ).hexdigest()

    df = pd.read_csv(io.BytesIO(file_bytes))

    if df.empty:
        st.warning("The uploaded CSV contains no records.")
        st.stop()

    if st.session_state.get("dataset_key") != dataset_key:

        st.session_state["dataset_key"] = dataset_key
        st.session_state["cleaned_df"] = df.copy()
        st.session_state["cleaning_log"] = pd.DataFrame()

    cleaned_df = st.session_state["cleaned_df"]
    cleaning_log = st.session_state["cleaning_log"]

    # Analysis

    profile = profile_dataset(df)
    quality = analyze_quality(df)
    anomalies = analyze_anomalies(df)
    type_results = analyze_types(df)

    # Candidate columns

    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns.tolist()

    date_candidates = (
        type_results.loc[
            type_results["Suggested Type"] == "Date / DateTime",
            "Column"
        ].tolist()
        if not type_results.empty else []
    )

    numeric_candidates = (
        type_results.loc[
            type_results["Suggested Type"] == "Numeric",
            "Column"
        ].tolist()
        if not type_results.empty else []
    )

    # Dataset status

    st.caption(
        f"FILE / {uploaded_file.name}  •  "
        f"{len(df):,} records  •  "
        f"{len(df.columns)} columns"
    )

    st.success("Dataset loaded and ready for analysis.")


    (
        overview_tab,
        quality_tab,
        anomaly_tab,
        cleaning_tab,
        compare_tab,
        export_tab
    ) = st.tabs(
        [
            "◫ Overview",
            "◇ Quality",
            "⌁ Anomalies",
            "✳ Cleaning",
            "⇄ Compare",
            "↓ Export"
        ]
    )

    with overview_tab:

        st.markdown("## Dataset overview")

        st.caption(
            "A high-level view of your uploaded dataset."
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total records", f"{profile['rows']:,}")
        c2.metric("Total columns", profile["columns"])
        c3.metric("Duplicate rows", profile["duplicates"])
        c4.metric("Missing cells", f"{profile['missing_total']:,}")

        st.caption(
            f"Memory usage: {profile['memory']} KB"
        )

        st.divider()

        st.markdown("### Column profile")

        st.dataframe(
            profile["profile"],
            use_container_width=True,
            hide_index=True,
            height=340
        )

        st.markdown("### Dataset preview")

        st.dataframe(
            df.head(15),
            use_container_width=True,
            hide_index=True,
            height=340
        )

    with quality_tab:

        st.markdown("## Data quality")

        st.caption(
            "Investigate missing values and duplicate records."
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Missing cells",
            f"{profile['missing_total']:,}"
        )

        c2.metric(
            "Rows affected",
            f"{quality['missing_row_count']:,}"
        )

        c3.metric(
            "Duplicate rows",
            quality["duplicate_count"]
        )

        st.divider()

        st.markdown("### Missing values by column")

        if not quality["missing"].empty:

            st.bar_chart(
                quality["missing"].set_index("Column")["Missing (%)"],
                horizontal=True
            )

            st.dataframe(
                quality["missing"],
                use_container_width=True,
                hide_index=True
            )

            with st.expander("Inspect affected records"):

                st.dataframe(
                    quality["missing_rows"].head(100),
                    use_container_width=True,
                    height=350
                )

        else:

            st.success("No missing values detected.")

        st.divider()

        st.markdown("### Duplicate records")

        if quality["duplicate_count"] > 0:

            st.warning(
                f"{quality['duplicate_count']} duplicate rows detected."
            )

            st.dataframe(
                quality["duplicate_rows"].head(50),
                use_container_width=True
            )

        else:

            st.success("No duplicate rows detected.")


    with anomaly_tab:

        st.markdown("## Anomaly detection")

        st.caption(
            "Find suspicious numerical values and text inconsistencies."
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Potential outliers",
            anomalies["outlier_count"]
        )

        c2.metric(
            "Formatting issues",
            len(anomalies["formatting"])
        )

        c3.metric(
            "Type suggestions",
            len(type_results)
        )

        st.divider()

        st.markdown("### Numerical outliers")

        if not anomalies["outliers"].empty:

            st.warning(
                "Potential statistical outliers detected."
            )

            st.dataframe(
                anomalies["outliers"],
                use_container_width=True,
                height=300
            )

        else:

            st.success("No numerical outliers detected.")

        st.divider()

        st.markdown("### Text inconsistencies")

        if not anomalies["formatting"].empty:

            st.dataframe(
                anomalies["formatting"],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.success("No text formatting issues detected.")

        st.divider()

        st.markdown("### Suggested data types")

        if not type_results.empty:

            st.dataframe(
                type_results,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No data type suggestions available.")

    with cleaning_tab:

        st.markdown("## Smart cleaning")

        st.caption(
            "Choose which operations to apply to a copy of your dataset."
        )

        st.info(
            "Your original uploaded dataset remains unchanged."
        )

        with st.form("cleaning_form"):

            st.markdown("### 01 · Records")

            remove_duplicates = st.checkbox(
                "Remove duplicate rows"
            )

            st.divider()

            st.markdown("### 02 · Text formatting")

            trim_whitespace = st.checkbox(
                "Trim leading and trailing whitespace"
            )

            case_strategy = st.selectbox(
                "Text normalization",
                [
                    "Keep unchanged",
                    "Lowercase",
                    "Title Case",
                    "Uppercase"
                ]
            )

            case_columns = st.multiselect(
                "Select text columns",
                text_columns
            )

            st.divider()

            st.markdown("### 03 · Missing values")

            missing_strategy = st.selectbox(
                "Missing value strategy",
                [
                    "Leave unchanged",
                    "Drop rows with missing values",
                    "Fill numeric with median and text with mode"
                ]
            )

            st.divider()

            st.markdown("### 04 · Data types")

            date_columns = st.multiselect(
                "Convert columns to dates",
                date_candidates
            )

            numeric_columns = st.multiselect(
                "Convert columns to numeric",
                numeric_candidates
            )

            apply_cleaning = st.form_submit_button(
                "Apply cleaning operations",
                type="primary",
                use_container_width=True
            )

        if apply_cleaning:

            new_cleaned_df, new_cleaning_log = clean_dataset(
                df,
                remove_duplicates=remove_duplicates,
                trim_whitespace=trim_whitespace,
                case_columns=case_columns,
                case_strategy=case_strategy,
                missing_strategy=missing_strategy,
                date_columns=date_columns,
                numeric_columns=numeric_columns
            )

            st.session_state["cleaned_df"] = new_cleaned_df
            st.session_state["cleaning_log"] = new_cleaning_log

            cleaned_df = new_cleaned_df
            cleaning_log = new_cleaning_log

            st.success("Cleaning operations applied.")

        cleaned_df = st.session_state["cleaned_df"]
        cleaning_log = st.session_state["cleaning_log"]

        st.divider()

        st.markdown("### Cleaning results")

        c1, c2, c3 = st.columns(3)

        c1.metric("Original rows", f"{len(df):,}")
        c2.metric("Cleaned rows", f"{len(cleaned_df):,}")

        c3.metric(
            "Rows removed",
            f"{len(df) - len(cleaned_df):,}"
        )

        if not cleaning_log.empty:

            st.markdown("### Activity log")

            st.dataframe(
                cleaning_log,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No cleaning operations have been applied yet."
            )

        with st.expander("Preview cleaned dataset"):

            st.dataframe(
                cleaned_df.head(30),
                use_container_width=True
            )

    with compare_tab:

        st.markdown("## Before & after")

        st.caption(
            "Verify how your cleaning operations changed the dataset."
        )

        comparison = compare_datasets(
            df,
            cleaned_df
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Rows removed",
            comparison["rows_removed"]
        )

        c2.metric(
            "Missing cells resolved",
            comparison["missing_reduced"]
        )

        c3.metric(
            "Duplicates reduced",
            comparison["duplicates_reduced"]
        )

        st.divider()

        st.markdown("### Cleaning safety")

        if comparison["new_missing"] > 0:

            st.warning(
                f"{comparison['new_missing']} new missing cells detected."
            )

        else:

            st.success("No increase in missing cells detected.")

        if comparison["rows_removed"] > 0:

            st.warning(
                f"{comparison['rows_removed']} rows were removed."
            )

        else:

            st.success("No records were removed.")

        if not comparison["missing_changes"].empty:

            changed = comparison["missing_changes"][
                comparison["missing_changes"]["Change"] != 0
            ]

            if not changed.empty:

                st.markdown("### Missing value changes")

                st.dataframe(
                    changed,
                    use_container_width=True,
                    hide_index=True
                )

        st.divider()

        st.markdown("### Dataset comparison")

        st.dataframe(
            comparison["comparison"],
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Data type changes")

        if not comparison["dtype_changes"].empty:

            st.dataframe(
                comparison["dtype_changes"],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No data type changes detected.")

        original_view, cleaned_view = st.tabs(
            ["Original data", "Cleaned data"]
        )

        with original_view:

            st.dataframe(
                df.head(20),
                use_container_width=True
            )

        with cleaned_view:

            st.dataframe(
                cleaned_df.head(20),
                use_container_width=True
            )

    with export_tab:

        st.markdown("## Export center")

        st.caption(
            "Download your processed dataset and cleaning history."
        )

        st.success(
            "Your original uploaded file has not been modified."
        )

        cleaned_csv = cleaned_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.markdown("### Cleaned dataset")

        st.download_button(
            "Download cleaned CSV",
            data=cleaned_csv,
            file_name="datasentry_cleaned.csv",
            mime="text/csv",
            type="primary",
            use_container_width=True
        )

        st.divider()

        st.markdown("### Cleaning report")

        if not cleaning_log.empty:

            report_csv = cleaning_log.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "Download cleaning report",
                data=report_csv,
                file_name="datasentry_cleaning_report.csv",
                mime="text/csv",
                use_container_width=True
            )

        else:

            st.info(
                "Apply at least one cleaning operation to generate a report."
            )


except pd.errors.EmptyDataError:

    st.error("The uploaded CSV is empty.")

except UnicodeDecodeError:

    st.error("Unable to decode this file. Check its encoding.")

except pd.errors.ParserError:

    st.error("Invalid CSV structure. Please check your file.")

except Exception as e:

    st.error(f"Unable to process dataset: {e}")
