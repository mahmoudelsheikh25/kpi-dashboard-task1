import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 1. Basic page configuration
st.set_page_config(page_title="Store KPI Dashboard", layout="wide")
st.title("📊 Store Manager KPI Dashboard")

# 2. Function to generate 600 rows of dummy sales data and cache it
@st.cache_data
def load_data():
    np.random.seed(42)  # Ensure reproducible random numbers across runs
    num_rows = 600
    
    # Generate dates covering the last 35 days up to yesterday
    yesterday = datetime.now().date() - timedelta(days=1)
    dates = [yesterday - timedelta(days=np.random.randint(0, 35)) for _ in range(num_rows)]
    
    regions = ["North", "South", "East", "West"]
    categories = ["Electronics", "Clothing", "Home & Garden", "Sports"]
    
    data = {
        "Order_ID": range(1001, 1001 + num_rows),
        "Date": pd.to_datetime(dates),
        "Region": np.random.choice(regions, num_rows),
        "Category": np.random.choice(categories, num_rows),
        "Revenue": np.round(np.random.uniform(15.0, 450.0, num_rows), 2)
    }
    df = pd.DataFrame(data)
    return df

df = load_data()

# 3. Sidebar filter
st.sidebar.header("Filter Options")
selected_region = st.sidebar.selectbox(
    "Select Region:",
    options=["All"] + list(df["Region"].unique())
)

# Apply filter to the dataset
if selected_region != "All":
    filtered_df = df[df["Region"] == selected_region]
else:
    filtered_df = df

# 4. Calculate yesterday's KPIs
yesterday_date = pd.to_datetime(datetime.now().date() - timedelta(days=1))
yesterday_df = filtered_df[filtered_df["Date"] == yesterday_date]

total_revenue = yesterday_df["Revenue"].sum()
num_orders = len(yesterday_df)
avg_order_value = total_revenue / num_orders if num_orders > 0 else 0.0

# Display KPIs in 3 columns
st.subheader(f"Yesterday's Performance ({yesterday_date.strftime('%Y-%m-%d')}) - Region: {selected_region}")
col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", f"€{total_revenue:,.2f}")
col2.metric("Number of Orders", f"{num_orders}")
col3.metric("Average Order Value", f"€{avg_order_value:,.2f}")

st.divider()

# 5. Charts section
chart_col1, chart_col2 = st.columns(2)

# Chart 1: Line chart of daily revenue over the last 30 days
with chart_col1:
    st.subheader("Daily Revenue (Last 30 Days)")
    thirty_days_ago = yesterday_date - timedelta(days=29)
    last_30_df = filtered_df[filtered_df["Date"] >= thirty_days_ago]
    
    # Group by date and sum revenue
    daily_rev = last_30_df.groupby("Date")["Revenue"].sum()
    st.line_chart(daily_rev)

# Chart 2: Bar chart of revenue by product category
with chart_col2:
    st.subheader("Revenue by Product Category")
    # Group by category and sum revenue
    category_rev = filtered_df.groupby("Category")["Revenue"].sum()
    st.bar_chart(category_rev)
