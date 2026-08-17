import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_loader import load_data
from utils.metrics import *

st.set_page_config(layout="wide")

# Load CSS
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Load data
df = load_data()

st.title("📊 Executive Overview")
st.markdown("### Airline Operations Summary Dashboard")

st.markdown("---")
st.sidebar.header("Filters")

# Airline Filter
airlines = sorted(df["op_unique_carrier"].dropna().unique())
selected_airlines = st.sidebar.multiselect(
    "Select Airline",
    airlines,
    default=airlines
)

# Month Filter
months = sorted(df["month_name"].dropna().unique())
selected_months = st.sidebar.multiselect(
    "Select Month",
    months,
    default=months
)

# Flight Status
status = sorted(df["flight_status"].dropna().unique())
selected_status = st.sidebar.multiselect(
    "Flight Status",
    status,
    default=status
)

# Apply Filters
filtered_df = df[
    (df["op_unique_carrier"].isin(selected_airlines)) &
    (df["month_name"].isin(selected_months)) &
    (df["flight_status"].isin(selected_status))
]
c1,c2,c3,c4,c5,c6 = st.columns(6)

c1.metric("Flights", len(filtered_df))

c2.metric("Airlines",
filtered_df["op_unique_carrier"].nunique())

c3.metric("Airports",
filtered_df["origin"].nunique())

c4.metric("Avg Dep Delay",
round(filtered_df["dep_delay"].mean(),2))

c5.metric("Avg Arr Delay",
round(filtered_df["arr_delay"].mean(),2))

cancel_rate = (
filtered_df["cancelled"].mean()*100
)

c6.metric("Cancellation %",
f"{cancel_rate:.2f}%")
st.markdown("## 📈 Monthly Flight Trend")

monthly = (
    filtered_df
    .groupby("month_name")
    .size()
    .reset_index(name="Flights")
)

fig = px.line(
    monthly,
    x="month_name",
    y="Flights",
    markers=True,
    title="Monthly Flights"
)

fig.update_layout(
    template="plotly_dark",
    height=450
)

st.plotly_chart(fig, width="stretch")
col1,col2 = st.columns(2)
status = (
    filtered_df
    .groupby("flight_status")
    .size()
    .reset_index(name="Flights")
)

fig = px.pie(
    status,
    names="flight_status",
    values="Flights",
    hole=.6,
    title="Flight Status Distribution"
)

fig.update_layout(template="plotly_dark")

col1.plotly_chart(fig, width="stretch")
airline = (
    filtered_df
    .groupby("op_unique_carrier")
    .size()
    .reset_index(name="Flights")
    .sort_values("Flights",ascending=False)
    .head(10)
)

fig = px.bar(
    airline,
    x="Flights",
    y="op_unique_carrier",
    orientation="h",
    title="Top 10 Airlines"
)

fig.update_layout(
    template="plotly_dark",
    yaxis={'categoryorder':'total ascending'}
)

col2.plotly_chart(fig, width="stretch")
delay = {
    "Carrier": filtered_df["carrier_delay"].sum(),
    "Weather": filtered_df["weather_delay"].sum(),
    "NAS": filtered_df["nas_delay"].sum(),
    "Late Aircraft": filtered_df["late_aircraft_delay"].sum(),
    "Security": filtered_df["security_delay"].sum()
}

delay_df = pd.DataFrame({
    "Cause": delay.keys(),
    "Minutes": delay.values()
})

fig = px.treemap(
    delay_df,
    path=["Cause"],
    values="Minutes",
    title="Delay Cause Analysis"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")

st.markdown("---")

st.subheader("💡 Business Insights")

top_airline = airline.iloc[0]["op_unique_carrier"]

st.success(f"""
✅ Total Flights Analysed : {len(filtered_df):,}

✅ Top Airline : {top_airline}

✅ Average Departure Delay :
{round(filtered_df['dep_delay'].mean(),2)} minutes

✅ Average Arrival Delay :
{round(filtered_df['arr_delay'].mean(),2)} minutes

✅ Cancellation Rate :
{cancel_rate:.2f}%
""")
st.subheader("📥 Download Filtered Data")

csv = filtered_df.to_csv(index=False)

st.download_button(
    label="Download Filtered Data",
    data=csv,
    file_name="executive_overview.csv",
    mime="text/csv"
)