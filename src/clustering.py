"""
Clustering Module for Trader Behavioral Archetypes

This module implements unsupervised learning to identify distinct trader personas
based on their trading behavior patterns.
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, Optional
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score, calinski_harabasz_score, davies_bouldin_score
import matplotlib.pyplot as plt
import seaborn as sns

def prepare_clustering_features(daily_metrics: pd.DataFrame, trader_stats: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare trader-level features for clustering.
    
    Features include aggregated behavior metrics across all trading days.
    
    Args:
        daily_metrics: DataFrame with daily trader metrics
        trader_stats: DataFrame with trader-level statistics
        
    Returns:
        DataFrame with trader-level features for clustering
    """
    # Start with trader_stats
    features = trader_stats.copy()
    
    # Add behavioral consistency metrics
    behavior_stats = daily_metrics.groupby('account').agg({
        'num_trades': ['mean', 'std', 'min', 'max'],
        'leverage_proxy': ['mean', 'std', 'min', 'max'],
        'long_ratio': ['mean', 'std'],
        'avg_position_size': ['mean', 'std'],
        'win_rate': ['mean', 'std'],
        'total_pnl': ['mean', 'std', 'sum'],
        'total_volume': 'sum'
    })
    
    # Flatten column names
    behavior_stats.columns = ['_'.join(col).strip() for col in behavior_stats.columns.values]
    behavior_stats = behavior_stats.reset_index()
    
    # Merge with trader_stats
    features = features.merge(behavior_stats, on='account', how='left')
    
    # Calculate additional derived features
    features['pnl_consistency'] = features['total_pnl_mean'] / (features['total_pnl_std'] + 1)
    features['trade_consistency'] = features['num_trades_mean'] / (features['num_trades_std'] + 1)
    features['leverage_consistency'] = features['leverage_proxy_mean'] / (features['leverage_proxy_std'] + 1)
    
    # Risk-adjusted return (Sharpe-like ratio)
    features['sharpe_proxy'] = features['total_pnl_sum'] / (features['total_pnl_std'] + 1)
    
    # Trade intensity
    features['trade_intensity'] = features['num_trades'] / (features['total_volume_sum'] + 1)
    
    # Win rate stability
    features['win_rate_stability'] = 1 / (features['win_rate_std'] + 0.01)
    
    return features

def determine_optimal_clusters(features_scaled: np.ndarray, max_clusters: int = 10) -> Dict:
    """
    Determine optimal number of clusters using multiple metrics.
    
    Args:
        features_scaled: Scaled feature matrix
        max_clusters: Maximum number of clusters to test
        
    Returns:
        Dictionary with scores for different cluster counts
    """
    scores = {
        'n_clusters': [],
        'inertia': [],
        'silhouette': [],
        'calinski_harabasz': [],
        'davies_bouldin': []
    }
    
    for n in range(2, min(max_clusters + 1, len(features_scaled))):
        kmeans = KMeans(n_clusters=n, random_state=42, n_init=10)
        labels = kmeans.fit_predict(features_scaled)
        
        scores['n_clusters'].append(n)
        scores['inertia'].append(kmeans.inertia_)
        scores['silhouette'].append(silhouette_score(features_scaled, labels))
        scores['calinski_harabasz'].append(calinski_harabasz_score(features_scaled, labels))
        scores['davies_bouldin'].append(davies_bouldin_score(features_scaled, labels))
    
    return scores

def cluster_traders(features: pd.DataFrame, n_clusters: int = 4, 
                   method: str = 'kmeans') -> Tuple[pd.DataFrame, Dict]:
    """
    Cluster traders into behavioral archetypes.
    
    Args:
        features: DataFrame with trader-level features
        n_clusters: Number of clusters to create
        method: Clustering method ('kmeans' or 'hierarchical')
        
    Returns:
        Tuple of (features with cluster labels, clustering info dict)
    """
    # Select features for clustering (exclude identifiers and redundant columns)
    clustering_cols = [
        'total_pnl', 'num_trades', 'leverage_proxy', 'win_rate',
        'num_trades_mean', 'num_trades_std',
        'leverage_proxy_mean', 'leverage_proxy_std',
        'long_ratio_mean', 'avg_position_size_mean',
        'total_pnl_mean', 'total_pnl_std',
        'pnl_consistency', 'trade_consistency', 'sharpe_proxy',
        'win_rate_stability'
    ]
    
    # Filter to existing columns
    clustering_cols = [col for col in clustering_cols if col in features.columns]
    
    X = features[clustering_cols].fillna(0)
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Apply clustering
    if method == 'kmeans':
        clusterer = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    elif method == 'hierarchical':
        clusterer = AgglomerativeClustering(n_clusters=n_clusters)
    else:
        raise ValueError(f"Unknown method: {method}")
    
    labels = clusterer.fit_predict(X_scaled)
    
    # Add cluster labels to features
    features_clustered = features.copy()
    features_clustered['cluster'] = labels
    
    # Calculate cluster statistics
    cluster_stats = features_clustered.groupby('cluster')[clustering_cols].mean()
    
    # Assign cluster names based on characteristics
    cluster_names = assign_cluster_names(cluster_stats)
    features_clustered['cluster_name'] = features_clustered['cluster'].map(cluster_names)
    
    # Evaluate clustering quality
    silhouette = silhouette_score(X_scaled, labels)
    calinski = calinski_harabasz_score(X_scaled, labels)
    davies_bouldin = davies_bouldin_score(X_scaled, labels)
    
    # PCA for visualization
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X_scaled)
    features_clustered['pca1'] = X_pca[:, 0]
    features_clustered['pca2'] = X_pca[:, 1]
    
    # Clustering info
    info = {
        'method': method,
        'n_clusters': n_clusters,
        'silhouette_score': silhouette,
        'calinski_harabasz_score': calinski,
        'davies_bouldin_score': davies_bouldin,
        'cluster_stats': cluster_stats,
        'cluster_names': cluster_names,
        'scaler': scaler,
        'pca': pca,
        'feature_columns': clustering_cols,
        'pca_explained_variance': pca.explained_variance_ratio_
    }
    
    return features_clustered, info

def assign_cluster_names(cluster_stats: pd.DataFrame) -> Dict[int, str]:
    """
    Assign meaningful names to clusters based on their characteristics.
    
    Args:
        cluster_stats: DataFrame with mean values for each cluster
        
    Returns:
        Dictionary mapping cluster ID to name
    """
    names = {}
    
    for cluster_id in cluster_stats.index:
        stats = cluster_stats.loc[cluster_id]
        
        # Determine characteristics
        high_leverage = stats.get('leverage_proxy_mean', 0) > cluster_stats['leverage_proxy_mean'].median()
        high_frequency = stats.get('num_trades', 0) > cluster_stats['num_trades'].median()
        high_profit = stats.get('total_pnl', 0) > cluster_stats['total_pnl'].median()
        high_consistency = stats.get('pnl_consistency', 0) > cluster_stats['pnl_consistency'].median()
        high_winrate = stats.get('win_rate', 0) > cluster_stats['win_rate'].median()
        
        # Assign name based on dominant characteristics
        if high_profit and high_consistency and high_winrate:
            names[cluster_id] = "Consistent Winners"
        elif high_leverage and high_frequency:
            names[cluster_id] = "Aggressive High-Frequency"
        elif high_frequency and not high_leverage:
            names[cluster_id] = "Conservative Scalpers"
        elif not high_frequency and high_leverage:
            names[cluster_id] = "Swing Traders"
        elif high_profit and not high_consistency:
            names[cluster_id] = "Volatile High-Rollers"
        elif not high_profit and high_frequency:
            names[cluster_id] = "Active Strugglers"
        else:
            names[cluster_id] = f"Mixed Profile {cluster_id}"
    
    return names

def plot_cluster_analysis(features_clustered: pd.DataFrame, info: Dict, 
                         save_path: Optional[str] = None):
    """
    Create comprehensive visualization of cluster analysis.
    
    Args:
        features_clustered: DataFrame with cluster assignments
        info: Clustering info dictionary
        save_path: Optional path to save the figure
    """
    fig = plt.figure(figsize=(16, 12))
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
    
    # Color palette
    n_clusters = info['n_clusters']
    colors = sns.color_palette('husl', n_clusters)
    
    # 1. PCA visualization
    ax1 = fig.add_subplot(gs[0, :2])
    for cluster_id in range(n_clusters):
        mask = features_clustered['cluster'] == cluster_id
        cluster_name = info['cluster_names'][cluster_id]
        ax1.scatter(features_clustered[mask]['pca1'], 
                   features_clustered[mask]['pca2'],
                   c=[colors[cluster_id]], label=cluster_name, 
                   alpha=0.6, s=100, edgecolors='black', linewidth=0.5)
    
    ax1.set_xlabel(f'PC1 ({info["pca_explained_variance"][0]:.1%} variance)', fontsize=11)
    ax1.set_ylabel(f'PC2 ({info["pca_explained_variance"][1]:.1%} variance)', fontsize=11)
    ax1.set_title('Trader Clusters (PCA Projection)', fontsize=13, fontweight='bold')
    ax1.legend(loc='best', framealpha=0.9)
    ax1.grid(alpha=0.3)
    
    # 2. Cluster sizes
    ax2 = fig.add_subplot(gs[0, 2])
    cluster_counts = features_clustered['cluster_name'].value_counts()
    ax2.barh(range(len(cluster_counts)), cluster_counts.values, color=colors)
    ax2.set_yticks(range(len(cluster_counts)))
    ax2.set_yticklabels(cluster_counts.index, fontsize=9)
    ax2.set_xlabel('Number of Traders')
    ax2.set_title('Cluster Sizes', fontsize=11, fontweight='bold')
    ax2.grid(axis='x', alpha=0.3)
    
    # 3. Total PnL by cluster
    ax3 = fig.add_subplot(gs[1, 0])
    pnl_by_cluster = features_clustered.groupby('cluster_name')['total_pnl'].mean().sort_values()
    ax3.barh(range(len(pnl_by_cluster)), pnl_by_cluster.values, 
             color=[colors[i] for i in range(len(pnl_by_cluster))])
    ax3.set_yticks(range(len(pnl_by_cluster)))
    ax3.set_yticklabels(pnl_by_cluster.index, fontsize=9)
    ax3.set_xlabel('Mean Total PnL ($)')
    ax3.set_title('Profitability by Cluster', fontsize=11, fontweight='bold')
    ax3.axvline(x=0, color='black', linestyle='--', alpha=0.3)
    ax3.grid(axis='x', alpha=0.3)
    
    # 4. Win rate by cluster
    ax4 = fig.add_subplot(gs[1, 1])
    winrate_by_cluster = features_clustered.groupby('cluster_name')['win_rate'].mean().sort_values()
    ax4.barh(range(len(winrate_by_cluster)), winrate_by_cluster.values,
             color=[colors[i] for i in range(len(winrate_by_cluster))])
    ax4.set_yticks(range(len(winrate_by_cluster)))
    ax4.set_yticklabels(winrate_by_cluster.index, fontsize=9)
    ax4.set_xlabel('Mean Win Rate')
    ax4.set_title('Win Rate by Cluster', fontsize=11, fontweight='bold')
    ax4.set_xlim([0, 1])
    ax4.grid(axis='x', alpha=0.3)
    
    # 5. Leverage by cluster
    ax5 = fig.add_subplot(gs[1, 2])
    leverage_by_cluster = features_clustered.groupby('cluster_name')['leverage_proxy'].mean().sort_values()
    ax5.barh(range(len(leverage_by_cluster)), leverage_by_cluster.values,
             color=[colors[i] for i in range(len(leverage_by_cluster))])
    ax5.set_yticks(range(len(leverage_by_cluster)))
    ax5.set_yticklabels(leverage_by_cluster.index, fontsize=9)
    ax5.set_xlabel('Mean Leverage Proxy')
    ax5.set_title('Leverage by Cluster', fontsize=11, fontweight='bold')
    ax5.grid(axis='x', alpha=0.3)
    
    # 6. Trading frequency by cluster
    ax6 = fig.add_subplot(gs[2, 0])
    trades_by_cluster = features_clustered.groupby('cluster_name')['num_trades'].mean().sort_values()
    ax6.barh(range(len(trades_by_cluster)), trades_by_cluster.values,
             color=[colors[i] for i in range(len(trades_by_cluster))])
    ax6.set_yticks(range(len(trades_by_cluster)))
    ax6.set_yticklabels(trades_by_cluster.index, fontsize=9)
    ax6.set_xlabel('Mean Number of Trades')
    ax6.set_title('Trading Frequency by Cluster', fontsize=11, fontweight='bold')
    ax6.grid(axis='x', alpha=0.3)
    
    # 7. Cluster quality metrics
    ax7 = fig.add_subplot(gs[2, 1:])
    metrics_text = [
        f"Clustering Method: {info['method'].upper()}",
        f"Number of Clusters: {info['n_clusters']}",
        f"",
        f"Quality Metrics:",
        f"  Silhouette Score:       {info['silhouette_score']:.4f} (higher is better, range: -1 to 1)",
        f"  Calinski-Harabasz:     {info['calinski_harabasz_score']:.2f} (higher is better)",
        f"  Davies-Bouldin:        {info['davies_bouldin_score']:.4f} (lower is better)",
        f"",
        f"PCA Variance Explained: {sum(info['pca_explained_variance']):.1%} (2 components)"
    ]
    ax7.text(0.05, 0.95, '\n'.join(metrics_text), transform=ax7.transAxes,
             fontsize=10, verticalalignment='top', family='monospace',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))
    ax7.axis('off')
    
    plt.suptitle('Trader Behavioral Archetypes - Cluster Analysis', 
                 fontsize=15, fontweight='bold', y=0.995)
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✓ Cluster analysis plot saved to {save_path}")
    
    return fig

def generate_cluster_report(features_clustered: pd.DataFrame, info: Dict) -> str:
    """
    Generate a text report describing each cluster.
    
    Args:
        features_clustered: DataFrame with cluster assignments
        info: Clustering info dictionary
        
    Returns:
        Formatted report string
    """
    report = []
    report.append("=" * 80)
    report.append("TRADER BEHAVIORAL ARCHETYPES - CLUSTER ANALYSIS REPORT")
    report.append("=" * 80)
    report.append(f"\nClustering Method: {info['method'].upper()}")
    report.append(f"Number of Clusters: {info['n_clusters']}")
    report.append(f"Total Traders: {len(features_clustered)}")
    
    report.append("\nClustering Quality Metrics:")
    report.append(f"  Silhouette Score:       {info['silhouette_score']:.4f}")
    report.append(f"  Calinski-Harabasz:     {info['calinski_harabasz_score']:.2f}")
    report.append(f"  Davies-Bouldin:        {info['davies_bouldin_score']:.4f}")
    
    report.append("\n" + "=" * 80)
    report.append("CLUSTER PROFILES")
    report.append("=" * 80)
    
    for cluster_id in sorted(features_clustered['cluster'].unique()):
        cluster_data = features_clustered[features_clustered['cluster'] == cluster_id]
        cluster_name = info['cluster_names'][cluster_id]
        
        report.append(f"\n[Cluster {cluster_id}] {cluster_name.upper()}")
        report.append("-" * 80)
        report.append(f"Size: {len(cluster_data)} traders ({len(cluster_data)/len(features_clustered)*100:.1f}%)")
        
        report.append(f"\nPerformance:")
        report.append(f"  Mean Total PnL:        ${cluster_data['total_pnl'].mean():,.2f}")
        report.append(f"  Mean Win Rate:         {cluster_data['win_rate'].mean():.1%}")
        report.append(f"  PnL Std Dev:           ${cluster_data['total_pnl_std'].mean():,.2f}")
        
        report.append(f"\nBehavior:")
        report.append(f"  Mean Trades:           {cluster_data['num_trades'].mean():.0f}")
        report.append(f"  Mean Leverage:         {cluster_data['leverage_proxy'].mean():.2f}x")
        report.append(f"  Mean Position Size:    ${cluster_data['avg_position_size_mean'].mean():,.2f}")
        report.append(f"  Long Ratio:            {cluster_data['long_ratio_mean'].mean():.1%}")
        
        report.append(f"\nCharacteristics:")
        report.append(f"  PnL Consistency:       {cluster_data['pnl_consistency'].mean():.2f}")
        report.append(f"  Trade Consistency:     {cluster_data['trade_consistency'].mean():.2f}")
        report.append(f"  Sharpe Proxy:          {cluster_data['sharpe_proxy'].mean():.2f}")
    
    report.append("\n" + "=" * 80)
    report.append("Cluster analysis complete!")
    report.append("=" * 80)
    
    return "\n".join(report)