
import streamlit as st
import pandas as pd
import plotly.express as px

from data_loader import (
    load_all_data,
    load_rfm_data,
    load_forecast_results,
    load_future_forecast
)

forecast_results = load_forecast_results()
future_forecast = load_future_forecast()


# Page configuration
st.set_page_config(
    page_title="Ecommerce Intelligence Platform",
    page_icon="🛒",
    layout="wide"
)

# Load original datasets
sales_all, customers_all, returns = load_all_data()
rfm = load_rfm_data()

# Dashboard filter options
min_date = sales_all["invoicedate"].min().date()
max_date = sales_all["invoicedate"].max().date()

available_countries = sorted(
    sales_all["country"].dropna().unique().tolist()
)

# Sidebar filters
st.sidebar.header("Dashboard Filters")

date_range = st.sidebar.date_input(
    "Select Invoice Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=available_countries,
    default=available_countries
)

# Handle date selection
if isinstance(date_range, (tuple, list)):
    if len(date_range) == 2:
        start_date, end_date = date_range
    elif len(date_range) == 1:
        start_date = end_date = date_range[0]
    else:
        start_date, end_date = min_date, max_date
else:
    start_date = end_date = date_range

# Check country selection
if not selected_countries:
    st.warning("Please select at least one country.")
    st.stop()

# Filter sales transactions
sales = sales_all[
    sales_all["invoicedate"].dt.date.between(
        start_date, end_date
    )
    & sales_all["country"].isin(selected_countries)
].copy()

# Filter identified-customer transactions
customers = customers_all[
    customers_all["invoicedate"].dt.date.between(
        start_date, end_date
    )
    & customers_all["country"].isin(selected_countries)
].copy()

st.sidebar.caption(
    f"Filtered sales records: {len(sales):,}"
)


# Dashboard title
st.title("🛒 Ecommerce Intelligence Platform")
st.caption(
    "Use the sidebar to filter sales and transaction-based "
    "customer analysis by date and country. "
    "RFM segmentation retains its original full-period snapshot."
)

# Calculate KPIs
total_revenue = sales["revenue"].sum()
total_orders = sales["invoice_no"].nunique()
total_customers = sales["customerid"].nunique()
average_order_value = total_revenue / total_orders if total_orders else 0

# KPI section
st.subheader("Executive Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"£{total_revenue:,.2f}"
)

col2.metric(
    "Total Orders",
    f"{total_orders:,}"
)

col3.metric(
    "Total Customers",
    f"{total_customers:,}"
)

col4.metric(
    "Average Order Value",
    f"£{average_order_value:,.2f}"
)

# Dataset information
st.divider()

st.subheader("Dataset Information")

col1, col2, col3 = st.columns(3)

col1.metric("Sales Records", f"{len(sales):,}")
col2.metric("Customer Records", f"{len(customers):,}")
col3.metric("Returns Records", f"{len(returns):,}")

# Monthly Revenue Analysis
st.divider()

st.subheader("Monthly Revenue Trend")

# Group sales by year and month
monthly_revenue = (
    sales.groupby(["year", "month"], as_index=False)
    ["revenue"]
    .sum()
)

# Create a readable month label
monthly_revenue["month_label"] = pd.to_datetime(
    monthly_revenue["year"].astype(str)
    + "-"
    + monthly_revenue["month"].astype(str)
    + "-01"
).dt.strftime("%b %Y")

# Create interactive line chart

fig = px.line(
    monthly_revenue,
    x="month_label",
    y="revenue",
    markers=True,
    title="Monthly Revenue Over Time",
    labels={
        "month_label": "Month",
        "revenue": "Revenue (£)"
    }
)

fig.update_layout(
    xaxis_title="Month",
    yaxis_title="Revenue (£)",
    hovermode="x unified"
)
fig.update_yaxes(tickformat=",.0f")

st.plotly_chart(fig, use_container_width=True)

# Display monthly revenue table
with st.expander("View Monthly Revenue Data"):
    st.dataframe(monthly_revenue, use_container_width=True)


# Country-wise Revenue Analysis
st.divider()

st.subheader("Top 10 Countries by Revenue")

country_revenue = (
    sales.groupby("country", as_index=False)["revenue"]
    .sum()
    .sort_values("revenue", ascending=False)
    .head(10)
)

fig_country = px.bar(
    country_revenue.sort_values("revenue"),
    x="revenue",
    y="country",
    orientation="h",
    title="Top 10 Countries by Revenue",
    labels={
        "revenue": "Revenue (£)",
        "country": "Country"
    },
    text_auto=",.0f"
)

fig_country.update_layout(
    xaxis_title="Revenue (£)",
    yaxis_title="Country"
)

st.plotly_chart(fig_country, use_container_width=True)

with st.expander("View Country Revenue Data"):
    st.dataframe(country_revenue, use_container_width=True)


# Product Performance Analysis
st.divider()

st.subheader("Top 10 Products by Revenue")

product_revenue = (
    sales.assign(
        description=sales["description"].fillna("Unknown Product")
    )
    .groupby(["stockcode", "description"], as_index=False)
    ["revenue"]
    .sum()
    .sort_values("revenue", ascending=False)
    .head(10)
)

fig_product = px.bar(
    product_revenue.sort_values("revenue"),
    x="revenue",
    y="description",
    orientation="h",
    title="Top 10 Products by Revenue",
    labels={
        "revenue": "Revenue (£)",
        "description": "Product"
    },
    text_auto=",.0f",
    hover_data=["stockcode"]
)

fig_product.update_layout(
    xaxis_title="Revenue (£)",
    yaxis_title="Product"
)

st.plotly_chart(fig_product, use_container_width=True)

with st.expander("View Top 10 Product Data"):
    st.dataframe(product_revenue, use_container_width=True)


# Hourly Sales Analysis
st.divider()

st.subheader("Hourly Sales Performance")

hourly_sales = (
    sales.groupby("hour", as_index=False)
    .agg(
        total_revenue=("revenue", "sum"),
        total_orders=("invoice_no", "nunique")
    )
)

# Revenue by hour
fig_hour = px.bar(
    hourly_sales,
    x="hour",
    y="total_revenue",
    title="Revenue by Hour of Day",
    labels={
        "hour": "Hour of Day",
        "total_revenue": "Revenue (£)"
    },
    text_auto=",.0f"
)

fig_hour.update_layout(
    xaxis=dict(
        tickmode="linear",
        dtick=1
    ),
    xaxis_title="Hour (24-hour format)",
    yaxis_title="Revenue (£)"
)

st.plotly_chart(fig_hour, use_container_width=True)

# Orders by hour
fig_orders = px.line(
    hourly_sales,
    x="hour",
    y="total_orders",
    markers=True,
    title="Orders by Hour of Day",
    labels={
        "hour": "Hour of Day",
        "total_orders": "Number of Orders"
    }
)

fig_orders.update_layout(
    xaxis=dict(
        tickmode="linear",
        dtick=1
    )
)

st.plotly_chart(fig_orders, use_container_width=True)

with st.expander("View Hourly Sales Data"):
    st.dataframe(hourly_sales, use_container_width=True)

# Customer Analytics
st.divider()

st.header("Customer Analytics")

st.subheader("Repeat vs One-Time Customers")

# Count orders per customer
customer_orders = (
    customers.groupby("customerid")["invoice_no"]
    .nunique()
    .reset_index(name="order_count")
)

# Classify customers
customer_orders["customer_type"] = customer_orders[
    "order_count"
].apply(
    lambda x: "Repeat Customer" if x > 1 else "One-Time Customer"
)

# Count customer types
customer_type_counts = (
    customer_orders["customer_type"]
    .value_counts()
    .reset_index()
)

customer_type_counts.columns = ["Customer Type", "Customers"]

# Create pie chart
fig_customer = px.pie(
    customer_type_counts,
    names="Customer Type",
    values="Customers",
    title="Repeat vs One-Time Customers",
    hole=0.45
)

fig_customer.update_traces(
    textinfo="label+percent+value"
)

st.plotly_chart(fig_customer, use_container_width=True)

# Display customer counts
st.dataframe(customer_type_counts, use_container_width=True)


# Top 10 Customers by Revenue
st.divider()

st.subheader("Top 10 Customers by Revenue")

# Convert Customer IDs to strings before grouping
customer_data = customers.copy()
customer_data["customerid"] = (
    customer_data["customerid"].astype("string")
)

# Calculate total revenue for each customer
top_customers = (
    customer_data
    .groupby("customerid", as_index=False)
    .agg(total_revenue=("revenue", "sum"))
    .sort_values("total_revenue", ascending=False)
    .head(10)
)

# Sort for horizontal bar chart
top_customers = top_customers.sort_values(
    "total_revenue",
    ascending=True
)

# Create horizontal bar chart
fig_top_customers = px.bar(
    top_customers,
    x="total_revenue",
    y="customerid",
    orientation="h",
    title="Top 10 Customers by Revenue",
    labels={
        "total_revenue": "Revenue (£)",
        "customerid": "Customer ID"
    },
    text="total_revenue"
)

# Format chart
fig_top_customers.update_traces(
    texttemplate="£%{x:,.0f}",
    textposition="outside"
)

fig_top_customers.update_layout(
    xaxis_title="Revenue (£)",
    yaxis_title="Customer ID",
    yaxis=dict(type="category"),
    showlegend=False
)

st.plotly_chart(
    fig_top_customers,
    use_container_width=True
)

# Display data
with st.expander("View Top 10 Customer Data"):
    st.dataframe(
        top_customers,
        use_container_width=True
    )


# RFM Customer Segmentation
st.divider()

st.header("RFM Customer Segmentation")

# Calculate segment summary
segment_summary = (
    rfm.groupby("customer_segment", as_index=False)
    .agg(
        customers=("customerid", "nunique"),
        revenue=("monetary", "sum"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean")
    )
    .sort_values("customers", ascending=False)
)

# KPI cards
col1, col2, col3 = st.columns(3)

col1.metric(
    "Total RFM Customers",
    f"{rfm['customerid'].nunique():,}"
)

col2.metric(
    "Champions",
    f"{segment_summary.loc[
        segment_summary['customer_segment'] == 'Champions',
        'customers'
    ].sum():,.0f}"
)

col3.metric(
    "High-Value Lapsed",
    f"{segment_summary.loc[
        segment_summary['customer_segment'] == 'High-Value Lapsed',
        'customers'
    ].sum():,.0f}"
)

# Customer distribution chart
st.subheader("Customer Distribution by Segment")

fig_segments = px.bar(
    segment_summary.sort_values("customers"),
    x="customers",
    y="customer_segment",
    orientation="h",
    text="customers",
    title="Number of Customers in Each Segment",
    labels={
        "customers": "Number of Customers",
        "customer_segment": "Customer Segment"
    }
)

fig_segments.update_layout(
    yaxis_title="Customer Segment",
    xaxis_title="Number of Customers",
    showlegend=False
)

st.plotly_chart(fig_segments, use_container_width=True)

# Revenue by segment
st.subheader("Revenue Contribution by Segment")

fig_segment_revenue = px.bar(
    segment_summary.sort_values("revenue"),
    x="revenue",
    y="customer_segment",
    orientation="h",
    text="revenue",
    title="Revenue Generated by Each Customer Segment",
    labels={
        "revenue": "Revenue (£)",
        "customer_segment": "Customer Segment"
    }
)

fig_segment_revenue.update_traces(
    texttemplate="£%{x:,.0f}",
    textposition="outside"
)

fig_segment_revenue.update_layout(
    xaxis_title="Revenue (£)",
    yaxis_title="Customer Segment"
)

st.plotly_chart(
    fig_segment_revenue,
    use_container_width=True
)

# Segment summary table
with st.expander("View RFM Segment Summary"):
    st.dataframe(
        segment_summary.round(2),
        use_container_width=True
    )


# Interactive RFM Segment Explorer
st.divider()

st.subheader("Explore Individual Customer Segments")

# Segment selection
available_segments = sorted(
    rfm["customer_segment"].dropna().unique()
)

selected_segment = st.selectbox(
    "Select a Customer Segment",
    available_segments
)

# Filter customers based on selected segment
segment_customers = (
    rfm[rfm["customer_segment"] == selected_segment]
    .copy()
    .sort_values("monetary", ascending=False)
)

# Segment performance metrics
col1, col2, col3 = st.columns(3)

col1.metric(
    "Customers",
    f"{len(segment_customers):,}"
)

col2.metric(
    "Total Revenue",
    f"£{segment_customers['monetary'].sum():,.2f}"
)

col3.metric(
    "Average Monetary Value",
    f"£{segment_customers['monetary'].mean():,.2f}"
)

# Display customer records
st.subheader(f"{selected_segment} - Customer Details")

st.dataframe(
    segment_customers[
        [
            "customerid",
            "recency",
            "frequency",
            "monetary",
            "R_score",
            "F_score",
            "M_score",
            "RFM_Score"
        ]
    ],
    use_container_width=True,
    hide_index=True
)


# Returns and Cancellations Analysis
st.divider()

st.header("Returns & Cancellations Analysis")

# Apply the existing dashboard date and country filters
returns_filtered = returns[
    returns["invoicedate"].dt.date.between(start_date, end_date)
    & returns["country"].isin(selected_countries)
].copy()

if returns_filtered.empty:
    st.info("No return or cancellation records for the selected filters.")

else:
    # Classify cancellation and return records
    returns_filtered["record_type"] = (
        returns_filtered["invoiceno"]
        .str.startswith("C", na=False)
        .map({
            True: "Cancellation",
            False: "Return"
        })
    )

    # Calculate absolute line value
    returns_filtered["recorded_value"] = (
        returns_filtered["quantity"].abs()
        * returns_filtered["unitprice"]
    )

    # Separate records
    cancellation_data = returns_filtered[
        returns_filtered["record_type"] == "Cancellation"
    ].copy()

    return_data = returns_filtered[
        returns_filtered["record_type"] == "Return"
    ].copy()

    # KPI cards
    st.subheader("Returns and Cancellation Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Cancellation Records",
        f"{len(cancellation_data):,}"
    )

    col2.metric(
        "Cancelled Invoices",
        f"{cancellation_data['invoiceno'].nunique():,}"
    )

    col3.metric(
        "Return Records",
        f"{len(return_data):,}"
    )

    col4.metric(
        "Return Invoices",
        f"{return_data['invoiceno'].nunique():,}"
    )

    # Recorded transaction values
    st.subheader("Recorded Value of Affected Transactions")

    col1, col2 = st.columns(2)

    col1.metric(
        "Cancellation Line Value",
        f"£{cancellation_data['recorded_value'].sum():,.2f}"
    )

    col2.metric(
        "Return Line Value",
        f"£{return_data['recorded_value'].sum():,.2f}"
    )

    # Monthly trend
    st.subheader("Monthly Returns and Cancellations")

    monthly_returns = (
        returns_filtered.assign(
            month=returns_filtered["invoicedate"]
            .dt.to_period("M")
            .astype(str)
        )
        .groupby(["month", "record_type"], as_index=False)
        .agg(
            line_records=("invoiceno", "size"),
            recorded_value=("recorded_value", "sum")
        )
    )

    fig_returns = px.bar(
        monthly_returns,
        x="month",
        y="line_records",
        color="record_type",
        barmode="group",
        title="Monthly Return and Cancellation Records",
        labels={
            "month": "Month",
            "line_records": "Number of Line Records",
            "record_type": "Record Type"
        }
    )

    st.plotly_chart(
        fig_returns,
        use_container_width=True
    )

    # Top returned products
    st.subheader("Top 10 Products in Return Records")

    if not return_data.empty:

        top_return_products = (
            return_data.assign(
                description=return_data["description"].fillna(
                    "Unknown Product"
                )
            )
            .groupby(
                ["stockcode", "description"],
                as_index=False
            )
            .agg(
                returned_quantity=(
                    "quantity",
                    lambda values: values.abs().sum()
                ),
                line_records=("invoiceno", "size")
            )
            .sort_values(
                "returned_quantity",
                ascending=False
            )
            .head(10)
            .sort_values("returned_quantity")
        )

        fig_return_products = px.bar(
            top_return_products,
            x="returned_quantity",
            y="description",
            orientation="h",
            text="returned_quantity",
            title="Top 10 Products by Returned Quantity",
            labels={
                "returned_quantity": "Returned Quantity",
                "description": "Product"
            },
            hover_data=["stockcode", "line_records"]
        )

        st.plotly_chart(
            fig_return_products,
            use_container_width=True
        )

    else:
        st.info("No return records for the selected filters.")

    # Detailed records
    with st.expander("View Returns and Cancellations Data"):
        st.dataframe(
            returns_filtered,
            use_container_width=True,
            hide_index=True
        )


# Machine Learning Insights
st.divider()

st.header("Machine Learning Insights")
st.subheader("Daily Revenue Forecast Model Evaluation")

st.caption(
    "Historical 30-day rolling one-day-ahead backtest. "
    "Random Forest is compared with a seasonal-naive baseline."
)

# Actual and predicted values
actual = forecast_results["actual_revenue"]

rf_predictions = forecast_results[
    "random_forest_prediction"
]

baseline_predictions = forecast_results[
    "seasonal_naive_prediction"
]

# Calculate Random Forest metrics
rf_errors = actual - rf_predictions

rf_mae = rf_errors.abs().mean()
rf_rmse = (rf_errors.pow(2).mean()) ** 0.5

total_actual = actual.abs().sum()

rf_wape = (
    rf_errors.abs().sum() / total_actual * 100
)

# Calculate baseline metrics
baseline_errors = actual - baseline_predictions

baseline_mae = baseline_errors.abs().mean()

baseline_rmse = (
    baseline_errors.pow(2).mean()
) ** 0.5

baseline_wape = (
    baseline_errors.abs().sum() / total_actual * 100
)

# Evaluation KPIs
col1, col2, col3, col4 = st.columns(4)

col1.metric("Random Forest MAE", f"£{rf_mae:,.0f}")

col2.metric("Random Forest RMSE", f"£{rf_rmse:,.0f}")

col3.metric("Random Forest WAPE", f"{rf_wape:.2f}%")

col4.metric("Baseline WAPE", f"{baseline_wape:.2f}%")

# Actual vs predicted revenue
st.subheader("Actual vs Predicted Daily Revenue")

comparison = forecast_results.melt(
    id_vars=["date"],
    value_vars=[
        "actual_revenue",
        "random_forest_prediction",
        "seasonal_naive_prediction"
    ],
    var_name="model",
    value_name="revenue"
)

comparison["model"] = comparison["model"].map({
    "actual_revenue": "Actual Revenue",
    "random_forest_prediction": "Random Forest",
    "seasonal_naive_prediction": "Seasonal Naive"
})

fig_forecast = px.line(
    comparison,
    x="date",
    y="revenue",
    color="model",
    markers=True,
    title="Historical Forecast Evaluation",
    labels={
        "date": "Date",
        "revenue": "Revenue (£)",
        "model": "Series"
    }
)

fig_forecast.update_layout(
    xaxis_title="Date",
    yaxis_title="Revenue (£)",
    hovermode="x unified"
)

st.plotly_chart(
    fig_forecast,
    use_container_width=True
)

# Model comparison
st.subheader("Model Performance Comparison")

model_comparison = pd.DataFrame({
    "Model": ["Random Forest", "Seasonal Naive"],
    "MAE": [rf_mae, baseline_mae],
    "RMSE": [rf_rmse, baseline_rmse],
    "WAPE (%)": [rf_wape, baseline_wape]
})

st.dataframe(
    model_comparison.round(2),
    use_container_width=True,
    hide_index=True
)

with st.expander("View Historical Prediction Results"):
    st.dataframe(
        forecast_results,
        use_container_width=True,
        hide_index=True
    )


# Future Revenue Forecast
st.divider()

st.header("30-Day Future Revenue Forecast")

st.caption(
    "Experimental Random Forest forecast based on historical "
    "sales data ending December 9, 2011."
)

# Forecast metrics
forecast_total = future_forecast["predicted_revenue"].sum()

forecast_average = (
    future_forecast["predicted_revenue"].mean()
)

highest_day = future_forecast.loc[
    future_forecast["predicted_revenue"].idxmax()
]

col1, col2, col3 = st.columns(3)

col1.metric(
    "Predicted 30-Day Revenue",
    f"£{forecast_total:,.2f}"
)

col2.metric(
    "Average Daily Forecast",
    f"£{forecast_average:,.2f}"
)

col3.metric(
    "Highest Predicted Daily Revenue",
    f"£{highest_day['predicted_revenue']:,.2f}"
)

# Forecast line chart
fig_future = px.line(
    future_forecast,
    x="date",
    y="predicted_revenue",
    markers=True,
    title="Predicted Daily Revenue - Next 30 Days",
    labels={
        "date": "Forecast Date",
        "predicted_revenue": "Predicted Revenue (£)"
    }
)

fig_future.update_layout(
    xaxis_title="Date",
    yaxis_title="Predicted Revenue (£)",
    hovermode="x unified"
)

st.plotly_chart(
    fig_future,
    use_container_width=True
)

# Forecast records
with st.expander("View 30-Day Forecast Data"):
    st.dataframe(
        future_forecast,
        use_container_width=True,
        hide_index=True
    )

st.info(
    "These are historical projections for December 10, 2011 "
    "to January 8, 2012. They are experimental estimates, "
    "not guaranteed sales or current forecasts."
)
