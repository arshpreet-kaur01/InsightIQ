
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page settings
st.set_page_config(
    page_title="InsightIQ",
    page_icon="📊",
    layout="wide"
)

# Title
st.title("📊 InsightIQ")
st.subheader("Business Analytics Platform")
st.write("Analyze sales data, discover trends and support better business decisions.")

# Sidebar
st.sidebar.title("InsightIQ Controls")

uploaded_file = st.sidebar.file_uploader(
    "Upload Sales Dataset",
    type=["csv", "xlsx"]
)

# Load dataset
try:
    if uploaded_file is not None:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        data_source = uploaded_file.name

    else:
        default_file = Path("InsightIQ_Cleaned_Data.csv")

        if default_file.exists():
            df = pd.read_csv(default_file)
            data_source = "InsightIQ sample dataset"
        else:
            st.info("Please upload a CSV or Excel file to begin.")
            st.stop()

    # Validate required columns
    required_columns = ["Product", "Sales", "Quantity", "Region"]
    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        st.error("Missing required columns: " + ", ".join(missing_columns))
        st.stop()

    # Data cleaning
    original_rows = len(df)

    df = df.drop_duplicates().copy()
    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

    df = df.dropna(subset=["Sales", "Quantity"]).copy()

    for col in ["Product", "Region"]:
        df[col] = df[col].fillna("Unknown").astype(str)

    if "Category" in df.columns:
        df["Category"] = df["Category"].fillna("Unknown").astype(str)

    if df.empty:
        st.error("No valid records found after cleaning.")
        st.stop()

    # Sidebar filters
    st.sidebar.markdown("---")
    st.sidebar.subheader("Filters")

    products = sorted(df["Product"].unique())
    selected_products = st.sidebar.multiselect(
        "Select Products",
        products,
        default=products
    )

    regions = sorted(df["Region"].unique())
    selected_regions = st.sidebar.multiselect(
        "Select Regions",
        regions,
        default=regions
    )

    filtered_df = df[
        df["Product"].isin(selected_products)
        & df["Region"].isin(selected_regions)
    ].copy()

    st.caption(f"Data source: {data_source}")

    if filtered_df.empty:
        st.warning("No records match the selected filters.")
        st.stop()

    # Data overview
    st.markdown("### 📋 Dataset Overview")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Rows", len(df))
    col2.metric("Duplicates Removed", original_rows - len(df))
    col3.metric("Missing Values Remaining", int(df.isnull().sum().sum()))

    st.dataframe(filtered_df, use_container_width=True)

    # KPI calculations
    total_revenue = filtered_df["Sales"].sum()
    total_orders = len(filtered_df)
    total_units = filtered_df["Quantity"].sum()
    average_sales = filtered_df["Sales"].mean()

    st.markdown("### 📈 Business Performance")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
    k2.metric("Total Orders", f"{total_orders:,}")
    k3.metric("Units Sold", f"{total_units:,.0f}")
    k4.metric("Average Sales", f"₹{average_sales:,.0f}")

    # Charts
    st.markdown("### 📊 Sales Analysis")

    product_sales = (
        filtered_df.groupby("Product", as_index=False)["Sales"].sum()
    )

    region_sales = (
        filtered_df.groupby("Region", as_index=False)["Sales"].sum()
    )

    product_quantity = (
        filtered_df.groupby("Product", as_index=False)["Quantity"].sum()
    )

    chart1, chart2 = st.columns(2)

    with chart1:
        fig1 = px.bar(
            product_sales,
            x="Product",
            y="Sales",
            title="Revenue by Product",
            text_auto=True
        )
        st.plotly_chart(fig1, use_container_width=True)

    with chart2:
        fig2 = px.pie(
            region_sales,
            names="Region",
            values="Sales",
            title="Revenue by Region"
        )
        st.plotly_chart(fig2, use_container_width=True)

    fig3 = px.bar(
        product_quantity,
        x="Product",
        y="Quantity",
        title="Quantity Sold by Product",
        text_auto=True
    )
    st.plotly_chart(fig3, use_container_width=True)

    # Business insights
    st.markdown("### 💡 Business Insights")

    best_product = product_sales.loc[
        product_sales["Sales"].idxmax(), "Product"
    ]
    best_region = region_sales.loc[
        region_sales["Sales"].idxmax(), "Region"
    ]
    most_sold = product_quantity.loc[
        product_quantity["Quantity"].idxmax(), "Product"
    ]

    st.success(f"Highest revenue product: {best_product}")
    st.info(f"Highest revenue region: {best_region}")
    st.info(f"Most units sold: {most_sold}")

    # Download cleaned data
    st.markdown("### 📥 Download Report")

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Cleaned CSV",
        data=csv_data,
        file_name="InsightIQ_Cleaned_Report.csv",
        mime="text/csv"
    )

    st.caption(
        "InsightIQ | Business Analytics Project | "
        "Current results depend on the uploaded dataset."
    )

except Exception as e:
    st.error(f"Something went wrong: {e}")
