import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data

st.set_page_config(layout="wide")

# Load CSS
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

df = load_data()

st.title("✈️ Airline Performance Dashboard")
st.markdown("### Compare Airline Operations, Delays & Reliability")
st.markdown("---")

st.sidebar.header("Filter Airlines")

airlines = sorted(df["op_unique_carrier"].dropna().unique())

selected_airline = st.sidebar.multiselect(
    "Select Airline",
    airlines,
    default=airlines
)

filtered_df = df[df["op_unique_carrier"].isin(selected_airline)]

col1,col2,col3,col4 = st.columns(4)

col1.metric(
    "Total Flights",
    len(filtered_df)
)

col2.metric(
    "Airlines",
    filtered_df["op_unique_carrier"].nunique()
)

col3.metric(
    "Avg Departure Delay",
    f"{filtered_df['dep_delay'].mean():.2f} min"
)

col4.metric(
    "Avg Arrival Delay",
    f"{filtered_df['arr_delay'].mean():.2f} min"
)

st.markdown("---")

flight_count = (
    filtered_df
    .groupby("op_unique_carrier")
    .size()
    .reset_index(name="Flights")
    .sort_values("Flights", ascending=False)
)

fig = px.bar(
    flight_count,
    x="op_unique_carrier",
    y="Flights",
    color="Flights",
    title="Flights Operated by Airline"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")

delay = (
    filtered_df
    .groupby("op_unique_carrier")[["dep_delay","arr_delay"]]
    .mean()
    .reset_index()
)

fig = px.bar(
    delay,
    x="op_unique_carrier",
    y=["dep_delay","arr_delay"],
    barmode="group",
    title="Average Departure vs Arrival Delay"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")

bubble = (
    filtered_df
    .groupby("op_unique_carrier")
    .agg(
        Flights=("op_unique_carrier","count"),
        Avg_Dep_Delay=("dep_delay","mean"),
        Avg_Arr_Delay=("arr_delay","mean")
    )
    .reset_index()
)

fig = px.scatter(
    bubble,
    x="Avg_Dep_Delay",
    y="Avg_Arr_Delay",
    size="Flights",
    color="Flights",
    hover_name="op_unique_carrier",
    title="Airline Performance Bubble Chart"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")

cancel = (
    filtered_df
    .groupby("op_unique_carrier")["cancelled"]
    .mean()
    .reset_index()
)

cancel["cancelled"] *= 100

fig = px.bar(
    cancel,
    x="op_unique_carrier",
    y="cancelled",
    color="cancelled",
    title="Cancellation Rate (%)"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")

distance = (
    filtered_df
    .groupby("op_unique_carrier")["distance"]
    .mean()
    .reset_index()
)

fig = px.line(
    distance,
    x="op_unique_carrier",
    y="distance",
    markers=True,
    title="Average Flight Distance"
)


fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")

summary = (
    filtered_df
    .groupby("op_unique_carrier")
    .agg(
        Flights=("op_unique_carrier","count"),
        Avg_Departure_Delay=("dep_delay","mean"),
        Avg_Arrival_Delay=("arr_delay","mean"),
        Avg_Distance=("distance","mean"),
        Cancellation_Rate=("cancelled","mean")
    )
    .reset_index()
)

summary["Cancellation_Rate"] *= 100

st.subheader("📋 Airline Performance Summary")

st.dataframe(
    summary.round(2),
    width="stretch"
)

st.markdown("---")

top_airline = summary.sort_values("Flights", ascending=False).iloc[0]

lowest_delay = summary.sort_values("Avg_Departure_Delay").iloc[0]

highest_cancel = summary.sort_values(
    "Cancellation_Rate",
    ascending=False
).iloc[0]

st.success(f"""
### 📌 Business Insights

- **{top_airline['op_unique_carrier']}** operated the highest number of flights (**{int(top_airline['Flights'])}**).
- **{lowest_delay['op_unique_carrier']}** recorded the lowest average departure delay (**{lowest_delay['Avg_Departure_Delay']:.2f} minutes**).
- **{highest_cancel['op_unique_carrier']}** had the highest cancellation rate (**{highest_cancel['Cancellation_Rate']:.2f}%**).
- These metrics help identify the most efficient and the most challenged airlines in terms of operational performance.
""")
st.subheader("📥 Download Filtered Data")

csv = filtered_df.to_csv(index=False)

st.download_button(
    label="Download Filtered Data",
    data=csv,
    file_name="executive_overview.csv",
    mime="text/csv"
)