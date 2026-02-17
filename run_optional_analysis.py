"""
Run Optional Analysis Features

This script runs the optional bonus features:
1. Predictive modeling (next-day volatility & profitability)
2. Trader clustering (behavioral archetypes)

Usage:
    python run_optional_analysis.py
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
    segment_traders
)

from predictive_modeling import (
    prepare_predictive_features,
    train_volatility_predictor,
    train_profitability_classifier,
    generate_prediction_report,
    save_models
)

from clustering import (
    prepare_clustering_features,
    cluster_traders,
    plot_cluster_analysis,
    generate_cluster_report
)

def main():
    print("="*80)
    print("OPTIONAL ANALYSIS FEATURES")
    print("="*80)
    print()
    
    # Create output directories
    Path("outputs/models").mkdir(parents=True, exist_ok=True)
    Path("outputs/figures").mkdir(parents=True, exist_ok=True)
    
    # ========================
    # Part 0: Load Base Data
    # ========================
    print("[1/5] Loading data...")
    
    sentiment_df = load_sentiment_data('data/fear_greed_index.csv')
    trader_files = ['data/historical_data00.csv', 'data/historical_data01.csv']
    trader_df_raw = load_trader_data(trader_files)
    trader_df = process_trader_data(trader_df_raw)
    
    merged_df = merge_sentiment_trader_data(sentiment_df, trader_df)
    merged_df_clean = merged_df[merged_df['sentiment_binary'].notna()].copy()
    
    daily_metrics = calculate_trader_metrics(merged_df_clean)
    daily_metrics, trader_stats = segment_traders(daily_metrics)
    
    print(f"  ✓ Loaded {len(merged_df_clean):,} trades")
    print(f"  ✓ {len(daily_metrics):,} trader-day observations")
    print(f"  ✓ {trader_stats['account'].nunique():,} unique traders")
    
    # ===================================
    # Part 1: Predictive Modeling
    # ===================================
    print("\n[2/5] Training predictive models...")
    
    # Prepare features
    feature_df = prepare_predictive_features(daily_metrics)
    print(f"  ✓ Prepared {len(feature_df):,} samples for prediction")
    
    # Train volatility predictor
    print("  → Training volatility predictor...")
    vol_model, vol_scaler, vol_metrics = train_volatility_predictor(feature_df)
    print(f"    ✓ Test R²: {vol_metrics['test_r2']:.4f}, MAE: {vol_metrics['test_mae']:.2f}")
    
    # Train profitability classifier
    print("  → Training profitability classifier...")
    prof_model, prof_scaler, prof_metrics = train_profitability_classifier(feature_df)
    print(f"    ✓ Test Accuracy: {prof_metrics['test_accuracy']:.4f}")
    
    # Generate report
    prediction_report = generate_prediction_report(vol_metrics, prof_metrics)
    
    # Save report
    with open('outputs/tables/predictive_model_report.txt', 'w') as f:
        f.write(prediction_report)
    print("  ✓ Model report saved to outputs/tables/predictive_model_report.txt")
    
    # Save models
    save_models(vol_model, vol_scaler, prof_model, prof_scaler)
    
    # Save feature importance
    vol_metrics['feature_importance'].to_csv(
        'outputs/tables/volatility_feature_importance.csv', index=False
    )
    prof_metrics['feature_importance'].to_csv(
        'outputs/tables/profitability_feature_importance.csv', index=False
    )
    print("  ✓ Feature importance saved")
    
    # ==========================
    # Part 2: Clustering
    # ==========================
    print("\n[3/5] Performing cluster analysis...")
    
    # Prepare clustering features
    clustering_features = prepare_clustering_features(daily_metrics, trader_stats)
    print(f"  ✓ Prepared features for {len(clustering_features)} traders")
    
    # Perform clustering
    print("  → Running K-means clustering...")
    features_clustered, cluster_info = cluster_traders(
        clustering_features, 
        n_clusters=4, 
        method='kmeans'
    )
    
    print(f"    ✓ Silhouette Score: {cluster_info['silhouette_score']:.4f}")
    print(f"    ✓ Identified {cluster_info['n_clusters']} behavioral archetypes")
    
    # Generate cluster report
    cluster_report = generate_cluster_report(features_clustered, cluster_info)
    
    # Save report
    with open('outputs/tables/cluster_analysis_report.txt', 'w') as f:
        f.write(cluster_report)
    print("  ✓ Cluster report saved to outputs/tables/cluster_analysis_report.txt")
    
    # Save cluster assignments
    features_clustered[['account', 'cluster', 'cluster_name']].to_csv(
        'outputs/tables/trader_cluster_assignments.csv', index=False
    )
    print("  ✓ Cluster assignments saved")
    
    # ===========================
    # Part 3: Visualizations
    # ===========================
    print("\n[4/5] Generating visualizations...")
    
    # Plot cluster analysis
    plot_cluster_analysis(
        features_clustered, 
        cluster_info,
        save_path='outputs/figures/cluster_analysis.png'
    )
    
    print("  ✓ Cluster visualization saved")
    
    # ===========================
    # Part 4: Summary
    # ===========================
    print("\n[5/5] Analysis complete!")
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    print("\n📊 Predictive Models:")
    print(f"  • Volatility Predictor:       R² = {vol_metrics['test_r2']:.4f}")
    print(f"  • Profitability Classifier:   Accuracy = {prof_metrics['test_accuracy']:.4f}")
    print(f"  • Models saved to:            outputs/models/")
    
    print("\n🎯 Clustering:")
    print(f"  • Number of Clusters:         {cluster_info['n_clusters']}")
    print(f"  • Silhouette Score:           {cluster_info['silhouette_score']:.4f}")
    print(f"  • Cluster Names:")
    for cluster_id, name in cluster_info['cluster_names'].items():
        count = (features_clustered['cluster'] == cluster_id).sum()
        print(f"      [{cluster_id}] {name:30s} ({count} traders)")
    
    print("\n📁 Outputs Generated:")
    print("  • outputs/models/                  (4 model files)")
    print("  • outputs/tables/predictive_model_report.txt")
    print("  • outputs/tables/cluster_analysis_report.txt")
    print("  • outputs/tables/volatility_feature_importance.csv")
    print("  • outputs/tables/profitability_feature_importance.csv")
    print("  • outputs/tables/trader_cluster_assignments.csv")
    print("  • outputs/figures/cluster_analysis.png")
    
    print("\n🚀 Next Steps:")
    print("  1. Review reports in outputs/tables/")
    print("  2. Examine cluster visualization in outputs/figures/")
    print("  3. Run the Streamlit dashboard: streamlit run dashboard.py")
    
    print("\n" + "=" * 80)
    print("Optional analysis complete! ✨")
    print("=" * 80)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)