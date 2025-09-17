import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
import pickle
from helper import HelperClass

# Load the trained model
with open("model_dtr.pkl", "rb") as f:
    model = pickle.load(f)

# ===========================================================
# Main Streamlit App
if __name__ == "__main__":
    # Title
    st.title("Countries GDP Analysis Dashboard and Prediction System")

    # Predictive System
    features = st.text_input("Enter features (comma-separated)")

    if st.button("Predict GDP"):
        try:
            # Convert input features to numeric array
            features = [float(x.strip()) for x in features.split(",")]
            features = np.array(features).reshape(1, -1)

            gdp_pred = model.predict(features)
            st.success(f"Predicted GDP Per Capita: {gdp_pred[0]:,.2f}")
        except Exception as e:
            st.error(f"Error in prediction: {e}")

    # Sidebar - CSV uploader
    st.sidebar.title("Data Uploader")
    file = st.sidebar.file_uploader("Upload CSV File", type=["csv"])

    if file is not None:
        # Reading data
        df = pd.read_csv(file)

        # Calling helper functions
        region, countries, countries_counts = HelperClass.basic_counts(df)
        st.sidebar.write("Total Regions:", region)
        st.sidebar.write("Total Countries:", countries)
        st.sidebar.write("Total Countries Per Region:", countries_counts)

        if st.sidebar.button("Show Analysis Dashboard"):
            df = HelperClass.ConvertToFloatAndFillMissValues(df)

            st.subheader("Data View")
            st.write(df)

            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Average GDP, Literacy, Agriculture Per Region")
                result = HelperClass.AverageRegionsGDPLiteracyAgriculture(df)
                st.write(result)

            with col2:
                st.subheader("Data Aggregation Per Region")
                data_agg = HelperClass.DataAgg(df)
                st.write(data_agg)

            # Top 15 Countries GDP per capita
            st.subheader("Top 15 Countries GDP Per Capita")
            HelperClass.plot_gdp_bar_chart(df)

            # Top 5 Asian Countries GDP, Literacy
            st.subheader("Top 5 Asian Countries GDP & Literacy")
            HelperClass.AsiaFiveRegionGDP(df)

            # Top five countries GDP per each Region
            st.subheader("Top Five Countries GDP Per Each Region")
            HelperClass.EachReginGDP(df)
