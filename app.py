
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Ferry Operations Analytics",
    page_icon="⛴️",
    layout="wide"
)

st.title("Ferry Capacity Utilization & Operational Efficiency Analytics")
st.caption(
    "Ticket activity analysis for Toronto Island Ferry services | 2015–2025"
)

st.info(
    "Methodology note: The dataset contains ticket sales and redemptions, "
    "but not actual vessel capacity or onboard passenger counts. "
    "Metrics are therefore activity-based proxies, not physical capacity "
    "utilization or confirmed congestion."
)

# ==========================================
# 2. LOAD DATA
# ==========================================

@st.cache_data
def load_data():
    data = pd.read_csv("ferry_analysis_data.csv.gz", compression="gzip")
    data["Timestamp"] = pd.to_datetime(data["Timestamp"])
    data = data.sort_values("Timestamp").reset_index(drop=True)
    return data

df = load_data()

# Global thresholds calculated from the complete dataset
global_high_threshold = df["Total_Activity_Load"].quantile(0.95)
global_low_threshold = df["Total_Activity_Load"].quantile(0.25)
global_redemption_reference = df["Redemption Count"].quantile(0.99)

# ==========================================
# 3. SIDEBAR FILTERS
# ==========================================

st.sidebar.header("Dashboard Filters")

min_date = df["Timestamp"].min().date()
max_date = df["Timestamp"].max().date()

selected_dates = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

selected_seasons = st.sidebar.multiselect(
    "Select season",
    options=["Spring", "Summer", "Autumn", "Winter"],
    default=["Spring", "Summer", "Autumn", "Winter"]
)

granularity = st.sidebar.radio(
    "Select time granularity",
    ["15 Minutes", "Hourly", "Daily"]
)

# ==========================================
# 4. APPLY FILTERS
# ==========================================

if len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date, end_date = min_date, max_date

filtered_df = df[
    (df["Timestamp"].dt.date >= start_date) &
    (df["Timestamp"].dt.date <= end_date) &
    (df["Season"].isin(selected_seasons))
].copy()

if filtered_df.empty:
    st.warning("No records found for the selected filters.")
    st.stop()

# ==========================================
# 5. CALCULATE FILTERED KPIs
# ==========================================

filtered_df = filtered_df.sort_values("Timestamp").copy()

filtered_df["Normalized_Redemption_Index"] = (
    filtered_df["Redemption Count"] /
    global_redemption_reference * 100
).clip(upper=100)

high_activity = (
    filtered_df["Total_Activity_Load"] > global_high_threshold
)

low_activity = (
    filtered_df["Total_Activity_Load"] <= global_low_threshold
)

normalized_index = filtered_df[
    "Normalized_Redemption_Index"
].mean()

congestion_index = high_activity.mean() * 100
idle_percentage = low_activity.mean() * 100

# Consecutive high-activity 15-minute records
time_gap = filtered_df["Timestamp"].diff()

high_mask = high_activity
high_group = (
    (~high_mask) |
    (time_gap != pd.Timedelta(minutes=15))
).cumsum()

high_runs = filtered_df[high_mask].groupby(high_group).size()

longest_run = high_runs.max() if not high_runs.empty else 0
peak_duration = longest_run * 15

# Operational variability based on daily average activity per record
daily_kpi = filtered_df.set_index("Timestamp").resample("D").agg(
    Total_Activity=("Total_Activity_Load", "sum"),
    Recorded_Intervals=("Total_Activity_Load", "count")
)

daily_kpi["Average_Activity"] = (
    daily_kpi["Total_Activity"] /
    daily_kpi["Recorded_Intervals"].replace(0, np.nan)
)

daily_average = daily_kpi["Average_Activity"].dropna()

if len(daily_average) > 1 and daily_average.mean() != 0:
    variability = (
        daily_average.std() / daily_average.mean()
    ) * 100
else:
    variability = 0

# ==========================================
# 6. KPI CARDS
# ==========================================

st.subheader("Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric(
    "Normalized Redemption Activity",
    f"{normalized_index:.2f}%"
)

col2.metric(
    "High-Activity Pressure",
    f"{congestion_index:.2f}%"
)

col3.metric(
    "Low-Activity Records",
    f"{idle_percentage:.2f}%"
)

col4.metric(
    "Peak Activity Run Proxy",
    f"{peak_duration:.0f} min"
)

col5.metric(
    "Operational Variability",
    f"{variability:.2f}%"
)

st.caption(
    "KPI thresholds are based on the complete dataset: "
    f"high activity > {global_high_threshold:.0f}, "
    f"low activity ≤ {global_low_threshold:.0f}."
)

st.divider()


# ==========================================
# 7. CAPACITY ACTIVITY TIMELINE
# ==========================================

st.subheader("Normalized Redemption Activity Timeline")

timeline_df = filtered_df.set_index("Timestamp").sort_index()

# Select the aggregation frequency
frequency_map = {
    "15 Minutes": "15min",
    "Hourly": "h",
    "Daily": "D"
}

selected_frequency = frequency_map[granularity]

# Aggregate redemption activity and count observed records
timeline = timeline_df.resample(selected_frequency).agg(
    Redemption=("Redemption Count", "sum"),
    Recorded_Intervals=("Redemption Count", "count")
)

# Exclude periods with no recorded observations
timeline = timeline[
    timeline["Recorded_Intervals"] > 0
].copy()

# Calculate average redemption activity per observed record
timeline["Average_Redemption"] = (
    timeline["Redemption"] /
    timeline["Recorded_Intervals"]
)

# Normalize using the global 99th percentile reference
timeline["Activity_Value"] = (
    timeline["Average_Redemption"] /
    global_redemption_reference * 100
).clip(upper=100)

timeline = timeline.reset_index()

fig_timeline = px.line(
    timeline,
    x="Timestamp",
    y="Activity_Value",
    title=f"Normalized Redemption Activity - {granularity}",
    labels={
        "Timestamp": "Date and Time",
        "Activity_Value": "Normalized Redemption Activity Index (%)"
    }
)

fig_timeline.update_layout(
    hovermode="x unified",
    xaxis_title="Date and Time",
    yaxis_title="Normalized Redemption Activity (%)"
)

st.plotly_chart(fig_timeline, use_container_width=True)

st.caption(
    "Activity is normalized using average redemption activity "
    "per observed record. Missing intervals are not treated as zero."
)
# ==========================================
# 8. MONTHLY ACTIVITY TREND
# ==========================================

st.subheader("Monthly Activity Trend")

monthly_chart = filtered_df.set_index("Timestamp").resample("MS").agg(
    Sales=("Sales Count", "sum"),
    Redemptions=("Redemption Count", "sum"),
    Total_Activity=("Total_Activity_Load", "sum"),
    Recorded_Intervals=("Total_Activity_Load", "count")
).reset_index()

monthly_chart = monthly_chart[
    monthly_chart["Recorded_Intervals"] > 0
]

fig_monthly = px.line(
    monthly_chart,
    x="Timestamp",
    y=["Sales", "Redemptions"],
    markers=True,
    title="Monthly Ticket Sales and Redemptions",
    labels={
        "Timestamp": "Month",
        "value": "Ticket Count",
        "variable": "Activity Type"
    }
)

st.plotly_chart(fig_monthly, use_container_width=True)

# ==========================================
# 9. WEEKDAY AND HOURLY PATTERNS
# ==========================================

st.subheader("Activity Patterns")

col1, col2 = st.columns(2)

weekday_order = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

with col1:
    weekday_chart = filtered_df.groupby("Weekday").agg(
        Average_Activity=("Total_Activity_Load", "mean")
    ).reindex(weekday_order).reset_index()

    fig_weekday = px.bar(
        weekday_chart,
        x="Weekday",
        y="Average_Activity",
        title="Average Activity by Weekday",
        labels={
            "Average_Activity": "Average Activity per Record",
            "Weekday": "Day"
        }
    )

    st.plotly_chart(fig_weekday, use_container_width=True)

with col2:
    hourly_chart = filtered_df.groupby("Hour").agg(
        Average_Activity=("Total_Activity_Load", "mean")
    ).reset_index()

    fig_hour = px.bar(
        hourly_chart,
        x="Hour",
        y="Average_Activity",
        title="Average Activity by Hour",
        labels={
            "Hour": "Hour of Day",
            "Average_Activity": "Average Activity per Record"
        }
    )

    st.plotly_chart(fig_hour, use_container_width=True)

# ==========================================
# 10. CONGESTION AND IDLE ACTIVITY HEATMAP
# ==========================================

st.subheader("Congestion and Low-Activity Analysis")

heatmap_data = filtered_df.pivot_table(
    index="Weekday",
    columns="Hour",
    values="Total_Activity_Load",
    aggfunc="mean"
)

heatmap_data = heatmap_data.reindex(weekday_order)

fig_heatmap = px.imshow(
    heatmap_data,
    aspect="auto",
    color_continuous_scale="YlOrRd",
    labels={
        "x": "Hour of Day",
        "y": "Weekday",
        "color": "Average Activity"
    },
    title="Activity Intensity Heatmap"
)

st.plotly_chart(fig_heatmap, use_container_width=True)

st.caption(
    "Higher values indicate periods of higher ticket activity. "
    "Lower values indicate periods of lower ticket activity; "
    "neither confirms actual vessel congestion or idle capacity."
)

# ==========================================
# 11. SEASONAL EFFICIENCY COMPARISON
# ==========================================

st.subheader("Seasonal Activity Comparison")

seasonal_chart = filtered_df.groupby(
    "Season", observed=False
).agg(
    Average_Activity=("Total_Activity_Load", "mean"),
    Average_Redemptions=("Redemption Count", "mean"),
    Records=("Timestamp", "count")
).reindex(["Spring", "Summer", "Autumn", "Winter"]).reset_index()

seasonal_chart = seasonal_chart.dropna(
    subset=["Average_Activity"]
)

fig_season = px.bar(
    seasonal_chart,
    x="Season",
    y="Average_Activity",
    text_auto=".2f",
    title="Average Ticket Activity by Season",
    labels={
        "Average_Activity": "Average Activity per Record",
        "Season": "Season"
    }
)

st.plotly_chart(fig_season, use_container_width=True)

# ==========================================
# 12. SALES AND REDEMPTION MIX
# ==========================================

st.subheader("Ticket Activity Mix")

sales_total = filtered_df["Sales Count"].sum()
redemption_total = filtered_df["Redemption Count"].sum()

pie_data = pd.DataFrame({
    "Activity Type": ["Sales", "Redemptions"],
    "Count": [sales_total, redemption_total]
})

fig_pie = px.pie(
    pie_data,
    names="Activity Type",
    values="Count",
    hole=0.4,
    title="Sales vs Redemption Distribution"
)

st.plotly_chart(fig_pie, use_container_width=True)

st.caption(
    "Sales and redemptions are separate ticket activity events. "
    "Their combined total should not be interpreted as unique passengers."
)

# ==========================================
# 13. THRESHOLD-BASED EFFICIENCY ALERTS
# ==========================================

st.subheader("Threshold-Based Activity Alerts")

high_count = int(high_activity.sum())
low_count = int(low_activity.sum())

alert_col1, alert_col2 = st.columns(2)

with alert_col1:
    st.markdown("**High-Activity Alert**")

    if high_count > 0:
        st.warning(
            f"{high_count:,} records exceed the high-activity "
            f"threshold of {global_high_threshold:.0f}."
        )
    else:
        st.success("No records exceeded the high-activity threshold.")

with alert_col2:
    st.markdown("**Low-Activity Alert**")

    if low_count > 0:
        st.info(
            f"{low_count:,} records are at or below the "
            f"low-activity threshold of {global_low_threshold:.0f}."
        )
    else:
        st.success("No records were below the low-activity threshold.")

# ==========================================
# 14. YEARLY ANALYSIS
# ==========================================

st.subheader("Yearly Activity Overview")

yearly_chart = filtered_df.groupby("Year").agg(
    Sales=("Sales Count", "sum"),
    Redemptions=("Redemption Count", "sum"),
    Total_Activity=("Total_Activity_Load", "sum"),
    Average_Activity=("Total_Activity_Load", "mean"),
    Records=("Timestamp", "count")
).reset_index()

fig_yearly = px.bar(
    yearly_chart,
    x="Year",
    y="Average_Activity",
    title="Average Ticket Activity per Record by Year",
    labels={
        "Average_Activity": "Average Activity per Record",
        "Year": "Year"
    }
)

st.plotly_chart(fig_yearly, use_container_width=True)

# ==========================================
# 15. FILTERED DATA TABLE
# ==========================================

with st.expander("View Filtered Data"):
    st.dataframe(
        filtered_df,
        use_container_width=True
    )

st.caption(
    "Ferry Capacity Utilization & Operational Efficiency Analytics System"
)

# ==========================================
# 16. DASHBOARD FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align: center; padding: 15px 0 5px 0;">
        <h4>Ferry Capacity Utilization & Operational Efficiency Analytics</h4>
        <p style="font-size: 13px; color: gray;">
            Toronto Island Ferry Ticket Activity Analysis | 2015–2025
        </p>
        <p style="font-size: 12px; color: gray;">
            Developed as part of the Unified Mentor Data Analytics Internship
        </p>
        <p style="font-size: 11px; color: gray;">
            Analytical indicators represent ticket activity proxies,
            not actual vessel capacity or confirmed passenger congestion.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

