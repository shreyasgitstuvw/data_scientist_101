"""
Market Sentiment & Trader Behavior Analysis Package

This package contains utilities for analyzing the relationship between
market sentiment and trader performance.
"""

__version__ = '1.0.2'
__author__ = 'Data Science Team'

from .data_processing import (
    load_sentiment_data,
    load_trader_data,
    process_trader_data,
    merge_sentiment_trader_data,
    calculate_trader_metrics,
    segment_traders,
    get_data_summary
)

from .visualization import (
    plot_sentiment_distribution,
    plot_pnl_by_sentiment,
    plot_behavior_by_sentiment,
    plot_segment_analysis,
    plot_correlation_matrix,
    plot_time_series_comparison
)

# Optional modules (require scikit-learn)
try:
    from .predictive_modeling import (
        prepare_predictive_features,
        train_volatility_predictor,
        train_profitability_classifier,
        generate_prediction_report,
        save_models,
        load_models
    )
    PREDICTIVE_AVAILABLE = True
except ImportError:
    PREDICTIVE_AVAILABLE = False

try:
    from .clustering import (
        prepare_clustering_features,
        cluster_traders,
        plot_cluster_analysis,
        generate_cluster_report
    )
    CLUSTERING_AVAILABLE = True
except ImportError:
    CLUSTERING_AVAILABLE = False

__all__ = [
    'load_sentiment_data',
    'load_trader_data',
    'process_trader_data',
    'merge_sentiment_trader_data',
    'calculate_trader_metrics',
    'segment_traders',
    'get_data_summary',
    'plot_sentiment_distribution',
    'plot_pnl_by_sentiment',
    'plot_behavior_by_sentiment',
    'plot_segment_analysis',
    'plot_correlation_matrix',
    'plot_time_series_comparison',
]

# Add optional exports if available
if PREDICTIVE_AVAILABLE:
    __all__.extend([
        'prepare_predictive_features',
        'train_volatility_predictor',
        'train_profitability_classifier',
        'generate_prediction_report',
        'save_models',
        'load_models',
    ])

if CLUSTERING_AVAILABLE:
    __all__.extend([
        'prepare_clustering_features',
        'cluster_traders',
        'plot_cluster_analysis',
        'generate_cluster_report',
    ])
