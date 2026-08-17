import pandas as pd
import streamlit as st

@st.cache_data
def load_data():

    df = pd.read_csv(r"C:\Users\SHANKAR VARDHAN\Desktop\SkyPulse Analytics Airline Operations & Performance Intelligence\code\flight_data_2024_sample.csv")

    return df