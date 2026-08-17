import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data_loader import load_data

st.set_page_config(page_title="Airport Analytics", layout="wide")

# Load CSS
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

df = load_data()

st.title("🛫 Airport & Route Analytics")
st.markdown("### Analyze Airport Traffic, Routes and Flight Operations")
st.markdown("---")

st.sidebar.header("Airport Filters")

origin = sorted(df["origin"].dropna().unique())
destination = sorted(df["dest"].dropna().unique())

selected_origin = st.sidebar.multiselect(
    "Origin Airport",
    origin,
    default=origin
)

selected_destination = st.sidebar.multiselect(
    "Destination Airport",
    destination,
    default=destination
)

filtered_df = df[
    (df["origin"].isin(selected_origin)) &
    (df["dest"].isin(selected_destination))
]

c1,c2,c3,c4 = st.columns(4)

c1.metric("Flights", len(filtered_df))

c2.metric("Origin Airports",
filtered_df["origin"].nunique())

c3.metric("Destination Airports",
filtered_df["dest"].nunique())

c4.metric("Average Distance",
f"{filtered_df['distance'].mean():.0f} Miles")

st.markdown("---")

origin_df = (
    filtered_df.groupby("origin")
    .size()
    .reset_index(name="Flights")
    .sort_values("Flights", ascending=False)
    .head(10)
)

fig = px.bar(
    origin_df,
    x="origin",
    y="Flights",
    color="Flights",
    title="Top 10 Origin Airports"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")

dest_df = (
    filtered_df.groupby("dest")
    .size()
    .reset_index(name="Flights")
    .sort_values("Flights", ascending=False)
    .head(10)
)

fig = px.bar(
    dest_df,
    x="dest",
    y="Flights",
    color="Flights",
    title="Top 10 Destination Airports"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")


filtered_df["Route"] = (
    filtered_df["origin"] +
    " ➜ " +
    filtered_df["dest"]
)

routes = (
    filtered_df.groupby("Route")
    .size()
    .reset_index(name="Flights")
    .sort_values("Flights", ascending=False)
    .head(15)
)

fig = px.bar(
    routes,
    x="Flights",
    y="Route",
    orientation="h",
    color="Flights",
    title="Top 15 Busiest Routes"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")
fig = px.histogram(
    filtered_df,
    x="distance",
    nbins=40,
    title="Flight Distance Distribution"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")
route_distance = (
    filtered_df.groupby("Route")["distance"]
    .mean()
    .reset_index()
    .sort_values("distance", ascending=False)
    .head(10)
)

fig = px.bar(
    route_distance,
    x="distance",
    y="Route",
    orientation="h",
    color="distance",
    title="Longest Average Routes"
)

fig.update_layout(template="plotly_dark")

st.plotly_chart(fig, width="stretch")
summary = (
    filtered_df.groupby("origin")
    .agg(
        Flights=("origin","count"),
        Avg_Departure_Delay=("dep_delay","mean"),
        Avg_Distance=("distance","mean")
    )
    .reset_index()
)

summary = summary.rename(
    columns={"origin":"Airport"}
)

st.subheader("📋 Airport Performance Summary")

st.dataframe(
    summary.round(2),
    width="stretch"
)

top_origin = origin_df.iloc[0]
top_dest = dest_df.iloc[0]
top_route = routes.iloc[0]

st.markdown("---")

st.success(f"""
## 💡 Airport Insights

✈️ **{top_origin['origin']}** handled the highest number of departures (**{int(top_origin['Flights'])} flights**).

🛬 **{top_dest['dest']}** received the highest number of arrivals (**{int(top_dest['Flights'])} flights**).

🛣️ The busiest route is **{top_route['Route']}** with **{int(top_route['Flights'])} flights**.

📊 The average flight distance across the filtered dataset is **{filtered_df['distance'].mean():.0f} miles**.

These insights help identify high-traffic airports and major routes, supporting better resource planning and operational decision-making.
""")
st.subheader("📥 Download Filtered Data")

csv = filtered_df.to_csv(index=False)

st.download_button(
    label="Download Filtered Data",
    data=csv,
    file_name="executive_overview.csv",
    mime="text/csv"
)