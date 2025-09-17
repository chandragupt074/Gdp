import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

class HelperClass:
    # Count regions and countries
    @staticmethod
    def basic_counts(df):
        region = df['Region'].nunique()
        countries = df['Country'].nunique()
        countries_counts = df['Region'].value_counts()
        return region, countries, countries_counts

    # Convert to float and fill missing values
    @staticmethod
    def ConvertToFloatAndFillMissValues(df):
        columns_to_keep_as_int = ['Population', 'Area (sq. mi.)']
        columns_to_skip = ['Region', 'Country'] + columns_to_keep_as_int

        # Convert object columns to float
        for col in df.columns:
            if col not in columns_to_skip and df[col].dtype == 'O':
                df[col] = df[col].str.replace(',', '', regex=False).astype(float)

        # Fill missing values
        for col in df.columns:
            if df[col].isnull().sum() == 0:
                continue
            if col == 'Climate':
                guess_values = df.groupby('Region')['Climate'].apply(lambda x: x.mode().max())
            else:
                guess_values = df.groupby('Region')[col].median()

            for region in df['Region'].unique():
                if region in guess_values:
                    df.loc[(df[col].isnull()) & (df['Region'] == region), col] = guess_values[region]

        return df

    # Median GDP, Literacy, Agriculture by region
    @staticmethod
    def AverageRegionsGDPLiteracyAgriculture(df):
        return df.groupby('Region')[['GDP ($ per capita)', 'Literacy (%)', 'Agriculture']].median()

    # Join countries into a string
    @staticmethod
    def join_countries(data):
        return ', '.join(data.astype(str))

    # Aggregated data per region
    @staticmethod
    def DataAgg(df):
        region_data = df.groupby('Region').agg({
            'Country': HelperClass.join_countries,
            'Population': 'sum',
            'Area (sq. mi.)': 'sum',
            'Pop. Density (per sq. mi.)': 'mean',
            'Coastline (coast/area ratio)': 'mean',
            'Net migration': 'mean',
            'Infant mortality (per 1000 births)': 'mean',
            'GDP ($ per capita)': 'mean',
            'Literacy (%)': 'mean',
            'Phones (per 1000)': 'mean',
            'Arable (%)': 'mean',
            'Crops (%)': 'mean',
            'Other (%)': 'mean',
            'Climate': HelperClass.join_countries,
            'Birthrate': 'mean',
            'Deathrate': 'mean',
            'Agriculture': 'mean',
            'Industry': 'mean',
            'Service': 'mean'
        })
        region_data.reset_index(inplace=True)
        return region_data

    # Bar chart of Top 15 GDP countries
    @staticmethod
    def plot_gdp_bar_chart(df):
        fig, ax = plt.subplots(figsize=(16, 6))
        top_gdp = df.sort_values('GDP ($ per capita)', ascending=False).head(15)
        mean = pd.DataFrame({'Country': ['World mean'],
                             'GDP ($ per capita)': [df['GDP ($ per capita)'].mean()]})
        gdps = pd.concat([top_gdp[['Country', 'GDP ($ per capita)']], mean], ignore_index=True)

        sns.barplot(x='Country', y='GDP ($ per capita)', data=gdps, palette='Set1', ax=ax)
        ax.set_xlabel("Country", fontsize=16, labelpad=15)
        ax.set_ylabel("GDP ($ per capita)", fontsize=16, labelpad=30)
        plt.xticks(rotation=45)
        st.pyplot(fig)

    # Top 5 Asian countries Literacy & GDP (Pie charts)
    @staticmethod
    def AsiaFiveRegionGDP(df):
        asia = df[df['Region'].str.strip() == 'ASIA (EX. NEAR EAST)']
        if asia.empty:
            st.warning("No Asian region data found!")
            return

        asia = asia.nlargest(5, 'Literacy (%)')
        labels = asia['Country']
        literacy_rates = asia['Literacy (%)']
        gdp_values = asia['GDP ($ per capita)']

        fig, axes = plt.subplots(1, 2, figsize=(12, 6))
        axes[0].pie(literacy_rates, labels=labels, autopct='%1.1f%%', startangle=90)
        axes[0].set_title('Literacy Rates')
        axes[1].pie(gdp_values, labels=labels, autopct='%1.1f%%', startangle=90)
        axes[1].set_title('GDP Per Capita')
        plt.tight_layout()
        st.pyplot(fig)

    # Top 5 GDP countries per Region (Pie charts grid)
    @staticmethod
    def EachReginGDP(df):
        regions = df['Region'].unique()
        num_subplots = len(regions)
        num_cols = 5
        num_rows = (num_subplots - 1) // num_cols + 1

        fig, axes = plt.subplots(num_rows, num_cols, figsize=(20, 4 * num_rows), constrained_layout=True)
        axes = axes.ravel()

        for i, region in enumerate(regions):
            ax = axes[i]
            countries = df[df['Region'] == region]
            if countries.empty:
                continue

            top_countries = countries.nlargest(5, 'GDP ($ per capita)')
            if top_countries.empty:
                continue

            colors = plt.cm.tab20c(np.linspace(0, 1, len(top_countries)))
            ax.pie(top_countries['GDP ($ per capita)'],
                   labels=top_countries['Country'],
                   autopct='%1.1f%%',
                   startangle=90,
                   colors=colors,
                   shadow=True)
            ax.set_title(f'{region} Region', fontsize=14)

        # Hide unused subplots safely
        for j in range(num_subplots, len(axes)):
            fig.delaxes(axes[j])

        plt.suptitle("Top 5 GDP Distribution by Region", fontsize=16)
        st.pyplot(fig)
