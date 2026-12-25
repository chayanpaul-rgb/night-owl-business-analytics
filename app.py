import streamlit as st
import pandas as pd
import plotly.express as px


# PAGE CONFIGURATION


st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    layout="wide"
)


# CUSTOM STYLING


st.markdown("""
<style>

.main {
    background-color: #F7F9FC;
}

.block-container {
    padding-top: 2rem;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #E5E7EB;
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
    <style>
        /* Force white background */
        .stApp {
            background-color: #FFFFFF;
            color: #000000;
        }

        /* Main content area */
        [data-testid="stAppViewContainer"] {
            background-color: #FFFFFF;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #F5F5F5;
        }

        /* Headers and text */
        h1, h2, h3, p, label, span {
            color: #000000;
        }

        /* Input fields */
        .stTextInput input,
        .stNumberInput input,
        .stSelectbox div[data-baseweb="select"] {
            background-color: #FFFFFF;
            color: #000000;
        }
    </style>
""", unsafe_allow_html=True)


# LOAD DATA


@st.cache_data
def load_data():

    orders = pd.read_csv(
        "data/processed/orders_cleaned.csv"
    )

    orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="coerce"
)


    return orders
# Load experiment assignment data
experiment_assignment = pd.read_csv(
    "data/processed/experiment_assignment.csv"
)

try:
    orders = load_data()

except FileNotFoundError:
    st.error(
        "Could not find orders_cleaned.csv. "
        "Please check your data/processed folder."
    )
    st.stop()

  



# DATA FILTERING

# Preserve all cleaned records, including refund rows
all_orders = orders.copy()

# Keep delivered, non-test orders for existing dashboard sections
orders = all_orders[
    (all_orders["status"] == "DELIVERED") &
    (all_orders["is_test"] == False)
].copy()

orders = orders.dropna(
    subset=["created_at_ist"]
)

orders["order_date"] = (
    orders["created_at_ist"].dt.date
)

orders["hour"] = (
    orders["created_at_ist"].dt.hour
)

orders["order_period"] = orders["hour"].apply(
    lambda x: "Night" if x < 4 else "Day"
)



# SIDEBAR


st.sidebar.markdown(
    "### Dashboard Filters"
)

min_date = orders["order_date"].min()
max_date = orders["order_date"].max()

launch_date = pd.Timestamp("2026-09-28").date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(launch_date, max_date),
    min_value=min_date,
    max_value=max_date
)

cities = sorted(orders["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    cities,
    default=cities
)

if len(date_range) != 2:
    st.info("Please select a start date and end date.")
    st.stop()

start_date, end_date = date_range

filtered = orders[
    (orders["order_date"] >= start_date) &
    (orders["order_date"] <= end_date) &
    (orders["city"].isin(selected_cities))
].copy()



# DASHBOARD HEADER


st.title("Zippto Night Owl Analytics")

st.markdown(
    "### Business Performance & Operational Intelligence"
)


st.divider()



# KEY PERFORMANCE INDICATORS


total_orders = len(filtered)

total_gmv = filtered["gmv"].sum()

average_order_value = (
    filtered["gmv"].mean()
    if total_orders > 0 else 0
)

night_orders = len(
    filtered[filtered["order_period"] == "Night"]
)

night_share = (
    night_orders / total_orders * 100
    if total_orders > 0 else 0
)

on_time_orders = (
    filtered["delivered_minutes"]
    <= filtered["promised_minutes"]
).sum()

on_time_percentage = (
    on_time_orders / total_orders * 100
    if total_orders > 0 else 0
)


col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

col2.metric(
    "Delivered GMV",
    f"₹{total_gmv / 100000:.2f} L"
)

col3.metric(
    "Average Order Value",
    f"₹{average_order_value:.2f}"
)

col4.metric(
    "Night Order Share",
    f"{night_share:.2f}%"
)

col5.metric(
    "On-Time Delivery",
    f"{on_time_percentage:.2f}%"
)


st.divider()



# ORDER TREND


st.subheader("Order Performance Over Time")

daily_orders = (
    filtered.groupby("order_date")
    .size()
    .reset_index(name="Orders")
)

fig_trend = px.line(
    daily_orders,
    x="order_date",
    y="Orders",
    markers=True,
    title="Daily Delivered Orders"
)

fig_trend.update_layout(
    template="plotly_white",
    xaxis_title="Date",
    yaxis_title="Number of Orders"
)

st.plotly_chart(
    fig_trend,
    use_container_width=True
)



# CITY AND DAY/NIGHT ANALYSIS


col1, col2 = st.columns(2)

with col1:

    st.subheader("City-wise Orders")

    city_orders = (
        filtered.groupby("city")
        .size()
        .reset_index(name="Orders")
        .sort_values("Orders", ascending=False)
    )

    fig_city = px.bar(
        city_orders,
        x="city",
        y="Orders",
        color="city",
        title="Delivered Orders by City"
    )

    fig_city.update_layout(
        template="plotly_white",
        showlegend=False
    )

    st.plotly_chart(
        fig_city,
        use_container_width=True
    )


with col2:

    st.subheader("Day vs Night Orders")

    period_orders = (
        filtered.groupby("order_period")
        .size()
        .reset_index(name="Orders")
    )

    fig_period = px.pie(
        period_orders,
        names="order_period",
        values="Orders",
        hole=0.55,
        title="Order Distribution"
    )

    fig_period.update_layout(
        template="plotly_white"
    )

    st.plotly_chart(
        fig_period,
        use_container_width=True
    )


# DAY VS NIGHT AOV


st.subheader("Average Order Value Comparison")

aov_data = (
    filtered.groupby("order_period")["gmv"]
    .mean()
    .reset_index()
)

fig_aov = px.bar(
    aov_data,
    x="order_period",
    y="gmv",
    color="order_period",
    text_auto=".2f",
    title="Average Order Value: Day vs Night"
)

fig_aov.update_layout(
    template="plotly_white",
    xaxis_title="Order Period",
    yaxis_title="Average Order Value (₹)",
    showlegend=False
)

st.plotly_chart(
    fig_aov,
    use_container_width=True
)

# DELIVERY PERFORMANCE


st.divider()

st.header("Delivery Performance")


delivery_data = filtered.copy()

delivery_data["is_on_time"] = (
    delivery_data["delivered_minutes"]
    <= delivery_data["promised_minutes"]
)

delivery_summary = (
    delivery_data.groupby("order_period")
    .agg(
        total_orders=("order_id", "count"),
        on_time_orders=("is_on_time", "sum")
    )
    .reset_index()
)

delivery_summary["on_time_percentage"] = (
    delivery_summary["on_time_orders"]
    / delivery_summary["total_orders"] * 100
)

col1, col2 = st.columns(2)

with col1:
    fig_delivery = px.bar(
        delivery_summary,
        x="order_period",
        y="on_time_percentage",
        color="order_period",
        text_auto=".2f",
        title="On-Time Delivery Rate: Day vs Night"
    )

    fig_delivery.update_layout(
        template="plotly_white",
        yaxis_title="On-Time Delivery (%)",
        xaxis_title="Order Period",
        showlegend=False
    )

    st.plotly_chart(
        fig_delivery,
        use_container_width=True
    )

with col2:
    fig_delivery_volume = px.bar(
        delivery_summary,
        x="order_period",
        y="total_orders",
        color="order_period",
        text_auto=True,
        title="Delivery Volume: Day vs Night"
    )

    fig_delivery_volume.update_layout(
        template="plotly_white",
        yaxis_title="Delivered Orders",
        xaxis_title="Order Period",
        showlegend=False
    )

    st.plotly_chart(
        fig_delivery_volume,
        use_container_width=True
    )

st.dataframe(
    delivery_summary,
    use_container_width=True,
    hide_index=True
)




# ============================================================
# PROFITABILITY ANALYSIS
# ============================================================

st.divider()
st.header("Profitability Analysis")


# ------------------------------------------------------------
# 1. COST ASSUMPTIONS
# ------------------------------------------------------------

GROSS_MARGIN = 0.22
PACKAGING_COST = 7.0
NIGHT_STORE_COST = 2300.0

LAUNCH_DATE = pd.Timestamp("2026-09-28").date()


# ------------------------------------------------------------
# 2. LOAD SUPPORTING COST DATA
# ------------------------------------------------------------

try:

    rider_cost_data = pd.read_csv(
        "data/raw/cost_rider_by_hour.csv"
    )

    stores_data = pd.read_csv(
        "data/raw/stores.csv"
    )

except FileNotFoundError:

    st.error(
        "Could not load cost_rider_by_hour.csv or stores.csv. "
        "Check that both files are present in data/raw/."
    )

    st.stop()


# ------------------------------------------------------------
# 3. IDENTIFY REQUIRED COLUMNS
# ------------------------------------------------------------

def find_column(data, possible_names):

    for name in possible_names:

        if name in data.columns:
            return name

    return None


rider_hour_col = find_column(
    rider_cost_data,
    ["hour", "order_hour", "hour_of_day"]
)

rider_cost_col = find_column(
    rider_cost_data,
    [
        "rider_cost",
        "rider_cost_inr",
        "cost_per_order",
        "rider_cost_per_order"
    ]
)

store_city_col = find_column(
    stores_data,
    ["city"]
)

store_enabled_col = find_column(
    stores_data,
    [
        "night_enabled",
        "is_night_enabled",
        "night_store_enabled"
    ]
)


if any(x is None for x in [
    rider_hour_col,
    rider_cost_col,
    store_city_col,
    store_enabled_col
]):

    st.error(
        "Could not identify the required cost columns. "
        "Please check your supporting CSV files."
    )

    st.write(
        "Rider cost columns:",
        list(rider_cost_data.columns)
    )

    st.write(
        "Store columns:",
        list(stores_data.columns)
    )

    st.stop()


# ------------------------------------------------------------
# 4. PREPARE ORDER DATA
# ------------------------------------------------------------

profit_data = filtered.copy()

required_columns = [
    "order_id",
    "gmv",
    "discount",
    "delivery_fee",
    "hour",
    "order_period"
]

missing_columns = [
    col for col in required_columns
    if col not in profit_data.columns
]

if missing_columns:

    st.error(
        f"Missing required columns: {missing_columns}"
    )

    st.stop()


# Use delivered orders only, if status is available.

if "status" in profit_data.columns:

    profit_data = profit_data[
        profit_data["status"].astype(str).str.upper()
        == "DELIVERED"
    ].copy()


# Exclude test orders, if the column exists.

if "is_test" in profit_data.columns:

    profit_data = profit_data[
        profit_data["is_test"].astype(str).str.lower()
        .isin(["false", "0", "no"])
    ].copy()


# Ensure numerical columns are numeric.

for col in [
    "gmv",
    "discount",
    "delivery_fee",
    "hour"
]:

    profit_data[col] = pd.to_numeric(
        profit_data[col],
        errors="coerce"
    )


profit_data = profit_data.dropna(
    subset=[
        "order_id",
        "gmv",
        "discount",
        "delivery_fee",
        "hour"
    ]
)


# ------------------------------------------------------------
# 5. MATCH RIDER COST WITH ORDER HOUR
# ------------------------------------------------------------

rider_cost_data[rider_hour_col] = pd.to_numeric(
    rider_cost_data[rider_hour_col],
    errors="coerce"
)

rider_cost_data[rider_cost_col] = pd.to_numeric(
    rider_cost_data[rider_cost_col],
    errors="coerce"
)

rider_cost_lookup = (
    rider_cost_data
    .dropna(subset=[rider_hour_col, rider_cost_col])
    .drop_duplicates(subset=[rider_hour_col])
    .set_index(rider_hour_col)[rider_cost_col]
)

profit_data["rider_cost"] = (
    profit_data["hour"].map(rider_cost_lookup)
)


if profit_data["rider_cost"].isna().any():

    st.error(
        "Some orders do not have a matching rider cost. "
        "Please check cost_rider_by_hour.csv."
    )

    st.stop()


# ------------------------------------------------------------
# 6. CALCULATE NET REVENUE
# ------------------------------------------------------------

profit_data["net_revenue"] = (
    GROSS_MARGIN
    * (
        profit_data["gmv"]
        - profit_data["discount"]
    )
    + profit_data["delivery_fee"]
)


# ------------------------------------------------------------
# 7. CALCULATE ORDER-LEVEL CONTRIBUTION
# ------------------------------------------------------------

profit_data["packaging_cost"] = PACKAGING_COST

profit_data["contribution_before_store_cost"] = (
    profit_data["net_revenue"]
    - profit_data["rider_cost"]
    - profit_data["packaging_cost"]
)


# ------------------------------------------------------------
# 8. AGGREGATE DAY AND NIGHT PERFORMANCE
# ------------------------------------------------------------

profit_summary = (
    profit_data
    .groupby("order_period")
    .agg(
        total_orders=("order_id", "nunique"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        contribution_before_store_cost=(
            "contribution_before_store_cost",
            "sum"
        )
    )
    .reset_index()
)


# ------------------------------------------------------------
# 9. CALCULATE NIGHT STORE OPERATING COST
# ------------------------------------------------------------

# Convert selected dates into Python date objects.

cost_start_date = max(
    pd.Timestamp(start_date).date(),
    LAUNCH_DATE
)

cost_end_date = pd.Timestamp(end_date).date()


# Count every calendar night in the selected analysis period.
# This includes nights when a store received zero orders.

if cost_end_date >= cost_start_date:

    operating_nights = (
        cost_end_date - cost_start_date
    ).days + 1

else:

    operating_nights = 0


# Standardise store city names.

stores_data[store_city_col] = (
    stores_data[store_city_col]
    .astype(str)
    .str.strip()
    .str.lower()
)

selected_city_names = [
    str(city).strip().lower()
    for city in selected_cities
]


# Convert night-enabled column into Boolean values.

stores_data[store_enabled_col] = (
    stores_data[store_enabled_col]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)


# Identify night-enabled stores in selected cities.

night_enabled_stores = stores_data[
    (
        stores_data[store_enabled_col]
        == True
    )
    &
    (
        stores_data[store_city_col]
        .isin(selected_city_names)
    )
]


number_of_night_stores = (
    night_enabled_stores[store_city_col].count()
)


# Total store operating cost.

total_night_store_cost = (
    number_of_night_stores
    * operating_nights
    * NIGHT_STORE_COST
)


# ------------------------------------------------------------
# 10. APPLY NIGHT STORE COST
# ------------------------------------------------------------

profit_summary["night_store_cost"] = 0.0

night_mask = (
    profit_summary["order_period"] == "Night"
)

profit_summary.loc[
    night_mask,
    "night_store_cost"
] = total_night_store_cost


# ------------------------------------------------------------
# 11. FINAL CONTRIBUTION
# ------------------------------------------------------------

profit_summary["contribution_after_store_cost"] = (
    profit_summary["contribution_before_store_cost"]
    - profit_summary["night_store_cost"]
)


# Contribution per order before store cost.

profit_summary["before_per_order"] = (
    profit_summary["contribution_before_store_cost"]
    / profit_summary["total_orders"]
)


# Contribution per order after store cost.

profit_summary["after_per_order"] = (
    profit_summary["contribution_after_store_cost"]
    / profit_summary["total_orders"]
)


# ------------------------------------------------------------
# 12. DISPLAY COST ASSUMPTIONS
# ------------------------------------------------------------

with st.expander("View Profitability Cost Assumptions"):

    st.write(
        f"Gross margin on goods: {GROSS_MARGIN:.0%}"
    )

    st.write(
        f"Packaging cost per order: ₹{PACKAGING_COST:.2f}"
    )

    st.write(
        f"Night store cost per store per night: "
        f"₹{NIGHT_STORE_COST:,.2f}"
    )

    st.write(
        f"Night-enabled stores selected: "
        f"{number_of_night_stores}"
    )

    st.write(
        f"Operating nights: {operating_nights}"
    )

    st.write(
        f"Total night store operating cost: "
        f"₹{total_night_store_cost:,.2f}"
    )


# ------------------------------------------------------------
# 13. CONTRIBUTION MARGIN TOGGLE
# ------------------------------------------------------------

st.subheader("Contribution Margin: Day vs Night")

show_store_cost = st.toggle(
    "Include Night Store Operating Costs",
    value=True,
    help=(
        "Switch between contribution before and after "
        "night store operating costs."
    )
)


if show_store_cost:

    selected_metric = "after_per_order"

    chart_title = (
        "Contribution per Order After Night Store Costs"
    )

    st.info(
        "Showing contribution after deducting "
        "night store operating costs."
    )

else:

    selected_metric = "before_per_order"

    chart_title = (
        "Contribution per Order Before Night Store Costs"
    )

    st.info(
        "Showing contribution before deducting "
        "night store operating costs."
    )


# ------------------------------------------------------------
# 14. KPI CARDS
# ------------------------------------------------------------

day_data = profit_summary[
    profit_summary["order_period"] == "Day"
]

night_data = profit_summary[
    profit_summary["order_period"] == "Night"
]


day_contribution = (
    day_data[selected_metric].iloc[0]
    if not day_data.empty else 0
)

night_contribution = (
    night_data[selected_metric].iloc[0]
    if not night_data.empty else 0
)


col1, col2 = st.columns(2)

col1.metric(
    "Day Contribution per Order",
    f"₹{day_contribution:,.2f}"
)

col2.metric(
    "Night Contribution per Order",
    f"₹{night_contribution:,.2f}"
)


# ------------------------------------------------------------
# 15. CONTRIBUTION COMPARISON CHART
# ------------------------------------------------------------

fig_profit = px.bar(
    profit_summary,
    x="order_period",
    y=selected_metric,
    color="order_period",
    text_auto=".2f",
    title=chart_title,
    color_discrete_map={
        "Day": "#0875D1",
        "Night": "#87CEFA"
    }
)


fig_profit.update_layout(
    template="plotly_white",
    xaxis_title="Order Period",
    yaxis_title="Contribution per Order (₹)",
    showlegend=False
)


st.plotly_chart(
    fig_profit,
    use_container_width=True
)




# CUSTOMER ANALYTICS


st.divider()

st.header("Customer Analytics")


# Filter night orders
night_customer_orders = filtered[
    filtered["order_period"] == "Night"
].copy()

# Calculate customer order frequency
customer_frequency = (
    night_customer_orders
    .groupby("customer_id")
    .agg(
        night_orders=("order_id", "nunique")
    )
    .reset_index()
)

# Customer metrics
total_night_customers = len(customer_frequency)

repeat_customers = (
    customer_frequency["night_orders"] >= 2
).sum()

one_time_customers = (
    customer_frequency["night_orders"] == 1
).sum()

repeat_rate = (
    repeat_customers / total_night_customers * 100
    if total_night_customers > 0 else 0
)

# KPI Cards
col1, col2, col3 = st.columns(3)

col1.metric(
    "Night Customers",
    f"{total_night_customers:,}"
)

col2.metric(
    "Repeat Night Customers",
    f"{repeat_customers:,}"
)

col3.metric(
    "Night Repeat Rate",
    f"{repeat_rate:.2f}%"
)

# Customer Distribution
customer_distribution = pd.DataFrame({
    "Customer Type": [
        "Repeat Customers",
        "One-Time Customers"
    ],
    "Customers": [
        repeat_customers,
        one_time_customers
    ]
})

col1, col2 = st.columns(2)

with col1:

    fig_repeat = px.pie(
        customer_distribution,
        names="Customer Type",
        values="Customers",
        hole=0.55,
        title="Night Customer Distribution",
        color="Customer Type",
        color_discrete_map={
            "Repeat Customers": "#0875D1",
            "One-Time Customers": "#87CEFA"
        }
    )

    fig_repeat.update_layout(
        template="plotly_white"
    )

    st.plotly_chart(
        fig_repeat,
        use_container_width=True
    )

with col2:

    frequency_distribution = (
        customer_frequency
        .groupby("night_orders")
        .size()
        .reset_index(name="Customers")
    )

    fig_frequency = px.bar(
        frequency_distribution,
        x="night_orders",
        y="Customers",
        title="Night Order Frequency per Customer",
        text_auto=True
    )

    fig_frequency.update_layout(
        template="plotly_white",
        xaxis_title="Number of Night Orders",
        yaxis_title="Number of Customers"
    )

    st.plotly_chart(
        fig_frequency,
        use_container_width=True
    )




# REFUND ANALYSIS


st.divider()

st.header("Refund Analysis")



# Get refund records
refund_rows = all_orders[
    (all_orders["status"] == "REFUNDED") &
    (all_orders["is_test"] == False)
].copy()

# IMPORTANT:
# Refund IDs contain an '-R' suffix.
# Remove it to match the original delivered order ID.

refund_rows["linked_order_id"] = (
    refund_rows["order_id"]
    .astype(str)
    .str.replace(r"-R$", "", regex=True)
)

# Use delivered orders as the original order cohort.
# This also applies the selected date and city filters.

refund_cohort = filtered[
    ["order_id", "order_period", "gmv"]
].copy()

refund_cohort["order_id"] = (
    refund_cohort["order_id"].astype(str)
)

# Aggregate refund amounts using normalized order IDs

refund_summary = (
    refund_rows
    .groupby("linked_order_id")
    .agg(
        refunded_gmv=("gmv", lambda x: abs(x.sum()))
    )
    .reset_index()
)

# Link refunds to original delivered orders

refund_analysis = refund_cohort.merge(
    refund_summary,
    left_on="order_id",
    right_on="linked_order_id",
    how="left"
)

refund_analysis["refunded_gmv"] = (
    refund_analysis["refunded_gmv"].fillna(0)
)

# Summarise by original order period

refund_period_summary = (
    refund_analysis
    .groupby("order_period")
    .agg(
        total_orders=("order_id", "nunique"),
        refunded_orders=(
            "refunded_gmv",
            lambda x: (x > 0).sum()
        ),
        original_gmv=("gmv", "sum"),
        refunded_gmv=("refunded_gmv", "sum")
    )
    .reset_index()
)

# Calculate refund rate

refund_period_summary["refund_rate"] = (
    refund_period_summary["refunded_gmv"]
    / refund_period_summary["original_gmv"] * 100
).fillna(0)


# KPI CALCULATIONS


total_refunded_gmv = (
    refund_period_summary["refunded_gmv"].sum()
)

total_refunded_orders = (
    refund_period_summary["refunded_orders"].sum()
)

total_original_gmv = (
    refund_period_summary["original_gmv"].sum()
)

overall_refund_rate = (
    total_refunded_gmv / total_original_gmv * 100
    if total_original_gmv > 0
    else 0
)


# KPI CARDS


col1, col2, col3 = st.columns(3)

col1.metric(
    "Refunded Orders",
    f"{total_refunded_orders:,}"
)

col2.metric(
    "Refunded GMV",
    f"₹{total_refunded_gmv:,.2f}"
)

col3.metric(
    "Overall Refund Rate",
    f"{overall_refund_rate:.2f}%"
)


# DAY VS NIGHT REFUND RATE


fig_refund = px.bar(
    refund_period_summary,
    x="order_period",
    y="refund_rate",
    color="order_period",
    text_auto=".2f",
    title="Refund Rate: Day vs Night",
    color_discrete_map={
        "Day": "#0875D1",
        "Night": "#87CEFA"
    }
)

fig_refund.update_layout(
    template="plotly_white",
    xaxis_title="Order Period",
    yaxis_title="Refund Rate (%)",
    showlegend=False
)

st.plotly_chart(
    fig_refund,
    use_container_width=True
)

# REFUNDED ORDER VOLUME


fig_refund_volume = px.bar(
    refund_period_summary,
    x="order_period",
    y="refunded_orders",
    color="order_period",
    text_auto=True,
    title="Number of Refunded Orders",
    color_discrete_map={
        "Day": "#0875D1",
        "Night": "#87CEFA"
    }
)

fig_refund_volume.update_layout(
    template="plotly_white",
    xaxis_title="Order Period",
    yaxis_title="Refunded Orders",
    showlegend=False
)

st.plotly_chart(
    fig_refund_volume,
    use_container_width=True
)

# FINANCIAL BREAKDOWN


st.subheader("Refund Financial Breakdown")

st.dataframe(
    refund_period_summary.round(2),
    use_container_width=True,
    hide_index=True
)


# EXPERIMENT ANALYSIS


st.divider()



# -----------------------------------
# PREPARE EXPERIMENT DATA
# -----------------------------------

# Keep only delivered night orders since launch
experiment_orders = all_orders[
    (all_orders["status"] == "DELIVERED") &
    (all_orders["is_test"] == False)
].copy()

experiment_orders["created_at_ist"] = pd.to_datetime(
    experiment_orders["created_at_ist"],
    errors="coerce"
)

experiment_orders = experiment_orders[
    (experiment_orders["created_at_ist"] >= "2026-09-28") &
    (experiment_orders["created_at_ist"].dt.hour < 4)
]

# -----------------------------------
# MERGE ASSIGNMENT AND ORDER DATA
# -----------------------------------

# IMPORTANT:
# Confirm the assignment group column name in Step 1 below.

# Normalize customer IDs
experiment_assignment["customer_id"] = (
    experiment_assignment["customer_id"].astype(str)
)

experiment_orders["customer_id"] = (
    experiment_orders["customer_id"].astype(str)
)

# Merge night orders with experiment assignment
experiment_merged = experiment_orders.merge(
    experiment_assignment,
    on="customer_id",
    how="inner"
)


# FREE DELIVERY EXPERIMENT


st.divider()

st.header("Free Delivery Experiment")


# DETECT EXPERIMENT GROUP COLUMN


possible_group_columns = [
    "group",
    "experiment_group",
    "variant",
    "treatment_group",
    "experiment_variant"
]

group_column = next(
    (
        col for col in possible_group_columns
        if col in experiment_assignment.columns
    ),
    None
)

if group_column is None:

    st.error(
        "Experiment group column not found. "
        f"Available columns: {experiment_assignment.columns.tolist()}"
    )

    st.stop()



# CALCULATE EXPERIMENT RESULTS


experiment_assignment[group_column] = (
    experiment_assignment[group_column]
    .astype(str)
    .str.strip()
    .str.lower()
)

experiment_merged[group_column] = (
    experiment_merged[group_column]
    .astype(str)
    .str.strip()
    .str.lower()
)

# Count assigned users in each experiment group
experiment_summary = (
    experiment_assignment
    .groupby(group_column)
    .agg(
        assigned_users=("customer_id", "nunique")
    )
    .reset_index()
)

# Count delivered night orders in each experiment group
night_order_counts = (
    experiment_merged
    .groupby(group_column)
    .agg(
        night_orders=("order_id", "nunique")
    )
    .reset_index()
)

# Merge assigned users and night orders
experiment_summary = experiment_summary.merge(
    night_order_counts,
    on=group_column,
    how="left"
)

experiment_summary["night_orders"] = (
    experiment_summary["night_orders"].fillna(0)
)


# CALCULATE ORDERS PER USER


experiment_summary["orders_per_user"] = (
    experiment_summary["night_orders"]
    / experiment_summary["assigned_users"]
)


# CALCULATE PERCENTAGE LIFT


control_data = experiment_summary[
    experiment_summary[group_column] == "control"
]

treatment_data = experiment_summary[
    experiment_summary[group_column] == "free_delivery"
]

if control_data.empty or treatment_data.empty:

    st.error(
        "Could not find both 'control' and 'free_delivery' "
        "groups. Check the experiment group values."
    )

    st.write("Available groups:", experiment_summary[group_column].tolist())

    st.stop()

control_rate = control_data["orders_per_user"].iloc[0]

treatment_rate = treatment_data["orders_per_user"].iloc[0]

percentage_lift = (
    (treatment_rate - control_rate) / control_rate * 100
    if control_rate > 0
    else 0
)


# KPI CARDS


free_users = treatment_data["assigned_users"].iloc[0]

control_users = control_data["assigned_users"].iloc[0]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Control Orders / User",
    f"{control_rate:.4f}"
)

col2.metric(
    "Free Delivery Orders / User",
    f"{treatment_rate:.4f}"
)

col3.metric(
    "Percentage Lift",
    f"{percentage_lift:+.2f}%"
)


# EXPERIMENT COMPARISON CHART


fig_experiment = px.bar(
    experiment_summary,
    x=group_column,
    y="orders_per_user",
    color=group_column,
    text_auto=".4f",
    title="Night Orders per Assigned User",
    color_discrete_map={
        "control": "#87CEFA",
        "free_delivery": "#0875D1"
    }
)

fig_experiment.update_layout(
    template="plotly_white",
    xaxis_title="Experiment Group",
    yaxis_title="Night Orders per Assigned User",
    showlegend=False
)

st.plotly_chart(
    fig_experiment,
    use_container_width=True
)


# EXPERIMENT SUMMARY TABLE


st.subheader("Experiment Performance Breakdown")

st.dataframe(
    experiment_summary.rename(
        columns={
            group_column: "Experiment Group",
            "assigned_users": "Assigned Users",
            "night_orders": "Night Orders",
            "orders_per_user": "Night Orders per User"
        }
    ).round(4),
    use_container_width=True,
    hide_index=True
)


# BUSINESS INTERPRETATION


if percentage_lift > 0:

    st.success(
        f"Free delivery generated a {percentage_lift:.2f}% "
        "increase in night orders per assigned user "
        "compared with the control group."
    )

elif percentage_lift < 0:

    st.warning(
        f"Free delivery generated a {abs(percentage_lift):.2f}% "
        "decrease in night orders per assigned user "
        "compared with the control group."
    )

else:

    st.info(
        "Free delivery showed no difference in night orders "
        "per assigned user compared with the control group."
    )


# FOOTER

st.divider()

st.caption(
    "Zippto Night Owl | Business Analytics Project"
)