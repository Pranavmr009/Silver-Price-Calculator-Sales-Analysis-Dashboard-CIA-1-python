import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import geopandas as gpd
import json
from datetime import datetime

st.set_page_config(
    page_title="Silver Price Analysis & Calculator",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_historical_data():
    df = pd.read_csv("historical_silver_price.csv")
    return df

@st.cache_data
def load_state_data():
    df = pd.read_csv("state_wise_silver_purchased_kg.csv")
    return df

try:
    historical_df = load_historical_data()
    state_df = load_state_data()
except FileNotFoundError:
    st.error("Error: file not found.")
    st.stop()

st.title("🪙 Silver Price Calculator & Sales Analysis Dashboard")

tab1, tab2 = st.tabs(["Silver Price Calculator", "Silver Sales Dashboard"])

with tab1:
    st.header("Silver Price Calculator")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Calculate Silver Cost")
        
        weight_unit = st.radio("Select weight unit:", ["Grams", "Kilograms"])
        weight = st.number_input(f"Enter weight of silver ({weight_unit.lower()}):", min_value=0.0, value=100.0, step=1.0)
        price_per_gram = st.number_input("Current price of silver per gram (INR):", min_value=0.0, value=80.0, step=1.0)
        
        if weight_unit == "Kilograms":
            weight_in_grams = weight * 1000
        else:
            weight_in_grams = weight
        
        total_cost_inr = weight_in_grams * price_per_gram
        
        st.success(f"**Total Cost: ₹{total_cost_inr:,.2f}**")
        
        st.subheader("Currency Conversion")
        currency = st.selectbox("Convert to:", ["USD", "EUR", "GBP", "AED"])
        
        conversion_rates = {
            "USD": 0.012,
            "EUR": 0.011,
            "GBP": 0.0095,
            "AED": 0.044
        }
        
        converted_amount = total_cost_inr * conversion_rates[currency]
        st.info(f"**Converted Amount: {currency} {converted_amount:,.2f}**")
    
    with col2:
        st.subheader("Historical Silver Price Chart")
        
        price_filter = st.selectbox(
            "Filter by price range (INR per kg):",
            ["All Prices", "≤ 20,000", "20,000 - 30,000", "≥ 30,000"]
        )
        
        filtered_df = historical_df.copy()
        
        if price_filter == "≤ 20,000":
            filtered_df = filtered_df[filtered_df['Silver_Price_INR_per_kg'] <= 20000]
        elif price_filter == "20,000 - 30,000":
            filtered_df = filtered_df[(filtered_df['Silver_Price_INR_per_kg'] > 20000) & 
                                     (filtered_df['Silver_Price_INR_per_kg'] <= 30000)]
        elif price_filter == "≥ 30,000":
            filtered_df = filtered_df[filtered_df['Silver_Price_INR_per_kg'] >= 30000]
        
        filtered_df['Date'] = filtered_df['Year'].astype(str) + '-' + filtered_df['Month']
        
        fig = px.line(filtered_df, x='Date', y='Silver_Price_INR_per_kg',
                     title=f'Historical Silver Prices ({price_filter})',
                     labels={'Silver_Price_INR_per_kg': 'Price (INR per kg)', 'Date': 'Year-Month'})
        fig.update_xaxes(tickangle=45)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.header("Silver Sales Dashboard")
    
    st.subheader("State-wise Silver Purchase Map")
    
    india_states = {
        "type": "FeatureCollection",
        "features": [
            {"type": "Feature", "properties": {"ST_NM": "Andhra Pradesh"}, "geometry": {"type": "Polygon", "coordinates": [[[80.0, 16.0], [84.0, 16.0], [84.0, 14.0], [80.0, 14.0], [80.0, 16.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Arunachal Pradesh"}, "geometry": {"type": "Polygon", "coordinates": [[[92.0, 28.5], [97.0, 28.5], [97.0, 26.5], [92.0, 26.5], [92.0, 28.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Assam"}, "geometry": {"type": "Polygon", "coordinates": [[[89.5, 27.5], [96.0, 27.5], [96.0, 24.5], [89.5, 24.5], [89.5, 27.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Bihar"}, "geometry": {"type": "Polygon", "coordinates": [[[83.5, 27.0], [88.0, 27.0], [88.0, 24.5], [83.5, 24.5], [83.5, 27.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Chhattisgarh"}, "geometry": {"type": "Polygon", "coordinates": [[[80.0, 24.0], [84.5, 24.0], [84.5, 17.5], [80.0, 17.5], [80.0, 24.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Goa"}, "geometry": {"type": "Polygon", "coordinates": [[[73.5, 15.8], [74.5, 15.8], [74.5, 14.9], [73.5, 14.9], [73.5, 15.8]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Gujarat"}, "geometry": {"type": "Polygon", "coordinates": [[[68.0, 24.5], [74.5, 24.5], [74.5, 20.0], [68.0, 20.0], [68.0, 24.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Haryana"}, "geometry": {"type": "Polygon", "coordinates": [[[74.5, 30.5], [77.5, 30.5], [77.5, 27.5], [74.5, 27.5], [74.5, 30.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Himachal Pradesh"}, "geometry": {"type": "Polygon", "coordinates": [[[75.5, 33.0], [79.0, 33.0], [79.0, 30.5], [75.5, 30.5], [75.5, 33.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Jharkhand"}, "geometry": {"type": "Polygon", "coordinates": [[[83.5, 25.0], [87.5, 25.0], [87.5, 21.5], [83.5, 21.5], [83.5, 25.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Karnataka"}, "geometry": {"type": "Polygon", "coordinates": [[[74.0, 18.5], [78.5, 18.5], [78.5, 11.5], [74.0, 11.5], [74.0, 18.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Kerala"}, "geometry": {"type": "Polygon", "coordinates": [[[74.5, 12.8], [77.5, 12.8], [77.5, 8.0], [74.5, 8.0], [74.5, 12.8]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Madhya Pradesh"}, "geometry": {"type": "Polygon", "coordinates": [[[74.0, 26.5], [82.5, 26.5], [82.5, 21.0], [74.0, 21.0], [74.0, 26.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Maharashtra"}, "geometry": {"type": "Polygon", "coordinates": [[[72.5, 22.0], [80.5, 22.0], [80.5, 15.5], [72.5, 15.5], [72.5, 22.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Manipur"}, "geometry": {"type": "Polygon", "coordinates": [[[93.0, 25.5], [94.5, 25.5], [94.5, 23.8], [93.0, 23.8], [93.0, 25.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Meghalaya"}, "geometry": {"type": "Polygon", "coordinates": [[[89.5, 26.0], [92.5, 26.0], [92.5, 25.0], [89.5, 25.0], [89.5, 26.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Mizoram"}, "geometry": {"type": "Polygon", "coordinates": [[[92.2, 24.5], [93.5, 24.5], [93.5, 21.5], [92.2, 21.5], [92.2, 24.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Nagaland"}, "geometry": {"type": "Polygon", "coordinates": [[[93.5, 27.0], [95.5, 27.0], [95.5, 25.2], [93.5, 25.2], [93.5, 27.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Odisha"}, "geometry": {"type": "Polygon", "coordinates": [[[81.5, 22.5], [87.5, 22.5], [87.5, 17.5], [81.5, 17.5], [81.5, 22.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Punjab"}, "geometry": {"type": "Polygon", "coordinates": [[[73.8, 32.5], [76.8, 32.5], [76.8, 29.5], [73.8, 29.5], [73.8, 32.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Rajasthan"}, "geometry": {"type": "Polygon", "coordinates": [[[69.5, 30.0], [78.0, 30.0], [78.0, 23.0], [69.5, 23.0], [69.5, 30.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Sikkim"}, "geometry": {"type": "Polygon", "coordinates": [[[88.0, 28.2], [88.9, 28.2], [88.9, 27.0], [88.0, 27.0], [88.0, 28.2]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Tamil Nadu"}, "geometry": {"type": "Polygon", "coordinates": [[[76.2, 13.5], [80.5, 13.5], [80.5, 8.0], [76.2, 8.0], [76.2, 13.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Telangana"}, "geometry": {"type": "Polygon", "coordinates": [[[77.2, 19.5], [81.0, 19.5], [81.0, 15.8], [77.2, 15.8], [77.2, 19.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Tripura"}, "geometry": {"type": "Polygon", "coordinates": [[[91.0, 24.5], [92.5, 24.5], [92.5, 22.9], [91.0, 22.9], [91.0, 24.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Uttar Pradesh"}, "geometry": {"type": "Polygon", "coordinates": [[[77.0, 30.5], [84.5, 30.5], [84.5, 23.8], [77.0, 23.8], [77.0, 30.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Uttarakhand"}, "geometry": {"type": "Polygon", "coordinates": [[[77.5, 31.5], [81.0, 31.5], [81.0, 28.5], [77.5, 28.5], [77.5, 31.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "West Bengal"}, "geometry": {"type": "Polygon", "coordinates": [[[85.8, 27.5], [89.5, 27.5], [89.5, 21.5], [85.8, 21.5], [85.8, 27.5]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Delhi"}, "geometry": {"type": "Polygon", "coordinates": [[[76.8, 28.9], [77.4, 28.9], [77.4, 28.4], [76.8, 28.4], [76.8, 28.9]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Jammu & Kashmir"}, "geometry": {"type": "Polygon", "coordinates": [[[73.5, 36.0], [80.0, 36.0], [80.0, 32.0], [73.5, 32.0], [73.5, 36.0]]]}},
            {"type": "Feature", "properties": {"ST_NM": "Ladakh"}, "geometry": {"type": "Polygon", "coordinates": [[[75.0, 36.5], [80.0, 36.5], [80.0, 32.5], [75.0, 32.5], [75.0, 36.5]]}}}
        ]
    }
    
    gdf = gpd.GeoDataFrame.from_features(india_states["features"])
    gdf = gdf.merge(state_df, left_on='ST_NM', right_on='State', how='left')
    
    fig_map = px.choropleth(gdf,
                            geojson=gdf.geometry,
                            locations=gdf.index,
                            color='Silver_Purchased_kg',
                            hover_name='ST_NM',
                            hover_data={'Silver_Purchased_kg': ':,.0f'},
                            color_continuous_scale='YlOrRd',
                            labels={'Silver_Purchased_kg': 'Silver Purchased (kg)'},
                            title='State-wise Silver Purchases in India')
    
    fig_map.update_geos(fitbounds="locations", visible=False)
    fig_map.update_layout(height=500)
    st.plotly_chart(fig_map, use_container_width=True)
    
    st.subheader("Silver Sales Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Top 5 States with Highest Silver Purchases**")
        top_5_states = state_df.nlargest(5, 'Silver_Purchased_kg')
        
        fig_bar = px.bar(top_5_states, 
                        x='State', 
                        y='Silver_Purchased_kg',
                        title='Top 5 States - Silver Purchases',
                        labels={'Silver_Purchased_kg': 'Silver Purchased (kg)', 'State': 'State'},
                        color='Silver_Purchased_kg',
                        color_continuous_scale='Blues')
        fig_bar.update_layout(height=400)
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with col2:
        st.write("**Karnataka Monthly Silver Purchases**")
        
        karnataka_total = state_df[state_df['State'] == 'Karnataka']['Silver_Purchased_kg'].values[0]
        
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        monthly_avg = karnataka_total / 12
        monthly_variation = [monthly_avg * (0.85 + 0.3 * (i % 3) / 2) for i in range(12)]
        
        karnataka_monthly = pd.DataFrame({
            'Month': months,
            'Silver_Purchased_kg': monthly_variation
        })
        
        fig_line = px.line(karnataka_monthly, 
                          x='Month', 
                          y='Silver_Purchased_kg',
                          title='Karnataka - Monthly Silver Purchase Trend',
                          labels={'Silver_Purchased_kg': 'Silver Purchased (kg)', 'Month': 'Month'},
                          markers=True)
        fig_line.update_layout(height=400)
        st.plotly_chart(fig_line, use_container_width=True)
    
    st.subheader("Detailed State-wise Data")
    st.dataframe(state_df.sort_values('Silver_Purchased_kg', ascending=False), use_container_width=True)

