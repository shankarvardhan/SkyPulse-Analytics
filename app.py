import streamlit as st
import pandas as pd
import streamlit as st

from utils.data_loader import load_data
from utils.metrics import (
    total_flights,
    total_airlines,
    total_airports,
    avg_departure_delay,
    avg_arrival_delay,
    cancellation_rate
)

st.set_page_config(
    page_title="SkyPulse Analytics",
    page_icon="✈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Load Data
df = load_data()

# Sidebar
# st.sidebar.title("✈ SkyPulse Analytics")

# st.sidebar.markdown("---")

# st.sidebar.success("Navigation")

# # st.sidebar.info("""
# Choose a page from the left menu.

# • Executive Overview

# • Airline Performance

# • Airport Analytics

# • Delay Intelligence
# """)

# # Title
# st.title("✈ SkyPulse Analytics")

# st.subheader("Airline Operations & Performance Intelligence")

# st.markdown("---")
st.sidebar.title("✈ SkyPulse Analytics")

st.sidebar.markdown("---")

st.sidebar.success("Navigation")


# st.sidebar.info("""
# Choose a page from the left menu.

# • Executive Overview

# • Airline Performance

# • Airport Analytics

# • Delay Intelligence
# """)

# KPI Cards
c1,c2,c3,c4,c5,c6=st.columns(6)

c1.metric("Flights",total_flights(df))

c2.metric("Airlines",total_airlines(df))

c3.metric("Airports",total_airports(df))

c4.metric("Dep Delay",avg_departure_delay(df))

c5.metric("Arr Delay",avg_arrival_delay(df))

c6.metric("Cancel %",str(cancellation_rate(df))+"%")

st.markdown("---")

# st.image(
#     "assets/airline_bg.jpg",
#     use_container_width=True
# )

st.markdown("""
# Welcome

Welcome to the SkyPulse Analytics Dashboard.

Use the pages in the sidebar to explore:

- Executive Overview
- Airline Performance
- Airport Analytics
- Delay Intelligence
""")