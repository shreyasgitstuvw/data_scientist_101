"""
Streamlit Dashboard for Market Sentiment & Trader Behavior Analysis

Interactive web application to explore analysis results, predictions, and clusters.

Usage:
    streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from data_processing import (
    load_sentiment_data, load_trader_data, process_trader_data,
    merge_sentiment_trader_data, calculate_trader_metrics, segment_traders
)

# Page config
st.set_page_config(
    page_title="Market Sentiment Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .reportview-container .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 10px;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)


# @st.cache_data  # Removed: was freezing stale segmentation results
def load_all_data():
    """Load and process all data with caching."""
    # Load sentiment data
    sentiment_df = load_sentiment_data('data/fear_greed_index.csv')

    # Load trader data
    trader_files = ['data/historical_data00.csv', 'data/historical_data01.csv']
    trader_df_raw = load_trader_data(trader_files)
    trader_df = process_trader_data(trader_df_raw)

    # Merge and calculate metrics
    merged_df = merge_sentiment_trader_data(sentiment_df, trader_df)
    merged_df_clean = merged_df[merged_df['sentiment_binary'].notna()].copy()

    daily_metrics = calculate_trader_metrics(merged_df_clean)
    daily_metrics, trader_stats = segment_traders(daily_metrics)

    return sentiment_df, merged_df_clean, daily_metrics, trader_stats


# @st.cache_data  # Removed: was freezing stale segmentation results
def load_cluster_data():
    """Load cluster assignments if available."""
    try:
        cluster_assignments = pd.read_csv('outputs/tables/trader_cluster_assignments.csv')
        return cluster_assignments
    except:
        return None


# Load data
with st.spinner('Loading data...'):
    sentiment_df, merged_df, daily_metrics, trader_stats = load_all_data()
    cluster_assignments = load_cluster_data()

# Sidebar
st.sidebar.title("📊 Navigation")
page = st.sidebar.radio(
    "Go to",
    ["Overview", "Sentiment Analysis", "Trader Behavior", "Segments", "Predictions", "Clusters"]
)

st.sidebar.markdown("---")
if st.sidebar.button("🔄 Reload Data"):
    st.rerun()

st.markdown(
    """
    <style>
    /* Target the label (the title of the metric) */
    [data-testid="stSidebar"] [data-testid="stMetricLabel"] {
        color: #1a1a1a !important;
        font-weight: bold;
    }

    /* Target the value (the number itself) */
    [data-testid="stSidebar"] [data-testid="stMetricValue"] {
        color: #000000 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown("---")
st.sidebar.markdown("### 📈 Quick Stats")
st.sidebar.metric("Total Trades", f"{len(merged_df):,}")
st.sidebar.metric("Unique Traders", f"{trader_stats['account'].nunique()}")
st.sidebar.metric("Total Volume", f"${merged_df['Size USD'].sum() / 1e9:.2f}B")
st.sidebar.metric("Net PnL", f"${merged_df['net_pnl'].sum() / 1e6:.2f}M")

st.markdown(
    """
    <style>
    /* Target Metric Labels (Titles) */
    [data-testid="stMetricLabel"] p {
        color: #000000 !important;
        font-weight: bold !important;
    }

    /* Target Metric Values (Numbers) */
    [data-testid="stMetricValue"] div {
        color: #000000 !important;
    }

    /* Target Metric Delta (Small sub-text below the number) */
    [data-testid="stMetricDelta"] div {
        color: #333333 !important; /* Slightly softer black for contrast */
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ===========================
# PAGE: Overview
# ===========================
if page == "Overview":
    st.title("🎯 Market Sentiment & Trader Behavior Analysis")
    st.markdown("### Interactive Dashboard for Exploring Analysis Results")

    st.markdown("---")

    # Key metrics in columns
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Trading Days",
            f"{daily_metrics['date'].nunique()}",
            "May 2023 - May 2025"
        )

    with col2:
        st.metric(
            "Avg Daily PnL",
            f"${daily_metrics['total_pnl'].mean():,.0f}",
            f"{daily_metrics['total_pnl'].median():,.0f} median"
        )

    with col3:
        st.metric(
            "Avg Win Rate",
            f"{daily_metrics['win_rate'].mean():.1%}",
            f"±{daily_metrics['win_rate'].std():.1%}"
        )

    with col4:
        st.metric(
            "Avg Position Size",
            f"${daily_metrics['leverage_proxy'].mean():,.0f}",
            f"Proxy for risk appetite"
        )

    st.markdown("---")

    # Main insights
    st.markdown("### 🔍 Key Findings")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        **📊 Performance by Sentiment:**
        - **Fear Days:** Higher mean PnL ($5,037) but lower median
        - **Greed Days:** Lower mean PnL ($4,067) but higher median
        - **Win Rate:** 6 percentage points higher during Fear (57% vs 51%)
        """)

        st.markdown("""
        **🎯 Behavioral Changes:**
        - **Trade Frequency:** 37% higher during Fear
        - **Leverage Usage:** 50% MORE during Fear (risky!)
        - **Position Sizes:** 43% larger during Fear
        """)

    with col2:
        # Sentiment distribution pie chart
        sentiment_dist = sentiment_df['sentiment_binary'].value_counts()
        fig = px.pie(
            values=sentiment_dist.values,
            names=sentiment_dist.index,
            title="Sentiment Distribution",
            color=sentiment_dist.index,
            color_discrete_map={'Fear': '#e74c3c', 'Greed': '#2ecc71', 'Neutral': '#95a5a6'}
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    st.markdown("### 📖 How to Use This Dashboard")
    st.markdown("""
    Navigate using the sidebar to explore different aspects:
    - **Sentiment Analysis**: Deep dive into Fear & Greed patterns
    - **Trader Behavior**: Analyze how traders respond to sentiment
    - **Segments**: Compare different trader profiles
    - **Predictions**: View predictive model results (if available)
    - **Clusters**: Explore behavioral archetypes (if available)
    """)

# ===========================
# PAGE: Sentiment Analysis
# ===========================
elif page == "Sentiment Analysis":
    st.title("📈 Sentiment Analysis")

    # Sentiment over time
    st.markdown("### Sentiment Timeline")

    fig = go.Figure()

    colors = {'Fear': '#e74c3c', 'Greed': '#2ecc71', 'Neutral': '#95a5a6'}
    for sentiment in ['Fear', 'Greed', 'Neutral']:
        mask = sentiment_df['sentiment_binary'] == sentiment
        fig.add_trace(go.Scatter(
            x=sentiment_df[mask]['date'],
            y=sentiment_df[mask]['value'],
            mode='markers',
            name=sentiment,
            marker=dict(color=colors[sentiment], size=4),
            opacity=0.6
        ))

    fig.update_layout(
        title="Fear & Greed Index Over Time",
        xaxis_title="Date",
        yaxis_title="Sentiment Value",
        hovermode='closest',
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Performance by sentiment
    st.markdown("### Performance by Sentiment")

    col1, col2 = st.columns(2)

    with col1:
        # PnL comparison
        sentiment_pnl = daily_metrics.groupby('sentiment_binary')['total_pnl'].agg(['mean', 'median', 'std'])

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=sentiment_pnl.index,
            y=sentiment_pnl['mean'],
            name='Mean',
            marker_color=['#e74c3c' if x == 'Fear' else '#2ecc71' if x == 'Greed' else '#95a5a6'
                          for x in sentiment_pnl.index]
        ))

        fig.update_layout(
            title="Mean Daily PnL by Sentiment",
            yaxis_title="PnL ($)",
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Win rate comparison
        sentiment_winrate = daily_metrics.groupby('sentiment_binary')['win_rate'].mean()

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=sentiment_winrate.index,
            y=sentiment_winrate.values,
            marker_color=['#e74c3c' if x == 'Fear' else '#2ecc71' if x == 'Greed' else '#95a5a6'
                          for x in sentiment_winrate.index]
        ))

        fig.update_layout(
            title="Average Win Rate by Sentiment",
            yaxis_title="Win Rate",
            yaxis_tickformat='.0%',
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

# ===========================
# PAGE: Trader Behavior
# ===========================
elif page == "Trader Behavior":
    st.title("👤 Trader Behavior Analysis")

    st.markdown("### How Traders Change Behavior Based on Sentiment")

    col1, col2 = st.columns(2)

    with col1:
        # Trade frequency
        freq_data = daily_metrics.groupby('sentiment_binary')['num_trades'].mean()

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=freq_data.index,
            y=freq_data.values,
            marker_color=['#e74c3c' if x == 'Fear' else '#2ecc71' if x == 'Greed' else '#95a5a6'
                          for x in freq_data.index]
        ))

        fig.update_layout(
            title="Average Trades per Day by Sentiment",
            yaxis_title="Number of Trades",
            height=350
        )

        st.plotly_chart(fig, use_container_width=True)

        # Long ratio
        long_ratio_data = daily_metrics.groupby('sentiment_binary')['long_ratio'].mean()

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=long_ratio_data.index,
            y=long_ratio_data.values,
            marker_color=['#e74c3c' if x == 'Fear' else '#2ecc71' if x == 'Greed' else '#95a5a6'
                          for x in long_ratio_data.index]
        ))

        fig.add_hline(y=0.5, line_dash="dash", line_color="gray",
                      annotation_text="Neutral (50/50)")

        fig.update_layout(
            title="Long Bias by Sentiment",
            yaxis_title="Long Ratio",
            yaxis_tickformat='.0%',
            height=350
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Leverage usage
        leverage_data = daily_metrics.groupby('sentiment_binary')['leverage_proxy'].mean()

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=leverage_data.index,
            y=leverage_data.values,
            marker_color=['#e74c3c' if x == 'Fear' else '#2ecc71' if x == 'Greed' else '#95a5a6'
                          for x in leverage_data.index]
        ))

        fig.update_layout(
            title="Average Position Size by Sentiment (Leverage Proxy)",
            yaxis_title="Avg Position Size ($)",
            height=350
        )

        st.plotly_chart(fig, use_container_width=True)

        # Position size
        position_data = daily_metrics.groupby('sentiment_binary')['avg_position_size'].mean()

        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=position_data.index,
            y=position_data.values,
            marker_color=['#e74c3c' if x == 'Fear' else '#2ecc71' if x == 'Greed' else '#95a5a6'
                          for x in position_data.index]
        ))

        fig.update_layout(
            title="Average Position Size by Sentiment",
            yaxis_title="Position Size ($)",
            height=350
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Key insight callout
    st.warning("""
    ⚠️ **Counter-Intuitive Risk Behavior**: Traders use **50% MORE leverage** and take **43% LARGER positions** 
    during Fear periods compared to Greed. This aggressive behavior during market panic creates unnecessary risk exposure.
    """)

# ===========================
# PAGE: Segments
# ===========================
elif page == "Segments":
    st.title("🎯 Trader Segments")

    segment_type = st.selectbox(
        "Select Segment Type",
        ["Leverage", "Frequency", "Profitability", "Consistency"]
    )

    segment_col_map = {
        "Leverage": "leverage_segment",
        "Frequency": "frequency_segment",
        "Profitability": "profitability_segment",
        "Consistency": "consistency_segment"
    }

    segment_col = segment_col_map[segment_type]

    # Segment distribution
    st.markdown(f"### {segment_type} Segment Distribution")

    segment_dist = daily_metrics[segment_col].value_counts()

    col1, col2 = st.columns([1, 2])

    with col1:
        st.dataframe(
            pd.DataFrame({
                'Segment': segment_dist.index,
                'Count': segment_dist.values,
                'Percentage': (segment_dist.values / segment_dist.sum() * 100).round(1)
            }),
            hide_index=True
        )

    with col2:
        fig = px.pie(
            values=segment_dist.values,
            names=segment_dist.index,
            title=f"{segment_type} Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Performance by segment and sentiment
    st.markdown(f"### Performance by {segment_type} and Sentiment")

    pivot_data = daily_metrics.pivot_table(
        values='total_pnl',
        index='sentiment_binary',
        columns=segment_col,
        aggfunc='mean'
    )

    fig = go.Figure()

    for col in pivot_data.columns:
        fig.add_trace(go.Bar(
            x=pivot_data.index,
            y=pivot_data[col],
            name=str(col)
        ))

    fig.update_layout(
        title=f"Mean PnL by {segment_type} and Sentiment",
        xaxis_title="Sentiment",
        yaxis_title="Mean PnL ($)",
        barmode='group',
        height=400
    )

    st.plotly_chart(fig, use_container_width=True)

# ===========================
# PAGE: Predictions
# ===========================
elif page == "Predictions":
    st.title("🔮 Predictive Models")

    # Check if prediction results exist
    try:
        with open('outputs/tables/predictive_model_report.txt', 'r') as f:
            report = f.read()

        st.markdown("### Model Performance Report")
        st.text(report)

        st.markdown("---")

        # Feature importance
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### Volatility Predictor - Top Features")
            try:
                vol_importance = pd.read_csv('outputs/tables/volatility_feature_importance.csv')
                fig = px.bar(
                    vol_importance.head(10),
                    x='importance',
                    y='feature',
                    orientation='h',
                    title="Top 10 Important Features"
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            except:
                st.info("Feature importance data not available")

        with col2:
            st.markdown("### Profitability Classifier - Top Features")
            try:
                prof_importance = pd.read_csv('outputs/tables/profitability_feature_importance.csv')
                fig = px.bar(
                    prof_importance.head(10),
                    x='importance',
                    y='feature',
                    orientation='h',
                    title="Top 10 Important Features"
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            except:
                st.info("Feature importance data not available")

    except FileNotFoundError:
        st.warning("""
        ⚠️ Predictive models not yet trained.

        Run the following command to train models:
        ```
        python run_optional_analysis.py
        ```
        """)

# ===========================
# PAGE: Clusters
# ===========================
elif page == "Clusters":
    st.title("🎨 Behavioral Archetypes")

    if cluster_assignments is not None:
        # Merge cluster data with trader stats
        trader_with_clusters = trader_stats.merge(
            cluster_assignments[['account', 'cluster', 'cluster_name']],
            on='account',
            how='left'
        )

        st.markdown("### Cluster Distribution")

        col1, col2 = st.columns([1, 2])

        with col1:
            cluster_dist = trader_with_clusters['cluster_name'].value_counts()
            st.dataframe(
                pd.DataFrame({
                    'Archetype': cluster_dist.index,
                    'Traders': cluster_dist.values
                }),
                hide_index=True
            )

        with col2:
            fig = px.pie(
                values=cluster_dist.values,
                names=cluster_dist.index,
                title="Trader Behavioral Archetypes"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # Cluster profiles
        st.markdown("### Cluster Profiles")

        selected_cluster = st.selectbox(
            "Select Cluster to Explore",
            sorted(trader_with_clusters['cluster_name'].dropna().unique())
        )

        cluster_data = trader_with_clusters[trader_with_clusters['cluster_name'] == selected_cluster]

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Traders", len(cluster_data))
        with col2:
            st.metric("Avg PnL", f"${cluster_data['total_pnl'].mean():,.0f}")
        with col3:
            st.metric("Avg Win Rate", f"{cluster_data['win_rate'].mean():.1%}")
        with col4:
            st.metric("Avg Position Size", f"${cluster_data['leverage_proxy'].mean():,.0f}")

        # Show cluster visualization if available
        try:
            st.markdown("### Cluster Visualization")
            st.image('outputs/figures/cluster_analysis.png')
        except:
            pass

        # Show report if available
        try:
            with open('outputs/tables/cluster_analysis_report.txt', 'r') as f:
                cluster_report = f.read()

            with st.expander("View Full Cluster Report"):
                st.text(cluster_report)
        except:
            pass

    else:
        st.warning("""
        ⚠️ Cluster analysis not yet performed.

        Run the following command to perform clustering:
        ```
        python run_optional_analysis.py
        ```
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 20px;'>
    <p>Market Sentiment & Trader Behavior Analysis Dashboard</p>
    <p>Data Scientist 101 Project | Version 1.0.2</p>
</div>
""", unsafe_allow_html=True)