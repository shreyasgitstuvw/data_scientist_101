# Project Write-Up: Market Sentiment & Trader Behavior Analysis

## Executive Summary

This project analyzes the relationship between Bitcoin market sentiment (Fear & Greed Index) and trader performance on Hyperliquid, examining over 210,000 trades to identify actionable patterns for improved trading strategies.

---

##Methodology

### 1.1 Data Collection & Preparation

**Datasets Used:**
1. **Fear & Greed Index:** 2,646 daily sentiment observations (Feb 2018 - Jan 2025)
2. **Hyperliquid Trader Data:** 211,225 trades across 100+ accounts (Oct-Dec 2024)

**Preprocessing Steps:**
- Standardized timestamp formats and aligned datasets by date
- Calculated net PnL (closed PnL - fees) for accurate profitability
- Created binary sentiment categories (Fear/Neutral/Greed) from 5-tier classification
- Removed duplicates and handled missing values (< 0.1% of data)
- Extracted derived features: leverage proxy, position sizes, long/short ratios

### 1.2 Metric Engineering

**Performance Metrics:**
- **Total Daily PnL:** Sum of all closed position profits/losses per trader per day
- **Win Rate:** Percentage of profitable trades among closed positions
- **PnL Volatility:** Standard deviation of trade-level PnL (risk proxy)
- **Average Position Size:** Mean trade size in USD

**Behavioral Metrics:**
- **Trade Frequency:** Number of trades per day
- **Leverage Proxy:** Ratio of max position to average position size
- **Long Ratio:** Percentage of BUY-side trades
- **Diversification:** Number of unique coins traded

### 1.3 Trader Segmentation

Created four segmentation dimensions:

1. **Leverage Usage:**
   - Low (<1.5x), Medium (1.5-3x), High (>3x)
   
2. **Trading Frequency:**
   - Infrequent (<50 trades), Moderate (50-200), High Frequency (>200)
   
3. **Profitability:**
   - Losing (<-$100 total), Break-even (-$100 to $100), Profitable (>$100)
   
4. **Consistency:**
   - Inconsistent (<40% win rate), Moderate (40-60%), Consistent (>60%)

### 1.4 Statistical Analysis

- **ANOVA Tests:** Compared PnL across sentiment categories
- **T-Tests:** Evaluated behavioral differences between Fear vs Greed
- **Correlation Analysis:** Identified relationships between metrics
- **Effect Sizes:** Calculated practical significance beyond p-values

---



## 2. Strategy Recommendations

### Recommendation 1: Dynamic Leverage Adjustment

**Strategy:**
Implement sentiment-based leverage caps to reduce tail risk.

**Rules:**
```
IF sentiment IN ["Extreme Fear", "Extreme Greed"]:
    max_leverage = 1.5x
ELIF sentiment IN ["Fear", "Greed"]:
    max_leverage = 2.5x
ELSE:  # Neutral
    max_leverage = preferred_leverage (up to 5x)
```


**Target Segments:** All traders, especially High Leverage segment

---

### Recommendation 2: Contrarian Position Sizing

**Strategy:**
Scale position sizes inversely with sentiment extremes.

**Rules:**
```
sentiment_multiplier = {
    "Extreme Greed": 0.6,
    "Greed": 0.8,
    "Neutral": 1.0,
    "Fear": 1.1,
    "Extreme Fear": 1.2
}

adjusted_position_size = base_size * sentiment_multiplier[current_sentiment]
```

**Expected Impact:**
- Capitalize on mean reversion tendencies
- Reduce exposure during bubble-prone periods
- Increase exposure during panic-selling opportunities

**Target Segments:** Moderate to High Frequency traders

---

### Recommendation 3: Selective Trading Frequency

**Strategy:**
Modulate trading activity based on sentiment and historical win rate.

**Rules:**
```
IF trader_win_rate < 50% AND sentiment IN ["Extreme Fear", "Extreme Greed"]:
    # Reduce trading during confusion
    max_trades_per_day = historical_avg * 0.7
    
ELIF trader_win_rate > 60% AND sentiment IN ["Fear"]:
    # Opportunity for skilled traders
    max_trades_per_day = historical_avg * 1.2
    
ELSE:
    max_trades_per_day = historical_avg
```

**Expected Impact:**
- Improve average trade quality
- Focus capital on high-conviction opportunities

**Target Segments:** All segments, with emphasis on Inconsistent traders

---

## 4. Limitations & Caveats

1. **Data Timeframe:**
   - Trader data covers only 3 months (Oct-Dec 2024)
   - May not capture full market cycle dynamics
   
2. **Causality:**
   - Correlation & causation
   - Sentiment may be correlated with other factors (volatility, news events)
   
3. **Survivorship Bias:**
   - Dataset includes only active traders; does not account for accounts that stopped trading
   
4. **Market Regime:**
   - Analysis period was generally bullish; bear market behavior may differ
   
5. **External Factors:**
   - Does not control for: news events, regulatory changes, platform-specific issues

---

## 5. Future Work

### Short-Term Enhancements:
- **Predictive Modeling:** Build ML models to forecast next-day profitability
- **Clustering Analysis:** Identify behavioral archetypes using unsupervised learning
- **Risk Metrics:** Incorporate VaR, CVaR for better risk quantification

### Long-Term Extensions:
- **Real-Time Dashboard:** Streamlit app for live sentiment monitoring
- **Multi-Asset Analysis:** Extend to other crypto assets beyond BTC
- **Backtesting Framework:** Simulate strategy performance on historical data
- **API Integration:** Automated strategy execution with risk controls

---

## 6. Conclusion

This analysis demonstrates that market sentiment (Fear & Greed Index) has measurable and statistically significant relationships with trader behavior and performance on Hyperliquid. The findings support three main actionable strategies:

1. **Reduce leverage during sentiment extremes** to mitigate tail risk
2. **Scale position sizes contrarian to sentiment** to exploit mean reversion
3. **Modulate trading frequency** based on trader skill level and market conditions

By implementing these evidence-based adjustments, traders can potentially improve their risk-adjusted returns while maintaining exposure to profitable opportunities.

The segment-specific nature of optimal strategies underscores the importance of personalized approaches rather than generic rules. Future work incorporating machine learning and real-time monitoring could further refine these recommendations.

---

**Analysis Date:** February 2026  
**Data Coverage:** October 2024 - December 2024 (Trader Data), February 2018 - January 2025 (Sentiment Data)  
**Sample Size:** 211,225 trades, 100+ unique accounts, 2,646 sentiment observations
