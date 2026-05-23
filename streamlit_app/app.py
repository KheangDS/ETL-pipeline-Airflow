import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from db import fetch_weather_data

st.set_page_config(page_title="Weather Dashboard", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for modern styling
st.markdown("""
    <style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .stat-label {
        font-size: 14px;
        font-weight: 600;
        opacity: 0.9;
    }
    .stat-value {
        font-size: 32px;
        font-weight: 700;
        margin-top: 10px;
    }
    .category-hot {
        background-color: #ff6b6b;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
    }
    .category-warm {
        background-color: #ffa500;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
    }
    .category-cool {
        background-color: #4ecdc4;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
    }
    .category-very-hot {
        background-color: #d32f2f;
        color: white;
        padding: 5px 10px;
        border-radius: 5px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🌦️ Weather Data Dashboard")
st.markdown("*Real-time weather monitoring for Phnom Penh - Powered by PySpark ETL*")

# Sidebar filters
st.sidebar.header("⚙️ Settings")
refresh_interval = st.sidebar.slider("Refresh interval (seconds)", 5, 60, 30)

# Load data
df = fetch_weather_data()

if df.empty:
    st.error("❌ No data available")
else:
    # Convert timestamp
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp', ascending=False)

    # Key Metrics Section
    st.markdown("---")
    st.subheader("📊 Key Metrics")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    latest = df.iloc[0]
    
    with col1:
        st.metric(
            "🌡️ Temperature",
            f"{latest['temperature']:.1f}°C",
            f"{latest['temp_category'].upper()}"
        )
    
    with col2:
        st.metric(
            "💨 Wind Speed",
            f"{latest['windspeed']:.1f} km/h",
            f"{latest['wind_category'].upper()}"
        )
    
    with col3:
        st.metric(
            "🧭 Wind Direction",
            f"{latest['winddirection']:.0f}°"
        )
    
    with col4:
        st.metric(
            "📅 Records",
            len(df)
        )
    
    with col5:
        st.metric(
            "⛅ Weather Code",
            f"{int(latest['weathercode'])}"
        )

    # Weather Category Distribution
    st.markdown("---")
    st.subheader("📈 Weather Categories Analysis")
    
    cat_col1, cat_col2 = st.columns(2)
    
    with cat_col1:
        st.markdown("**Temperature Categories**")
        temp_dist = df['temp_category'].value_counts()
        fig_temp_cat = px.pie(
            values=temp_dist.values,
            names=temp_dist.index,
            color_discrete_map={
                'very_hot': '#d32f2f',
                'hot': '#ff6b6b',
                'warm': '#ffa500',
                'cool': '#4ecdc4'
            },
            hole=0.4
        )
        st.plotly_chart(fig_temp_cat, use_container_width=True)
    
    with cat_col2:
        st.markdown("**Wind Categories**")
        wind_dist = df['wind_category'].value_counts()
        fig_wind_cat = px.pie(
            values=wind_dist.values,
            names=wind_dist.index,
            color_discrete_map={
                'strong': '#d32f2f',
                'moderate': '#ffa500',
                'light': '#4ecdc4'
            },
            hole=0.4
        )
        st.plotly_chart(fig_wind_cat, use_container_width=True)

    # Charts Section
    st.markdown("---")
    st.subheader("📊 Trends")
    
    chart_col1, chart_col2 = st.columns(2)
    
    with chart_col1:
        st.markdown("**🌡️ Temperature Trend**")
        fig_temp = go.Figure()
        fig_temp.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['temperature'],
            mode='lines+markers',
            name='Temperature',
            line=dict(color='#EF553B', width=3),
            marker=dict(size=6)
        ))
        fig_temp.update_layout(
            hovermode='x unified',
            template='plotly_white',
            height=400,
            margin=dict(l=0, r=0, t=20, b=0),
            xaxis_title='Timestamp',
            yaxis_title='Temperature (°C)'
        )
        st.plotly_chart(fig_temp, use_container_width=True)
    
    with chart_col2:
        st.markdown("**💨 Wind Speed Trend**")
        fig_wind = go.Figure()
        fig_wind.add_trace(go.Scatter(
            x=df['timestamp'],
            y=df['windspeed'],
            mode='lines+markers',
            name='Wind Speed',
            line=dict(color='#00CC96', width=3),
            marker=dict(size=6),
            fill='tozeroy'
        ))
        fig_wind.update_layout(
            hovermode='x unified',
            template='plotly_white',
            height=400,
            margin=dict(l=0, r=0, t=20, b=0),
            xaxis_title='Timestamp',
            yaxis_title='Wind Speed (km/h)'
        )
        st.plotly_chart(fig_wind, use_container_width=True)

    # Wind Direction Chart
    st.markdown("---")
    st.subheader("🧭 Wind Direction Distribution")
    fig_direction = go.Figure(data=[
        go.Scatterpolar(
            r=df['windspeed'],
            theta=df['winddirection'],
            fill='toself',
            name='Wind'
        )
    ])
    fig_direction.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, df['windspeed'].max()])),
        height=500,
        template='plotly_white'
    )
    st.plotly_chart(fig_direction, use_container_width=True)

    # Statistics Summary
    st.markdown("---")
    st.subheader("📊 Statistics Summary")
    
    stats_col1, stats_col2, stats_col3, stats_col4 = st.columns(4)
    
    with stats_col1:
        st.metric("🌡️ Avg Temperature", f"{df['temperature'].mean():.2f}°C")
    with stats_col2:
        st.metric("💨 Avg Wind Speed", f"{df['windspeed'].mean():.2f} km/h")
    with stats_col3:
        st.metric("🌡️ Max Temperature", f"{df['temperature'].max():.2f}°C")
    with stats_col4:
        st.metric("💨 Max Wind Speed", f"{df['windspeed'].max():.2f} km/h")

    # Data Table
    st.markdown("---")
    st.subheader("📋 Raw Data")
    
    # Data filtering options
    col1, col2 = st.columns(2)
    with col1:
        rows_to_show = st.slider("Records to display", 5, len(df), 10)
    with col2:
        if st.button("🔄 Refresh Data"):
            st.rerun()
    
    # Display table with all relevant columns
    display_cols = ['timestamp', 'temperature', 'temp_category', 'windspeed', 
                    'wind_category', 'winddirection', 'weathercode', 'year', 'month', 'day']
    available_cols = [col for col in display_cols if col in df.columns]
    
    st.dataframe(
        df.head(rows_to_show)[available_cols],
        use_container_width=True,
        hide_index=True
    )