"""
Predictive Modeling Module for Market Sentiment & Trader Behavior Analysis

This module implements machine learning models to predict:
1. Next-day PnL volatility
2. Next-day profitability bucket (Loss/Break-even/Profit)
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, Optional
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, classification_report, confusion_matrix,
    mean_squared_error, mean_absolute_error, r2_score
)
import warnings
warnings.filterwarnings('ignore')

def prepare_predictive_features(daily_metrics: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare features for predictive modeling.
    
    Features include:
    - Current day sentiment and behavior metrics
    - Lagged features (previous day performance)
    - Rolling statistics (3-day, 7-day averages)
    
    Args:
        daily_metrics: DataFrame with daily trader metrics
        
    Returns:
        DataFrame with features and targets for prediction
    """
    # Sort by account and date
    df = daily_metrics.sort_values(['account', 'date']).copy()
    
    # Group by account for feature engineering
    feature_df_list = []
    
    for account, group in df.groupby('account'):
        group = group.sort_values('date').copy()
        
        # Current day features
        features = group[['sentiment_value', 'num_trades', 'leverage_proxy', 
                         'long_ratio', 'avg_position_size', 'win_rate']].copy()
        
        # Sentiment binary encoding
        sentiment_dummies = pd.get_dummies(group['sentiment_binary'], prefix='sentiment')
        features = pd.concat([features, sentiment_dummies], axis=1)
        
        # Lagged features (previous day)
        features['prev_pnl'] = group['total_pnl'].shift(1)
        features['prev_win_rate'] = group['win_rate'].shift(1)
        features['prev_num_trades'] = group['num_trades'].shift(1)
        
        # Rolling statistics (3-day window)
        features['pnl_rolling_mean_3d'] = group['total_pnl'].rolling(3, min_periods=1).mean()
        features['pnl_rolling_std_3d'] = group['total_pnl'].rolling(3, min_periods=1).std()
        features['trades_rolling_mean_3d'] = group['num_trades'].rolling(3, min_periods=1).mean()
        
        # Rolling statistics (7-day window)
        features['pnl_rolling_mean_7d'] = group['total_pnl'].rolling(7, min_periods=1).mean()
        features['pnl_rolling_std_7d'] = group['total_pnl'].rolling(7, min_periods=1).std()
        
        # Target variables
        features['target_pnl_volatility'] = group['pnl_volatility'].shift(-1)  # Next day volatility
        features['target_total_pnl'] = group['total_pnl'].shift(-1)  # Next day PnL
        
        # Profitability bucket
        features['target_profit_bucket'] = pd.cut(
            group['total_pnl'].shift(-1),
            bins=[-np.inf, -100, 100, np.inf],
            labels=['Loss', 'Break-even', 'Profit']
        )
        
        # Add metadata
        features['account'] = account
        features['date'] = group['date'].values
        
        feature_df_list.append(features)
    
    # Combine all accounts
    feature_df = pd.concat(feature_df_list, ignore_index=True)
    
    # Drop rows with NaN targets (last day of each account)
    feature_df = feature_df.dropna(subset=['target_total_pnl', 'target_profit_bucket'])
    
    return feature_df

def train_volatility_predictor(feature_df: pd.DataFrame) -> Tuple[RandomForestRegressor, StandardScaler, Dict]:
    """
    Train a model to predict next-day PnL volatility.
    
    Args:
        feature_df: DataFrame with features and targets
        
    Returns:
        Tuple of (trained_model, scaler, metrics_dict)
    """
    # Select features for prediction
    feature_cols = [col for col in feature_df.columns 
                   if col not in ['target_pnl_volatility', 'target_total_pnl', 
                                 'target_profit_bucket', 'account', 'date']]
    
    X = feature_df[feature_cols].fillna(0)
    y = feature_df['target_pnl_volatility'].fillna(0)
    
    # Train-test split (80-20, chronological)
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest Regressor
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train_scaled, y_train)
    
    # Predictions
    y_pred_train = model.predict(X_train_scaled)
    y_pred_test = model.predict(X_test_scaled)
    
    # Calculate metrics
    metrics = {
        'train_mse': mean_squared_error(y_train, y_pred_train),
        'test_mse': mean_squared_error(y_test, y_pred_test),
        'train_mae': mean_absolute_error(y_train, y_pred_train),
        'test_mae': mean_absolute_error(y_test, y_pred_test),
        'train_r2': r2_score(y_train, y_pred_train),
        'test_r2': r2_score(y_test, y_pred_test),
        'train_size': len(X_train),
        'test_size': len(X_test)
    }
    
    # Cross-validation score
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, 
                                scoring='neg_mean_squared_error')
    metrics['cv_mse_mean'] = -cv_scores.mean()
    metrics['cv_mse_std'] = cv_scores.std()
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    metrics['feature_importance'] = feature_importance
    
    return model, scaler, metrics

def train_profitability_classifier(feature_df: pd.DataFrame) -> Tuple[RandomForestClassifier, StandardScaler, Dict]:
    """
    Train a model to predict next-day profitability bucket.
    
    Args:
        feature_df: DataFrame with features and targets
        
    Returns:
        Tuple of (trained_model, scaler, metrics_dict)
    """
    # Select features for prediction
    feature_cols = [col for col in feature_df.columns 
                   if col not in ['target_pnl_volatility', 'target_total_pnl', 
                                 'target_profit_bucket', 'account', 'date']]
    
    X = feature_df[feature_cols].fillna(0)
    y = feature_df['target_profit_bucket']
    
    # Remove NaN targets
    mask = y.notna()
    X = X[mask]
    y = y[mask]
    
    # Train-test split (80-20, chronological)
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train Random Forest Classifier
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
        class_weight='balanced'
    )
    
    model.fit(X_train_scaled, y_train)
    
    # Predictions
    y_pred_train = model.predict(X_train_scaled)
    y_pred_test = model.predict(X_test_scaled)
    
    # Calculate metrics
    metrics = {
        'train_accuracy': accuracy_score(y_train, y_pred_train),
        'test_accuracy': accuracy_score(y_test, y_pred_test),
        'train_size': len(X_train),
        'test_size': len(X_test),
        'classification_report': classification_report(y_test, y_pred_test),
        'confusion_matrix': confusion_matrix(y_test, y_pred_test)
    }
    
    # Cross-validation score
    cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='accuracy')
    metrics['cv_accuracy_mean'] = cv_scores.mean()
    metrics['cv_accuracy_std'] = cv_scores.std()
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    metrics['feature_importance'] = feature_importance
    
    # Class distribution
    metrics['class_distribution_train'] = y_train.value_counts().to_dict()
    metrics['class_distribution_test'] = y_test.value_counts().to_dict()
    
    return model, scaler, metrics

def generate_prediction_report(volatility_metrics: Dict, profitability_metrics: Dict) -> str:
    """
    Generate a comprehensive report of model performance.
    
    Args:
        volatility_metrics: Metrics from volatility predictor
        profitability_metrics: Metrics from profitability classifier
        
    Returns:
        Formatted report string
    """
    report = []
    report.append("=" * 80)
    report.append("PREDICTIVE MODEL PERFORMANCE REPORT")
    report.append("=" * 80)
    
    # Volatility Predictor
    report.append("\n[1] VOLATILITY PREDICTOR (Regression)")
    report.append("-" * 80)
    report.append(f"Train R² Score:        {volatility_metrics['train_r2']:.4f}")
    report.append(f"Test R² Score:         {volatility_metrics['test_r2']:.4f}")
    report.append(f"Train MSE:             {volatility_metrics['train_mse']:.2f}")
    report.append(f"Test MSE:              {volatility_metrics['test_mse']:.2f}")
    report.append(f"Train MAE:             {volatility_metrics['train_mae']:.2f}")
    report.append(f"Test MAE:              {volatility_metrics['test_mae']:.2f}")
    report.append(f"CV MSE (5-fold):       {volatility_metrics['cv_mse_mean']:.2f} ± {volatility_metrics['cv_mse_std']:.2f}")
    report.append(f"Train Size:            {volatility_metrics['train_size']:,} samples")
    report.append(f"Test Size:             {volatility_metrics['test_size']:,} samples")
    
    report.append("\nTop 10 Important Features (Volatility):")
    for idx, row in volatility_metrics['feature_importance'].head(10).iterrows():
        report.append(f"  {row['feature']:30s} {row['importance']:.4f}")
    
    # Profitability Classifier
    report.append("\n[2] PROFITABILITY CLASSIFIER (Classification)")
    report.append("-" * 80)
    report.append(f"Train Accuracy:        {profitability_metrics['train_accuracy']:.4f}")
    report.append(f"Test Accuracy:         {profitability_metrics['test_accuracy']:.4f}")
    report.append(f"CV Accuracy (5-fold):  {profitability_metrics['cv_accuracy_mean']:.4f} ± {profitability_metrics['cv_accuracy_std']:.4f}")
    report.append(f"Train Size:            {profitability_metrics['train_size']:,} samples")
    report.append(f"Test Size:             {profitability_metrics['test_size']:,} samples")
    
    report.append("\nClass Distribution (Test Set):")
    for cls, count in profitability_metrics['class_distribution_test'].items():
        pct = count / profitability_metrics['test_size'] * 100
        report.append(f"  {cls:15s} {count:5d} ({pct:5.1f}%)")
    
    report.append("\nClassification Report:")
    report.append(profitability_metrics['classification_report'])
    
    report.append("\nTop 10 Important Features (Profitability):")
    for idx, row in profitability_metrics['feature_importance'].head(10).iterrows():
        report.append(f"  {row['feature']:30s} {row['importance']:.4f}")
    
    report.append("\n" + "=" * 80)
    report.append("Model training complete!")
    report.append("=" * 80)
    
    return "\n".join(report)

def save_models(volatility_model, volatility_scaler, profitability_model, 
               profitability_scaler, save_dir: str = 'outputs/models/'):
    """
    Save trained models and scalers to disk.
    
    Args:
        volatility_model: Trained volatility predictor
        volatility_scaler: Scaler for volatility features
        profitability_model: Trained profitability classifier
        profitability_scaler: Scaler for profitability features
        save_dir: Directory to save models
    """
    import pickle
    import os
    
    os.makedirs(save_dir, exist_ok=True)
    
    # Save volatility model
    with open(f'{save_dir}volatility_model.pkl', 'wb') as f:
        pickle.dump(volatility_model, f)
    
    with open(f'{save_dir}volatility_scaler.pkl', 'wb') as f:
        pickle.dump(volatility_scaler, f)
    
    # Save profitability model
    with open(f'{save_dir}profitability_model.pkl', 'wb') as f:
        pickle.dump(profitability_model, f)
    
    with open(f'{save_dir}profitability_scaler.pkl', 'wb') as f:
        pickle.dump(profitability_scaler, f)
    
    print(f"✓ Models saved to {save_dir}")

def load_models(save_dir: str = 'outputs/models/'):
    """
    Load trained models and scalers from disk.
    
    Args:
        save_dir: Directory containing saved models
        
    Returns:
        Tuple of (volatility_model, volatility_scaler, profitability_model, profitability_scaler)
    """
    import pickle
    
    with open(f'{save_dir}volatility_model.pkl', 'rb') as f:
        volatility_model = pickle.load(f)
    
    with open(f'{save_dir}volatility_scaler.pkl', 'rb') as f:
        volatility_scaler = pickle.load(f)
    
    with open(f'{save_dir}profitability_model.pkl', 'rb') as f:
        profitability_model = pickle.load(f)
    
    with open(f'{save_dir}profitability_scaler.pkl', 'rb') as f:
        profitability_scaler = pickle.load(f)
    
    return volatility_model, volatility_scaler, profitability_model, profitability_scaler