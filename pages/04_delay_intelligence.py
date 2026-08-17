import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from utils.data_loader import load_data

st.set_page_config(page_title="Delay Intelligence", layout="wide")

# Load CSS
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

df = load_data()

st.title("⏱️ Delay Intelligence & Operational Insights")
st.markdown("### Monitor Delay Trends, Flight Performance and Operational Efficiency")
st.markdown("---")

st.sidebar.header("Delay Filters")

months = sorted(df["month_name"].dropna().unique())

selected_months = st.sidebar.multiselect(
    "Select Month",
    months,
    default=months
)

delay_categories = sorted(df["delay_category"].dropna().unique())

selected_delay = st.sidebar.multiselect(
    "Delay Category",
    delay_categories,
    default=delay_categories
)

filtered_df = df[
    (df["month_name"].isin(selected_months)) &
    (df["delay_category"].isin(selected_delay))
]

col1,col2,col3,col4 = st.columns(4)

col1.metric(
    "Average Departure Delay",
    f"{filtered_df['dep_delay'].mean():.2f} min"
)

col2.metric(
    "Average Arrival Delay",
    f"{filtered_df['arr_delay'].mean():.2f} min"
)

col3.metric(
    "Maximum Departure Delay",
    f"{filtered_df['dep_delay'].max():.0f} min"
)

col4.metric(
    "On-Time Flights",
    filtered_df[filtered_df["flight_status"]=="On Time"].shape[0]
)

st.markdown("---")

monthly = (
    filtered_df
    .groupby("month_name")[["dep_delay","arr_delay"]]
    .mean()
    .reset_index()
)

fig = px.line(
    monthly,
    x="month_name",
    y=["dep_delay","arr_delay"],
    markers=True,
    title="Monthly Delay Trend"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch", key="monthly_delay_trend"
)

delay = (
    filtered_df
    .groupby("delay_category")
    .size()
    .reset_index(name="Flights")
)

fig = px.pie(
    delay,
    names="delay_category",
    values="Flights",
    hole=.55,
    title="Delay Category Distribution"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch",key="delay_category_distribution")

status = (
    filtered_df
    .groupby("flight_status")
    .size()
    .reset_index(name="Flights")
)

fig = px.bar(
    status,
    x="flight_status",
    y="Flights",
    color="Flights",
    title="Flight Status Analysis"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch",  key="flight_status_distribution")
fig = px.box(
    filtered_df,
    y="dep_delay",
    title="Departure Delay Distribution"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch", key="departure_delay_boxplot")

airport_delay = (
    filtered_df
    .groupby("origin")["dep_delay"]
    .mean()
    .reset_index()
    .sort_values("dep_delay", ascending=False)
    .head(10)
)

fig = px.bar(
    airport_delay,
    x="origin",
    y="dep_delay",
    color="dep_delay",
    title="Top 10 Airports with Highest Departure Delay"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch",key="airport_departure_delay")

corr = filtered_df[
    [
        "dep_delay",
        "arr_delay",
        "distance",
        "air_time"
    ]
].corr()

fig = px.imshow(
    corr,
    text_auto=True,
    color_continuous_scale="Viridis",
    title="Correlation Heatmap"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch", key="correlation_heatmap")

corr = filtered_df[
    [
        "dep_delay",
        "arr_delay",
        "distance",
        "air_time"
    ]
].corr()

fig = px.imshow(
    corr,
    text_auto=True,
    color_continuous_scale="Viridis",
    title="Correlation Heatmap"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch",key="correlation chart")

summary = (
    filtered_df
    .groupby("delay_category")
    .agg(
        Flights=("delay_category","count"),
        Avg_Departure_Delay=("dep_delay","mean"),
        Avg_Arrival_Delay=("arr_delay","mean")
    )
    .reset_index()
)

st.subheader("📋 Delay Summary")

st.dataframe(
    summary.round(2),
    width="stretch",key="delay Category"
)
highest_delay = airport_delay.iloc[0]

st.markdown("---")

st.success(f"""
## 🤖 AI Operational Insights

✈️ Average Departure Delay: **{filtered_df['dep_delay'].mean():.2f} minutes**

🛬 Average Arrival Delay: **{filtered_df['arr_delay'].mean():.2f} minutes**

🚨 Airport with Highest Departure Delay: **{highest_delay['origin']}**

📈 Highest Average Delay: **{highest_delay['dep_delay']:.2f} minutes**

💡 Recommendation:
Focus operational improvements on high-delay airports, optimize aircraft turnaround time, improve gate allocation, and enhance scheduling to reduce delays and improve on-time performance.
""")
st.subheader("📥 Download Filtered Data")

csv = filtered_df.to_csv(index=False)

st.download_button(
    label="Download Filtered Data",
    data=csv,
    file_name="executive_overview.csv",
    mime="text/csv"
)