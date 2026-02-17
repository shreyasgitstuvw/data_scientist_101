"""
Visualization Utilities for Market Sentiment & Trader Behavior Analysis
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Tuple, List, Optional

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10

def plot_sentiment_distribution(sentiment_df: pd.DataFrame, save_path: Optional[str] = None):
    """Plot distribution of sentiment classifications."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Count plot
    sentiment_counts = sentiment_df['sentiment_binary'].value_counts()
    colors = {'Fear': '#e74c3c', 'Greed': '#2ecc71', 'Neutral': '#95a5a6'}
    ax1.bar(sentiment_counts.index, sentiment_counts.values, 
            color=[colors[x] for x in sentiment_counts.index])
    ax1.set_title('Distribution of Market Sentiment', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Sentiment')
    ax1.set_ylabel('Number of Days')
    ax1.grid(axis='y', alpha=0.3)
    
    # Time series
    sentiment_df_sorted = sentiment_df.sort_values('date')
    for sentiment, color in colors.items():
        mask = sentiment_df_sorted['sentiment_binary'] == sentiment
        ax2.scatter(sentiment_df_sorted[mask]['date'], 
                   sentiment_df_sorted[mask]['value'],
                   c=color, label=sentiment, alpha=0.6, s=10)
    
    ax2.set_title('Sentiment Over Time', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Date')
    ax2.set_ylabel('Sentiment Value')
    ax2.legend()
    ax2.grid(alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig

def plot_pnl_by_sentiment(daily_metrics: pd.DataFrame, save_path: Optional[str] = None):
    """Plot PnL comparison across sentiment categories."""
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # 1. Box plot of total PnL
    ax1 = axes[0, 0]
    sentiment_order = ['Fear', 'Neutral', 'Greed']
    colors = {'Fear': '#e74c3c', 'Greed': '#2ecc71', 'Neutral': '#95a5a6'}
    
    data_to_plot = [daily_metrics[daily_metrics['sentiment_binary'] == s]['total_pnl'].dropna() 
                    for s in sentiment_order if s in daily_metrics['sentiment_binary'].unique()]
    
    bp = ax1.boxplot(data_to_plot, labels=[s for s in sentiment_order if s in daily_metrics['sentiment_binary'].unique()],
                     patch_artist=True, showfliers=False)
    
    for patch, sentiment in zip(bp['boxes'], [s for s in sentiment_order if s in daily_metrics['sentiment_binary'].unique()]):
        patch.set_facecolor(colors[sentiment])
        patch.set_alpha(0.7)
    
    ax1.axhline(y=0, color='black', linestyle='--', alpha=0.3)
    ax1.set_title('Daily PnL Distribution by Sentiment', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Total PnL ($)')
    ax1.grid(axis='y', alpha=0.3)
    
    # 2. Mean PnL with confidence intervals
    ax2 = axes[0, 1]
    sentiment_stats = daily_metrics.groupby('sentiment_binary')['total_pnl'].agg(['mean', 'std', 'count'])
    sentiment_stats['se'] = sentiment_stats['std'] / np.sqrt(sentiment_stats['count'])
    sentiment_stats['ci'] = 1.96 * sentiment_stats['se']
    
    x_pos = range(len(sentiment_stats))
    ax2.bar(x_pos, sentiment_stats['mean'], 
            color=[colors[idx] for idx in sentiment_stats.index],
            alpha=0.7)
    ax2.errorbar(x_pos, sentiment_stats['mean'], 
                 yerr=sentiment_stats['ci'],
                 fmt='none', color='black', capsize=5)
    ax2.axhline(y=0, color='black', linestyle='--', alpha=0.3)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(sentiment_stats.index)
    ax2.set_title('Mean Daily PnL by Sentiment (95% CI)', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Mean PnL ($)')
    ax2.grid(axis='y', alpha=0.3)
    
    # 3. Win rate by sentiment
    ax3 = axes[1, 0]
    win_rate_stats = daily_metrics.groupby('sentiment_binary')['win_rate'].mean()
    ax3.bar(win_rate_stats.index, win_rate_stats.values,
            color=[colors[idx] for idx in win_rate_stats.index],
            alpha=0.7)
    ax3.set_title('Average Win Rate by Sentiment', fontsize=12, fontweight='bold')
    ax3.set_ylabel('Win Rate')
    ax3.set_ylim([0, 1])
    ax3.grid(axis='y', alpha=0.3)
    
    # 4. Trading volume by sentiment
    ax4 = axes[1, 1]
    volume_stats = daily_metrics.groupby('sentiment_binary')['total_volume'].mean()
    ax4.bar(volume_stats.index, volume_stats.values,
            color=[colors[idx] for idx in volume_stats.index],
            alpha=0.7)
    ax4.set_title('Average Daily Volume by Sentiment', fontsize=12, fontweight='bold')
    ax4.set_ylabel('Volume ($)')
    ax4.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig

def plot_behavior_by_sentiment(daily_metrics: pd.DataFrame, save_path: Optional[str] = None):
    """Plot trader behavior changes across sentiment."""
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    colors = {'Fear': '#e74c3c', 'Greed': '#2ecc71', 'Neutral': '#95a5a6'}
    
    # 1. Trade frequency
    ax1 = axes[0, 0]
    freq_stats = daily_metrics.groupby('sentiment_binary')['num_trades'].mean()
    ax1.bar(freq_stats.index, freq_stats.values,
            color=[colors[idx] for idx in freq_stats.index],
            alpha=0.7)
    ax1.set_title('Average Number of Trades by Sentiment', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Number of Trades')
    ax1.grid(axis='y', alpha=0.3)
    
    # 2. Leverage usage
    ax2 = axes[0, 1]
    leverage_stats = daily_metrics.groupby('sentiment_binary')['leverage_proxy'].mean()
    ax2.bar(leverage_stats.index, leverage_stats.values,
            color=[colors[idx] for idx in leverage_stats.index],
            alpha=0.7)
    ax2.set_title('Average Leverage Usage by Sentiment', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Leverage Proxy')
    ax2.grid(axis='y', alpha=0.3)
    
    # 3. Long/Short ratio
    ax3 = axes[1, 0]
    long_ratio_stats = daily_metrics.groupby('sentiment_binary')['long_ratio'].mean()
    ax3.bar(long_ratio_stats.index, long_ratio_stats.values,
            color=[colors[idx] for idx in long_ratio_stats.index],
            alpha=0.7)
    ax3.axhline(y=0.5, color='black', linestyle='--', alpha=0.3, label='Neutral (50/50)')
    ax3.set_title('Long Bias by Sentiment', fontsize=12, fontweight='bold')
    ax3.set_ylabel('Long Ratio (% of BUY trades)')
    ax3.set_ylim([0, 1])
    ax3.legend()
    ax3.grid(axis='y', alpha=0.3)
    
    # 4. Position size
    ax4 = axes[1, 1]
    size_stats = daily_metrics.groupby('sentiment_binary')['avg_position_size'].mean()
    ax4.bar(size_stats.index, size_stats.values,
            color=[colors[idx] for idx in size_stats.index],
            alpha=0.7)
    ax4.set_title('Average Position Size by Sentiment', fontsize=12, fontweight='bold')
    ax4.set_ylabel('Position Size ($)')
    ax4.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig

def plot_segment_analysis(daily_metrics: pd.DataFrame, segment_col: str, 
                         metric_col: str = 'total_pnl', 
                         save_path: Optional[str] = None):
    """Plot performance comparison across trader segments."""
    fig, axes = plt.subplots(1, 2, figsize=(15, 6))
    
    # 1. Performance by segment and sentiment
    ax1 = axes[0]
    pivot_data = daily_metrics.pivot_table(
        values=metric_col,
        index='sentiment_binary',
        columns=segment_col,
        aggfunc='mean'
    )
    
    pivot_data.plot(kind='bar', ax=ax1, width=0.8)
    ax1.set_title(f'{metric_col.replace("_", " ").title()} by {segment_col.replace("_", " ").title()} and Sentiment',
                  fontsize=12, fontweight='bold')
    ax1.set_xlabel('Sentiment')
    ax1.set_ylabel(metric_col.replace("_", " ").title())
    ax1.legend(title=segment_col.replace("_", " ").title(), bbox_to_anchor=(1.05, 1))
    ax1.grid(axis='y', alpha=0.3)
    ax1.axhline(y=0, color='black', linestyle='--', alpha=0.3)
    
    # 2. Distribution within each segment
    ax2 = axes[1]
    segment_stats = daily_metrics.groupby(segment_col)[metric_col].agg(['mean', 'std', 'count'])
    segment_stats['se'] = segment_stats['std'] / np.sqrt(segment_stats['count'])
    
    x_pos = range(len(segment_stats))
    ax2.bar(x_pos, segment_stats['mean'], alpha=0.7)
    ax2.errorbar(x_pos, segment_stats['mean'], 
                 yerr=1.96 * segment_stats['se'],
                 fmt='none', color='black', capsize=5)
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(segment_stats.index, rotation=45, ha='right')
    ax2.set_title(f'{metric_col.replace("_", " ").title()} by {segment_col.replace("_", " ").title()}',
                  fontsize=12, fontweight='bold')
    ax2.set_ylabel(f'Mean {metric_col.replace("_", " ").title()}')
    ax2.grid(axis='y', alpha=0.3)
    ax2.axhline(y=0, color='black', linestyle='--', alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig

def plot_correlation_matrix(daily_metrics: pd.DataFrame, save_path: Optional[str] = None):
    """Plot correlation matrix of key metrics."""
    metrics_to_correlate = ['total_pnl', 'num_trades', 'leverage_proxy', 
                           'long_ratio', 'avg_position_size', 'win_rate',
                           'sentiment_value']
    
    correlation_df = daily_metrics[metrics_to_correlate].corr()
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    sns.heatmap(correlation_df, annot=True, fmt='.2f', cmap='coolwarm', 
                center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8},
                ax=ax)
    
    ax.set_title('Correlation Matrix of Trading Metrics', fontsize=14, fontweight='bold', pad=20)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig

def plot_time_series_comparison(daily_metrics: pd.DataFrame, save_path: Optional[str] = None):
    """Plot time series of key metrics over time."""
    fig, axes = plt.subplots(3, 1, figsize=(15, 12))
    
    # Aggregate by date
    daily_agg = daily_metrics.groupby('date').agg({
        'total_pnl': 'sum',
        'num_trades': 'sum',
        'sentiment_value': 'first',
        'sentiment_binary': 'first'
    }).reset_index()
    
    daily_agg = daily_agg.sort_values('date')
    
    # 1. Cumulative PnL
    ax1 = axes[0]
    daily_agg['cumulative_pnl'] = daily_agg['total_pnl'].cumsum()
    ax1.plot(daily_agg['date'], daily_agg['cumulative_pnl'], linewidth=2, color='#3498db')
    ax1.fill_between(daily_agg['date'], 0, daily_agg['cumulative_pnl'], alpha=0.3, color='#3498db')
    ax1.set_title('Cumulative PnL Over Time', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Cumulative PnL ($)')
    ax1.grid(alpha=0.3)
    ax1.axhline(y=0, color='black', linestyle='--', alpha=0.3)
    
    # 2. Trading volume
    ax2 = axes[1]
    ax2.bar(daily_agg['date'], daily_agg['num_trades'], alpha=0.7, color='#9b59b6')
    ax2.set_title('Trading Activity Over Time', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Number of Trades')
    ax2.grid(axis='y', alpha=0.3)
    
    # 3. Sentiment overlay
    ax3 = axes[2]
    colors = {'Fear': '#e74c3c', 'Greed': '#2ecc71', 'Neutral': '#95a5a6'}
    for sentiment in ['Fear', 'Greed', 'Neutral']:
        mask = daily_agg['sentiment_binary'] == sentiment
        ax3.scatter(daily_agg[mask]['date'], 
                   daily_agg[mask]['sentiment_value'],
                   c=colors[sentiment], label=sentiment, alpha=0.6, s=20)
    
    ax3.set_title('Market Sentiment Over Time', fontsize=12, fontweight='bold')
    ax3.set_xlabel('Date')
    ax3.set_ylabel('Sentiment Value')
    ax3.legend()
    ax3.grid(alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    return fig
