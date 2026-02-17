"""
Market Sentiment & Trader Behavior Analysis - Main Script

This script runs the complete analysis pipeline without requiring Jupyter.
Results are saved to the outputs/ directory.

Usage:
    python run_analysis.py
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

from data_processing import (
    load_sentiment_data, load_trader_data, process_trader_data,
    merge_sentiment_trader_data, calculate_trader_metrics,
    segment_traders, get_data_summary
)

from visualization import (
    plot_sentiment_distribution, plot_pnl_by_sentiment,
    plot_behavior_by_sentiment, plot_segment_analysis,
    plot_correlation_matrix, plot_time_series_comparison
)

def main():
    print("="*80)
    print("Market Sentiment & Trader Behavior Analysis")
    print("="*80)
    print()
    
    # Create output directories if they don't exist
    Path("outputs/figures").mkdir(parents=True, exist_ok=True)
    Path("outputs/tables").mkdir(parents=True, exist_ok=True)
    
    # ========================
    # Part A: Data Preparation
    # ========================
    print("[1/6] Loading and processing sentiment data...")
    sentiment_df = load_sentiment_data('data/fear_greed_index.csv')
    print(f"  âœ“ Loaded {len(sentiment_df):,} sentiment observations")
    print(f"  âœ“ Date range: {sentiment_df['date'].min()} to {sentiment_df['date'].max()}")
    
    print("\n[2/6] Loading and processing trader data...")
    trader_files = ['data/historical_data00.csv', 'data/historical_data01.csv']
    trader_df_raw = load_trader_data(trader_files)
    trader_df = process_trader_data(trader_df_raw)
    print(f"  âœ“ Loaded {len(trader_df):,} trades")
    print(f"  âœ“ Unique accounts: {trader_df['Account'].nunique():,}")
    print(f"  âœ“ Date range: {trader_df['date'].min()} to {trader_df['date'].max()}")
    
    print("\n[3/6] Merging datasets and calculating metrics...")
    merged_df = merge_sentiment_trader_data(sentiment_df, trader_df)
    merged_df_clean = merged_df[merged_df['sentiment_binary'].notna()].copy()
    daily_metrics = calculate_trader_metrics(merged_df_clean)
    print(f"  âœ“ Created daily metrics: {len(daily_metrics):,} trader-day observations")
    
    print("\n[4/6] Segmenting traders...")
    daily_metrics, trader_stats = segment_traders(daily_metrics)
    print(f"  âœ“ Segmented {trader_stats['account'].nunique():,} unique traders")
    
    # ===================
    # Part B: Analysis
    # ===================
    print("\n[5/6] Running statistical analysis...")
    
    # Performance by sentiment
    sentiment_performance = daily_metrics.groupby('sentiment_binary').agg({
        'total_pnl': ['mean', 'median', 'std', 'sum', 'count'],
        'win_rate': ['mean', 'std'],
        'num_trades': 'sum',
        'total_volume': 'sum'
    }).round(2)
    sentiment_performance.to_csv('outputs/tables/sentiment_performance_summary.csv')
    print("  âœ“ Sentiment performance analysis complete")
    
    # Behavior comparison
    behavior_comparison = daily_metrics.groupby('sentiment_binary').agg({
        'num_trades': ['mean', 'std'],
        'leverage_proxy': ['mean', 'std'],
        'long_ratio': ['mean', 'std'],
        'avg_position_size': ['mean', 'std'],
        'num_coins': 'mean'
    }).round(3)
    behavior_comparison.to_csv('outputs/tables/behavior_comparison.csv')
    print("  âœ“ Behavioral comparison analysis complete")
    
    # Strategy performance matrix
    strategy_table = daily_metrics.groupby(['sentiment_binary', 'leverage_segment']).agg({
        'total_pnl': 'mean',
        'win_rate': 'mean',
        'num_trades': 'mean'
    }).round(2)
    strategy_table.to_csv('outputs/tables/strategy_performance_matrix.csv')
    print("  âœ“ Strategy performance matrix created")
    
    # ===================
    # Part C: Visualizations
    # ===================
    print("\n[6/6] Generating visualizations...")
    
    # 1. Sentiment distribution
    plot_sentiment_distribution(sentiment_df, 
                               save_path='outputs/figures/sentiment_distribution.png')
    print("  âœ“ Sentiment distribution plot saved")
    
    # 2. PnL by sentiment
    plot_pnl_by_sentiment(daily_metrics, 
                         save_path='outputs/figures/pnl_by_sentiment.png')
    print("  âœ“ PnL by sentiment plot saved")
    
    # 3. Behavior by sentiment
    plot_behavior_by_sentiment(daily_metrics, 
                              save_path='outputs/figures/behavior_by_sentiment.png')
    print("  âœ“ Behavior by sentiment plot saved")
    
    # 4. Leverage segment analysis
    plot_segment_analysis(daily_metrics, 'leverage_segment', 'total_pnl',
                         save_path='outputs/figures/leverage_segment_analysis.png')
    print("  âœ“ Leverage segment analysis plot saved")
    
    # 5. Frequency segment analysis
    plot_segment_analysis(daily_metrics, 'frequency_segment', 'total_pnl',
                         save_path='outputs/figures/frequency_segment_analysis.png')
    print("  âœ“ Frequency segment analysis plot saved")
    
    # 6. Consistency segment analysis
    plot_segment_analysis(daily_metrics, 'consistency_segment', 'total_pnl',
                         save_path='outputs/figures/consistency_segment_analysis.png')
    print("  âœ“ Consistency segment analysis plot saved")
    
    # 7. Correlation matrix
    plot_correlation_matrix(daily_metrics, 
                           save_path='outputs/figures/correlation_matrix.png')
    print("  âœ“ Correlation matrix plot saved")
    
    # 8. Time series analysis
    plot_time_series_comparison(daily_metrics, 
                               save_path='outputs/figures/time_series_analysis.png')
    print("  âœ“ Time series analysis plot saved")
    
    # ===================
    # Summary
    # ===================
    print("\n" + "="*80)
    print("Analysis Complete!")
    print("="*80)
    print("\nKey Statistics:")
    print(f"  â€¢ Total Trades: {len(merged_df_clean):,}")
    print(f"  â€¢ Unique Traders: {trader_stats['account'].nunique():,}")
    print(f"  â€¢ Trading Days: {daily_metrics['date'].nunique():,}")
    print(f"  â€¢ Total Volume: ${merged_df_clean['Size USD'].sum():,.2f}")
    print(f"  â€¢ Net PnL: ${merged_df_clean['net_pnl'].sum():,.2f}")
    
    print("\nSentiment Distribution:")
    for sentiment in ['Fear', 'Neutral', 'Greed']:
        count = (daily_metrics['sentiment_binary'] == sentiment).sum()
        pct = count / len(daily_metrics) * 100
        print(f"  â€¢ {sentiment}: {count:,} days ({pct:.1f}%)")
    
    print("\nOutputs saved to:")
    print("  â€¢ Figures: outputs/figures/ (8 PNG files)")
    print("  â€¢ Tables: outputs/tables/ (3 CSV files)")
    
    print("\nNext Steps:")
    print("  1. Review generated figures in outputs/figures/")
    print("  2. Analyze tables in outputs/tables/")
    print("  3. Read detailed insights in docs/project_writeup.md")
    print("  4. Explore interactive analysis in notebooks/market_sentiment_analysis.ipynb")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nâŒ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
