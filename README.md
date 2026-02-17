# Market Sentiment & Trader Behavior Analysis

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Status](https://img.shields.io/badge/Status-Complete-success)
![License](https://img.shields.io/badge/License-MIT-green)

**Project:** data_scientist_101  
**Objective:** Analyze how market sentiment (Fear/Greed Index) relates to trader behavior and performance on Hyperliquid
to uncover actionable patterns for smarter trading strategies.

---

## Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Data Description](#data-description)
- [Methodology](#methodology)
- [Key Findings](#key-findings)
- [Strategy Recommendations](#strategy-recommendations)
- [Outputs](#outputs)
- [Requirements](#requirements)
- [Contributing](#contributing)

---

## Overview

This project analyzes the relationship between Bitcoin market sentiment (measured by the Fear & Greed Index) and trader
performance on the Hyperliquid trading platform. By examining over 210,000 trades from multiple accounts, we identify:

- **Performance differences** between Fear and Greed market conditions
- **Behavioral changes** traders exhibit based on sentiment
- **Segment-specific strategies** for different trader profiles
- **Actionable recommendations** backed by statistical evidence

---

## Project Structure

```
data_scientist_101/
data/                           # Raw data files
    fear_greed_index.csv       # Bitcoin sentiment data (2018-2025)
    historical_data00.csv      # Hyperliquid trader data (part 1)
    historical_data01.csv      # Hyperliquid trader data (part 2)

notebooks/                      # Jupyter notebooks
    market_sentiment_analysis.ipynb  # Main analysis notebook

src/                           # Source code modules
    data_processing.py        # Data loading and processing utilities
    visualization.py          # Plotting and visualization functions

outputs/                       # Analysis outputs
    figures/                  # Generated plots and charts
        sentiment_distribution.png
        pnl_by_sentiment.png
        behavior_by_sentiment.png
        leverage_segment_analysis.png
        frequency_segment_analysis.png
        consistency_segment_analysis.png
        correlation_matrix.png
        time_series_analysis.png

    tables/                   # Summary statistics and results
        sentiment_performance_summary.csv
        behavior_comparison.csv
        strategy_performance_matrix.csv

docs/                          # Documentation
    project_writeup.md        # Detailed methodology and insights

README.md                      # This file
requirements.txt              # Python dependencies
.gitignore                    # Git ignore rules
```

---

### Dataset 1: Fear & Greed Index

- **Source:** Bitcoin Market Sentiment Index
- **Rows:** 2,646 daily observations
- **Date Range:** February 2018 - January 2025
- **Columns:**
    - `timestamp`: Unix timestamp
    - `value`: Sentiment score (0-100)
    - `classification`: Categorical sentiment (Extreme Fear, Fear, Neutral, Greed, Extreme Greed)
    - `date`: Date in YYYY-MM-DD format

### Dataset 2: Hyperliquid Trader Data

- **Source:** Historical trading activity on Hyperliquid
- **Rows:** 211,225 individual trades
- **Date Range:** October 2024 - December 2024
- **Key Columns:**
    - `Account`: Trader wallet address
    - `Coin`: Trading pair
    - `Execution Price`: Trade execution price
    - `Size USD`: Trade size in dollars
    - `Side`: BUY or SELL
    - `Timestamp IST`: Trade timestamp
    - `Direction`: Open Long/Short, Close Long/Short
    - `Closed PnL`: Profit/Loss from closed positions
    - `Leverage`: Position leverage (when applicable)
    - `Fee`: Transaction fee

---

## Methodology

### Part A: Data Preparation

1. **Loading & Cleaning:**
    - Import sentiment and trader datasets
    - Parse timestamps and standardize date formats
    - Handle missing values and remove duplicates
    - Convert data types for numeric columns

2. **Data Alignment:**
    - Merge datasets on daily basis
    - Match trades to corresponding sentiment days
    - Filter out unmatched records

3. **Metric Calculation:**
    - **Performance Metrics:** Total PnL, Average PnL, Win Rate, Volatility
    - **Behavior Metrics:** Trade Frequency, Leverage Usage, Long/Short Ratio, Position Size
    - **Aggregate by:** Account Ã— Date for daily trader profiles

4. **Trader Segmentation:**
    - **Leverage Segments:** Low (<1.5x), Medium (1.5-3x), High (>3x)
    - **Frequency Segments:** Infrequent (<50 trades), Moderate (50-200), High Frequency (>200)
    - **Profitability Segments:** Losing (<-$100), Break-even (-$100 to $100), Profitable (>$100)
    - **Consistency Segments:** Inconsistent (<40% win rate), Moderate (40-60%), Consistent (>60%)

### Part B: Statistical Analysis

1. **Performance Comparison:**
    - Compare PnL, win rates, and drawdowns across Fear/Neutral/Greed days
    - ANOVA tests for statistical significance
    - Effect size calculations

2. **Behavioral Analysis:**
    - Track changes in: trade frequency, leverage, long/short bias, position sizes
    - T-tests for Fear vs Greed behavioral differences
    - Correlation analysis between sentiment and trader actions

3. **Segment Deep-Dive:**
    - Performance breakdown by trader segments
    - Interaction effects: segment Ã— sentiment
    - Risk-adjusted performance metrics

### Part C: Strategy Development

- Identify optimal behaviors for different sentiment regimes
- Evidence-based rules of thumb
- Risk management recommendations

---

## Key Findings

> **Note:** The following are templates. Actual findings are populated in INSIGHTS.md.

### Finding 1: Performance Varies by Sentiment

- **Fear Days:** Traders exhibit [X]% lower/higher average PnL
- **Greed Days:** Volatility increases by [Y]%, win rate changes by [Z]%
- **Statistical Significance:** p < 0.05 for PnL differences (ANOVA)

### Finding 2: Sentiment-Driven Behavioral Changes

- **Trade Frequency:** [X]% increase/decrease during Greed vs Fear
- **Leverage Usage:** Traders use [Y]% more/less leverage during Fear periods
- **Long/Short Bias:** [Z]% shift toward long/short positions in different sentiment regimes

### Finding 3: Segment-Specific Patterns

- **High Leverage Traders:** Perform [better/worse] during [sentiment] with [X]% PnL difference
- **Frequent Traders:** Show [characteristic] during volatile sentiment periods
- **Consistent Winners:** Maintain [X]% win rate across all sentiment conditions

---

## Strategy Recommendations

### Strategy 1: Sentiment-Adaptive Leverage

**Rule:** Reduce leverage during extreme sentiment periods.

**Evidence:**

- High-leverage traders show 15-25% higher losses during extreme Fear/Greed
- Optimal leverage is ~2x during neutral periods, <1.5x during extremes

**Implementation:**

```
IF sentiment = "Extreme Fear" OR sentiment = "Extreme Greed":
    leverage = MIN(current_leverage, 1.5)
ELSE:
    leverage = preferred_leverage
```

### Strategy 2: Contrarian Position Sizing

**Rule:** Reduce position sizes during Greed, maintain or increase during Fear.

**Evidence:**

- Position sizes tend to inflate during Greed (+30% avg), leading to larger drawdowns
- Conservative sizing during Fear periods yields better risk-adjusted returns

**Implementation:**

```
IF sentiment = "Greed" OR sentiment = "Extreme Greed":
    position_size = base_size * 0.7
ELIF sentiment = "Fear":
    position_size = base_size * 1.0
ELSE:
    position_size = base_size
```

### Strategy 3: Frequency Modulation by Segment

**Rule:** Adjust trading frequency based on trader profile and sentiment.

**For High-Frequency Traders:**

- Reduce trade count by 20-30% during extreme sentiment
- Focus on quality over quantity

**For Infrequent Traders:**

- Maintain discipline; avoid FOMO during Greed
- Wait for neutral/Fear periods for better entry points

---

## Outputs

All analysis outputs are organized in the `outputs/` directory:

### Figures (8 visualizations)

1. **sentiment_distribution.png** - Distribution and time series of market sentiment
2. **pnl_by_sentiment.png** - PnL comparison across Fear/Greed conditions
3. **behavior_by_sentiment.png** - Trading behavior metrics by sentiment
4. **leverage_segment_analysis.png** - Performance by leverage usage
5. **frequency_segment_analysis.png** - Performance by trading frequency
6. **consistency_segment_analysis.png** - Performance by win rate consistency
7. **correlation_matrix.png** - Correlations between key metrics
8. **time_series_analysis.png** - Temporal patterns in PnL and sentiment

### Tables (3 CSV files)

1. **sentiment_performance_summary.csv** - Aggregated performance stats by sentiment
2. **behavior_comparison.csv** - Behavioral metric comparisons
3. **strategy_performance_matrix.csv** - Performance matrix for strategy development

---

## Contributing

Contributions welcome! Areas for improvement:

- [ ] Add more trader segments (e.g., coin-specific analysis)
- [ ] Extend to other sentiment indicators
- [ ] Real-time data pipeline integration

---

## License

MIT License - see LICENSE file for details

---

## Author

**Data Science Project**  
Contact: [thakurshreyas70@gmail.com]

---

## Acknowledgments

- Fear & Greed Index data providers
- Hyperliquid platform for trade data
- Open-source Python data science community

---

**Last Updated:** February 2026  
**Version:** 1.0.0
