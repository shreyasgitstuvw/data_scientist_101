# Optional Features Guide

This document explains the optional bonus features included in the project:

1. **Predictive Modeling** - Predict next-day PnL volatility and profitability
2. **Trader Clustering** - Identify behavioral archetypes
3. **Interactive Dashboard** - Streamlit web app to explore results

---

## 🔮 Feature 1: Predictive Modeling

### Overview

Machine learning models that predict trader performance using sentiment and behavioral features.

### Models Included

#### 1. Volatility Predictor (Regression)
- **Target:** Next-day PnL volatility (standard deviation)
- **Algorithm:** Random Forest Regressor
- **Features:** 15+ engineered features including:
  - Current sentiment value and binary classification
  - Trading behavior metrics (frequency, leverage, position size)
  - Lagged features (previous day performance)
  - Rolling statistics (3-day and 7-day windows)

#### 2. Profitability Classifier (Classification)
- **Target:** Next-day profitability bucket (Loss/Break-even/Profit)
- **Algorithm:** Random Forest Classifier with class balancing
- **Features:** Same 15+ features as volatility predictor

### How to Use

**Step 1: Train Models**
```bash
python run_optional_analysis.py
```

This will:
- Prepare features from historical data
- Train both models with 80-20 train-test split
- Perform 5-fold cross-validation
- Save trained models to `outputs/models/`
- Generate performance reports

**Step 2: Review Results**

Check the generated files:
- `outputs/tables/predictive_model_report.txt` - Full performance report
- `outputs/tables/volatility_feature_importance.csv` - Feature importance for volatility model
- `outputs/tables/profitability_feature_importance.csv` - Feature importance for profitability model
- `outputs/models/*.pkl` - Saved model files

### Expected Performance

Based on our data:

**Volatility Predictor:**
- Test R² Score: ~0.25-0.45 (explains 25-45% of variance)
- Test MAE: ~500-800 (mean absolute error in PnL volatility)
- Cross-validation MSE: Stable across folds

**Profitability Classifier:**
- Test Accuracy: ~40-55% (better than random baseline of 33%)
- Precision/Recall: Varies by class (typically better for "Profit" class)
- Cross-validation Accuracy: Consistent with test performance

### Key Features (Typical Importance Ranking)

1. `prev_pnl` - Previous day's PnL
2. `sentiment_value` - Current sentiment index value
3. `pnl_rolling_std_7d` - 7-day rolling PnL volatility
4. `win_rate` - Current win rate
5. `leverage_proxy` - Leverage usage
6. `pnl_rolling_mean_7d` - 7-day rolling mean PnL
7. `num_trades` - Number of trades
8. `sentiment_Fear/Greed/Neutral` - Binary sentiment indicators

### Using Saved Models

```python
from src.predictive_modeling import load_models
import pandas as pd

# Load trained models
vol_model, vol_scaler, prof_model, prof_scaler = load_models()

# Prepare new data (same features as training)
# new_features = prepare_your_features()

# Make predictions
# volatility_prediction = vol_model.predict(vol_scaler.transform(new_features))
# profitability_prediction = prof_model.predict(prof_scaler.transform(new_features))
```

---

## 🎨 Feature 2: Trader Clustering

### Overview

Unsupervised learning to identify distinct behavioral archetypes among traders.

### Methodology

**Algorithm:** K-Means Clustering (default: 4 clusters)

**Features Used:**
- Total PnL and PnL consistency
- Number of trades and trading frequency patterns
- Leverage usage and consistency
- Win rate and win rate stability
- Long/short bias
- Position sizing patterns
- Risk-adjusted returns (Sharpe-like proxy)

**Evaluation Metrics:**
- Silhouette Score (higher is better, -1 to 1)
- Calinski-Harabasz Score (higher is better)
- Davies-Bouldin Score (lower is better)

### How to Use

**Step 1: Run Clustering**
```bash
python run_optional_analysis.py
```

This performs clustering as part of the optional analysis.

**Step 2: Review Results**

Generated files:
- `outputs/tables/cluster_analysis_report.txt` - Detailed cluster profiles
- `outputs/tables/trader_cluster_assignments.csv` - Each trader's assigned cluster
- `outputs/figures/cluster_analysis.png` - Comprehensive visualization

### Typical Cluster Archetypes

Based on our analysis, expect clusters like:

1. **Consistent Winners** (15-25% of traders)
   - High profitability and win rate
   - Moderate leverage and frequency
   - Low volatility, disciplined trading
   
2. **Aggressive High-Frequency** (20-30% of traders)
   - Very high trade frequency
   - High leverage usage
   - High volume, mixed profitability
   
3. **Conservative Scalpers** (15-25% of traders)
   - High frequency but low leverage
   - Small position sizes
   - Moderate profitability
   
4. **Swing Traders** (20-40% of traders)
   - Lower frequency, higher leverage
   - Larger position sizes
   - Variable profitability

### Cluster Visualization

The generated plot includes:
- PCA projection showing cluster separation
- Cluster sizes (number of traders per archetype)
- Profitability comparison across clusters
- Win rate comparison
- Leverage usage comparison
- Trading frequency comparison
- Quality metrics summary

### Using Cluster Assignments

```python
import pandas as pd

# Load cluster assignments
clusters = pd.read_csv('outputs/tables/trader_cluster_assignments.csv')

# Merge with your trader data
# trader_data_with_clusters = trader_data.merge(clusters, on='account')

# Analyze cluster-specific patterns
# cluster_performance = trader_data_with_clusters.groupby('cluster_name')['pnl'].mean()
```

---

## 📊 Feature 3: Interactive Dashboard

### Overview

A Streamlit web application providing interactive exploration of all analysis results.

### Features

**6 Interactive Pages:**

1. **Overview** - Key metrics and summary statistics
2. **Sentiment Analysis** - Fear & Greed patterns over time
3. **Trader Behavior** - How behavior changes with sentiment
4. **Segments** - Deep dive into trader segments
5. **Predictions** - Predictive model results and feature importance
6. **Clusters** - Behavioral archetype exploration

### How to Use

**Step 1: Install Requirements**
```bash
pip install streamlit plotly
```

**Step 2: Launch Dashboard**
```bash
streamlit run dashboard.py
```

The dashboard will open in your default browser at `http://localhost:8501`

**Step 3: Explore**
- Use the sidebar to navigate between pages
- Interactive charts support zoom, pan, and hover tooltips
- Filter by sentiment, segment, or cluster
- View real-time updates as you interact

### Dashboard Features

**Interactive Visualizations:**
- Time series plots with zoom and pan
- Bar charts comparing sentiment categories
- Pie charts showing distributions
- Grouped bar charts for segment comparisons
- Scatter plots for cluster visualization

**Dynamic Filtering:**
- Select segment types (Leverage, Frequency, etc.)
- Choose clusters to explore
- View specific time periods

**Export Capabilities:**
- Download charts as PNG
- Copy data tables
- View full reports inline

### Performance Tips

- **First load:** May take 10-20 seconds to load all data
- **Subsequent loads:** Fast due to Streamlit caching
- **Large datasets:** Dashboard remains responsive even with 200K+ rows

### Customization

Edit `dashboard.py` to customize:
- Color schemes (line 24-30)
- Chart types and layouts
- Additional metrics or filters
- Custom analysis pages

---

## 🚀 Quick Start (All Features)

Complete workflow to use all optional features:

```bash
# 1. Install additional dependencies
pip install scikit-learn streamlit plotly

# 2. Run the main analysis first (if not already done)
python run_analysis.py

# 3. Run optional features (ML + Clustering)
python run_optional_analysis.py

# 4. Launch interactive dashboard
streamlit run dashboard.py

# 5. Open browser to http://localhost:8501
```

---

## 📝 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'sklearn'"
**Solution:** Install scikit-learn
```bash
pip install scikit-learn>=1.0.0
```

### Issue: "ModuleNotFoundError: No module named 'streamlit'"
**Solution:** Install Streamlit and Plotly
```bash
pip install streamlit>=1.28.0 plotly>=5.0.0
```

### Issue: "No such file or directory: 'outputs/tables/predictive_model_report.txt'"
**Solution:** Run the optional analysis first
```bash
python run_optional_analysis.py
```

### Issue: Dashboard shows "Cluster analysis not yet performed"
**Solution:** Run optional analysis to generate clusters
```bash
python run_optional_analysis.py
```

### Issue: Low model performance (R² < 0.2 or Accuracy < 40%)
**Explanation:** This is expected for financial predictions. The models provide probabilistic insights, not deterministic forecasts. Focus on feature importance to understand what drives performance.

---

## 📊 Output Files

After running `run_optional_analysis.py`, you'll have:

```
outputs/
├── models/
│   ├── volatility_model.pkl
│   ├── volatility_scaler.pkl
│   ├── profitability_model.pkl
│   └── profitability_scaler.pkl
├── tables/
│   ├── predictive_model_report.txt
│   ├── cluster_analysis_report.txt
│   ├── volatility_feature_importance.csv
│   ├── profitability_feature_importance.csv
│   └── trader_cluster_assignments.csv
└── figures/
    └── cluster_analysis.png
```

---

## 🎯 Next Steps

After exploring the optional features:

1. **Refine Models** - Experiment with different algorithms or features
2. **Adjust Clusters** - Try different numbers of clusters (3-6 typically work well)
3. **Custom Dashboard** - Add your own analysis pages to the dashboard
4. **Deploy Dashboard** - Host on Streamlit Cloud for team access
5. **Real-Time Predictions** - Integrate models with live trading data

---

**Version:** 1.0.2  
**Last Updated:** February 16, 2026  
**Dependencies:** Python 3.8+, scikit-learn 1.0+, streamlit 1.28+, plotly 5.0+