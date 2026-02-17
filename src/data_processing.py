"""
Data Processing Utilities for Market Sentiment & Trader Behavior Analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Tuple, Dict, List


def load_sentiment_data(filepath: str) -> pd.DataFrame:
    """
    Load and process fear/greed index data.

    Args:
        filepath: Path to the sentiment CSV file

    Returns:
        Processed DataFrame with datetime index
    """
    df = pd.read_csv(filepath)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)

    # Create binary sentiment column for easier analysis
    df['sentiment_binary'] = df['classification'].apply(
        lambda x: 'Fear' if x in ['Fear', 'Extreme Fear'] else
        ('Greed' if x in ['Greed', 'Extreme Greed'] else 'Neutral')
    )

    return df


def load_trader_data(filepath_list: List[str]) -> pd.DataFrame:
    """
    Load and combine historical trader data from multiple files.

    Args:
        filepath_list: List of paths to trader CSV files

    Returns:
        Combined and processed DataFrame
    """
    dfs = []

    for filepath in filepath_list:
        df = pd.read_csv(filepath)

        # Handle different column formats
        if df.columns[0] != 'Account':
            # If first column doesn't have header, it's the account
            df.columns = ['Account', 'Coin', 'Execution Price', 'Size Tokens', 'Size USD',
                          'Side', 'Timestamp IST', 'Start Position', 'Direction',
                          'Closed PnL', 'Transaction Hash', 'Order ID', 'Crossed',
                          'Fee', 'Trade ID', 'Timestamp']

        dfs.append(df)

    # Combine all dataframes
    combined_df = pd.concat(dfs, ignore_index=True)

    return combined_df


def process_trader_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Process and clean trader data.

    Args:
        df: Raw trader DataFrame

    Returns:
        Processed DataFrame with cleaned columns and datetime
    """
    # Create a copy to avoid modifying original
    df = df.copy()

    # Convert timestamp - handle DD-MM-YYYY HH:MM format
    df['datetime'] = pd.to_datetime(df['Timestamp IST'], format='%d-%m-%Y %H:%M', errors='coerce')

    # Extract date for daily aggregation
    df['date'] = df['datetime'].dt.date
    df['date'] = pd.to_datetime(df['date'])

    # Clean numeric columns
    numeric_cols = ['Execution Price', 'Size Tokens', 'Size USD', 'Start Position',
                    'Closed PnL', 'Fee']

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Create position size column (absolute value)
    df['position_size'] = df['Size USD'].abs()

    # Calculate net PnL (closed PnL minus fees)
    df['net_pnl'] = df['Closed PnL'] - df['Fee']

    # Extract leverage from positions (if start position != 0)
    df['is_leveraged'] = df['Start Position'].abs() > df['Size Tokens'].abs()

    # Create trade type flag
    df['is_open'] = df['Direction'].str.contains('Open', na=False)
    df['is_close'] = df['Direction'].str.contains('Close', na=False)

    return df


def merge_sentiment_trader_data(sentiment_df: pd.DataFrame,
                                trader_df: pd.DataFrame) -> pd.DataFrame:
    """
    Merge sentiment and trader data on date.

    Args:
        sentiment_df: Fear/Greed index DataFrame
        trader_df: Trader activity DataFrame

    Returns:
        Merged DataFrame
    """
    # Ensure both have date columns
    merged_df = trader_df.merge(
        sentiment_df[['date', 'value', 'classification', 'sentiment_binary']],
        on='date',
        how='left'
    )

    return merged_df


def calculate_trader_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate key trader performance metrics by account and date.

    Args:
        df: Merged trader-sentiment DataFrame

    Returns:
        DataFrame with aggregated metrics per trader per day
    """
    # Group by account and date
    daily_metrics = df.groupby(['Account', 'date']).agg({
        'net_pnl': ['sum', 'mean', 'std', 'count'],  # PnL metrics
        'position_size': ['mean', 'sum', 'max'],  # Size metrics
        'Fee': 'sum',  # Total fees
        'Coin': 'nunique',  # Number of unique coins traded
        'Side': lambda x: (x == 'BUY').sum() / len(x) if len(x) > 0 else 0,  # Long ratio
        'is_close': 'sum',  # Number of position closes
        'classification': 'first',  # Sentiment for that day
        'sentiment_binary': 'first',  # Binary sentiment
        'value': 'first'  # Sentiment value
    }).reset_index()

    # Flatten column names
    daily_metrics.columns = ['account', 'date',
                             'total_pnl', 'avg_pnl', 'pnl_volatility', 'num_trades',
                             'avg_position_size', 'total_volume', 'max_position_size',
                             'total_fees', 'num_coins', 'long_ratio',
                             'num_closes', 'sentiment', 'sentiment_binary', 'sentiment_value']

    # Calculate win rate (trades with positive PnL)
    win_counts = df[df['is_close'] == True].groupby(['Account', 'date']).apply(
        lambda x: (x['net_pnl'] > 0).sum() / len(x) if len(x) > 0 else 0
    ).reset_index(name='win_rate')

    daily_metrics = daily_metrics.merge(win_counts, left_on=['account', 'date'], right_on=['Account', 'date'],
                                        how='left')
    daily_metrics = daily_metrics.drop('Account', axis=1, errors='ignore')
    daily_metrics['win_rate'] = daily_metrics['win_rate'].fillna(0)

    # Estimate leverage proxy:
    # We use avg position size as the leverage signal — larger average trades
    # indicate higher capital deployment (risk appetite / effective leverage).
    # The previous max/avg ratio was measuring within-day trade size variability,
    # not actual leverage, causing all traders to appear as "High Leverage".
    daily_metrics['leverage_proxy'] = daily_metrics['avg_position_size']

    return daily_metrics


def segment_traders(daily_metrics: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Segment traders based on their behavior patterns.

    Args:
        daily_metrics: DataFrame with trader daily metrics

    Returns:
        Tuple of (daily_metrics with segments, trader_stats)
    """
    # Calculate overall trader statistics
    trader_stats = daily_metrics.groupby('account').agg({
        'total_pnl': 'sum',
        'num_trades': 'sum',
        'leverage_proxy': 'mean',
        'win_rate': 'mean',
        'total_volume': 'sum'
    }).reset_index()

    # Segment by leverage — qcut guarantees ~equal thirds regardless of data range
    trader_stats['leverage_segment'] = pd.qcut(
        trader_stats['leverage_proxy'],
        q=3,
        labels=['Low Leverage', 'Medium Leverage', 'High Leverage'],
        duplicates='drop'
    )

    # Segment by trading frequency — qcut guarantees ~equal thirds
    trader_stats['frequency_segment'] = pd.qcut(
        trader_stats['num_trades'],
        q=3,
        labels=['Infrequent', 'Moderate', 'High Frequency'],
        duplicates='drop'
    )

    # Segment by profitability — kept as absolute thresholds (meaningful business logic)
    trader_stats['profitability_segment'] = pd.cut(
        trader_stats['total_pnl'],
        bins=[-float('inf'), -100, 100, float('inf')],
        labels=['Losing', 'Break-even', 'Profitable']
    )

    # Segment by consistency (win rate) — qcut guarantees ~equal thirds
    trader_stats['consistency_segment'] = pd.qcut(
        trader_stats['win_rate'],
        q=3,
        labels=['Inconsistent', 'Moderate', 'Consistent'],
        duplicates='drop'
    )

    # Merge segments back to daily metrics
    daily_metrics = daily_metrics.merge(
        trader_stats[['account', 'leverage_segment', 'frequency_segment',
                      'profitability_segment', 'consistency_segment']],
        on='account',
        how='left'
    )

    return daily_metrics, trader_stats


def get_data_summary(df: pd.DataFrame) -> Dict:
    """
    Generate summary statistics for a DataFrame.

    Args:
        df: Input DataFrame

    Returns:
        Dictionary with summary statistics
    """
    summary = {
        'num_rows': len(df),
        'num_columns': len(df.columns),
        'missing_values': df.isnull().sum().to_dict(),
        'duplicate_rows': df.duplicated().sum(),
        'date_range': (df['date'].min(), df['date'].max()) if 'date' in df.columns else None,
        'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 ** 2
    }

    return summary
