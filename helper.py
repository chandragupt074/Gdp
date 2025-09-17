import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

class HelperClass:
    # Count regions and countries
    def basic_counts(df):
        region = df['Region'].nunique()
        countries = df['Country'].nunique()
        countries_counts = df['Region'].value_counts()
        return region, countries, countries_counts

    # Convert strings to float and fill missing values
    def ConvertToFloatAndFillMissValues(df):
        columns_to_keep_as_int = ['Population', 'Area (sq. mi.)']
        columns_to_skip = ['Region', 'Country'] + columns_to_keep_as_int

        # Convert numeric columns
        for col in df.columns:
            if col not in columns_to_skip and df[col].dtype == 'O':
                df[col] = df[col].str.replace(',', '').astype(float)

        # Fill missing values
        for col in df.columns:
            if df[col].isnull().sum() == 0:
                continue
            if col == 'Climate':
                guess_values = df.groupby('Region')['Climate'].apply(lambda x: x.mode().max())
            else:
                guess_values = df.groupby('Region')[col].median()

            for region in df['Region'].unique():
                df.loc[(df[col].isnull()) & (df['Region'] == region), col] = guess_values[region]

        return df

    # Median GDP, Literacy, Agriculture per region
    def AverageRegionsGDPLiteracyAgriculture(df):
        result = df.groupby('Region')[['GDP ($ per capita)', 'Literacy (%)', 'Agriculture']].median()
        return result

    # Helper: join country names
    def join_countries(data):
        return ', '.join(data.astype(str))

    # Aggregate regional data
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

    # Top 15 GDP countries bar chart
    def plot_gdp_bar_chart(df):
        fig, ax = plt.subplots(figsize=(16, 6))
        top_gdp_countries = df.sort_values('GDP ($ per capita)', ascending=False).head(15)
        mean = pd.DataFrame({'Country': ['World mean'], 'GDP ($ per capita)': [df['GDP ($ per capita)'].mean()]})
        gdps = pd.concat([top_gdp_countries[['Country', 'GDP ($ per capita)']], mean], ignore_index=True)

        sns.barplot(x='Country', y='GDP ($ per capita)', data=gdps, palette='Set1', ax=ax)
        ax.set_xlabel("Country", labelpad=15, fontsize=16)
        ax.set_ylabel("GDP ($ per capita)", labelpad=30, fontsize=16)
        plt.xticks(rotation=45)

        st.pyplot(fig)

    # Top 5 Asian countries GDP & Literacy (Pie Charts)
    def AsiaFiveRegionGDP(df):
        top_five_asia = df[df['Region'].str.strip() == 'ASIA (EX. NEAR EAST)'].nlargest(5, 'Literacy (%)')
        labels = top_five_asia['Country']
        literacy_rates = top_five_asia['Literacy (%)']
        gdp_values = top_five_asia['GDP ($ per capita)']

        fig, axes = plt.subplots(1, 2, figsize=(12, 6))
        axes[0].pie(literacy_rates, labels=labels, autopct='%1.1f%%', startangle=90)
        axes[0].set_title('Literacy Rates')

        axes[1].pie(gdp_values, labels=labels, autopct='%1.1f%%', startangle=90)
        axes[1].set_title('GDP Per Capita')

        plt.tight_layout()
        st.pyplot(fig)

    # Top 5 GDP countries per region
    def EachReginGDP(df):
        regions = df['Region'].unique()
        num_subplots = len(regions)
        num_cols = 5
        num_rows = (num_subplots - 1) // num_cols + 1

        fig, axes = plt.subplots(num_rows, num_cols, figsize=(20, 4 * num_rows), constrained_layout=True)
        axes = axes.ravel()

        colors = plt.cm.tab20c(np.linspace(0, 1, 20))
        autopct = '%1.1f%%'

        for i, region in enumerate(regions):
            ax = axes[i]
            countries = df[df['Region'] == region]
            top_countries = countries.nlargest(5, 'GDP ($ per capita)')

            ax.pie(top_countries['GDP ($ per capita)'],
                   labels=top_countries['Country'],
                   autopct=autopct,
                   startangle=90,
                   colors=colors[:len(top_countries)],
                   shadow=True)
            ax.set_title(f'{region} Region', fontsize=14)

        # Remove empty plots
        for i in range(num_subplots, num_cols * num_rows):
            fig.delaxes(axes[i])

        plt.suptitle("Top 5 GDP Distribution by Region", fontsize=16)
        st.pyplot(fig)
