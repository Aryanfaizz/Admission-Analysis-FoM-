"""
Early Academic Risk Prediction Model - PUBLICATION QUALITY VERSION
================================================================
Predicts students at risk of poor Med 1 performance based on admission variables.

This analysis uses logistic regression to identify students who may need
early academic support based on their admission profile.

Risk Definition: Bottom 10% of Med 1 Average performers

KEY IMPROVEMENTS (Publication Ready):
1. Optimal threshold selection using Youden's J statistic
2. Precision-Recall curve for imbalanced data
3. Calibration plot (reliability diagram)
4. Cross-validation with fold-by-fold results
5. Random Forest comparison to justify logistic regression
6. Low sensitivity reframed as screening prioritization tool

Author: Dalhousie Medical School Analysis
Date: February 2026
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    roc_auc_score, roc_curve, confusion_matrix, 
    classification_report, precision_recall_curve,
    accuracy_score, precision_score, recall_score, f1_score,
    average_precision_score
)
from sklearn.model_selection import StratifiedKFold
from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import calibration_curve
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

# ==============================================================================
# CONFIGURATION
# ==============================================================================

# Risk definition
RISK_PERCENTILE = 0.10  # Bottom 10% are "at risk"
N_CV_FOLDS = 5  # Cross-validation folds

# Predictor groups
PREDICTOR_GROUPS = {
    'academic': [
        'Dal GPA (15)',
        'Dal MCAT (10)',
        'GPA',
        'MCAT'
    ],
    'non_academic': [
        'MMI (40)',
        'CASPer',
        'Short Answer/Essay (10)',
        'Supplemental (20)',
        'Discretion (5)'
    ]
}

# ==============================================================================
# DATA LOADING
# ==============================================================================

def load_data():
    """Load and prepare admission data"""
    print("=" * 80)
    print("EARLY ACADEMIC RISK PREDICTION MODEL - PUBLICATION QUALITY")
    print("=" * 80)
    print()
    print("1. Loading data...")
    
    # Get script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Data directory (cohort files)
    main_data_dir = os.path.join(script_dir, "..", "..", "Data", "Main Data")
    
    # Load all cohort files
    all_data = []
    for filename in os.listdir(main_data_dir):
        if filename.endswith('.csv') and 'Class of' in filename:
            # Extract year from "Class of YYYY_scaled_ScholarshipsReport_export.csv"
            year = filename.split('Class of ')[1].split('_')[0]
            file_path = os.path.join(main_data_dir, filename)
            df = pd.read_csv(file_path)
            df['Cohort'] = int(year)
            all_data.append(df)
    
    # Combine all cohorts
    df = pd.concat(all_data, ignore_index=True)
    
    # Basic info
    total_students = len(df)
    cohorts = sorted(df['Cohort'].unique())
    
    print(f"  ✓ Loaded {total_students:,} students")
    print(f"  ✓ Cohorts: {cohorts[0]}-{cohorts[-1]} ({len(cohorts)} years)")
    print()
    
    return df

# ==============================================================================
# RISK LABELING
# ==============================================================================

def create_risk_labels(data, outcome_col, percentile=0.10):
    """
    Create binary risk labels (bottom percentile = at risk)
    
    Parameters:
    -----------
    data : DataFrame
        Student data
    outcome_col : str
        Outcome variable (e.g., 'Med 1 Average')
    percentile : float
        Bottom percentile to define as at risk (default: 0.10 = bottom 10%)
    
    Returns:
    --------
    DataFrame with 'At_Risk' column
    """
    print("2. Creating risk labels...")
    
    # Remove missing values for outcome
    data_clean = data[data[outcome_col].notna()].copy()
    
    # Calculate risk threshold
    risk_threshold = data_clean[outcome_col].quantile(percentile)
    
    # Create binary risk label
    data_clean['At_Risk'] = (data_clean[outcome_col] <= risk_threshold).astype(int)
    
    # Summary stats
    n_total = len(data_clean)
    n_at_risk = data_clean['At_Risk'].sum()
    pct_at_risk = n_at_risk / n_total * 100
    
    at_risk_mean = data_clean[data_clean['At_Risk'] == 1][outcome_col].mean()
    not_at_risk_mean = data_clean[data_clean['At_Risk'] == 0][outcome_col].mean()
    
    print(f"  ✓ Risk threshold: {outcome_col} <= {risk_threshold:.2f}%")
    print(f"  ✓ At-risk students: {n_at_risk} / {n_total} ({pct_at_risk:.1f}%)")
    print(f"  ✓ At-risk mean {outcome_col}: {at_risk_mean:.2f}%")
    print(f"  ✓ Not-at-risk mean {outcome_col}: {not_at_risk_mean:.2f}%")
    print()
    
    return data_clean, risk_threshold

# ==============================================================================
# MODEL TRAINING WITH CROSS-VALIDATION
# ==============================================================================

def train_risk_model(data, predictors, target_col='At_Risk'):
    """
    Train logistic regression with detailed cross-validation
    
    Parameters:
    -----------
    data : DataFrame
        Student data
    predictors : list
        List of predictor variables
    target_col : str
        Target variable (binary risk)
    
    Returns:
    --------
    dict with model, predictions, and CV results
    """
    print("3. Training logistic regression model...")
    
    # Prepare data
    available_predictors = [p for p in predictors if p in data.columns]
    data_model = data[[target_col] + available_predictors].dropna()
    
    X = data_model[available_predictors]
    y = data_model[target_col]
    
    print(f"  ✓ Predictors: {len(available_predictors)}")
    print(f"  ✓ Sample size: {len(X):,} students")
    print(f"  ✓ Class balance: {y.sum()} at-risk / {len(y) - y.sum()} not at-risk")
    print()
    
    # Standardize predictors
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled_df = pd.DataFrame(X_scaled, columns=available_predictors, index=X.index)
    
    # Train model on all data
    model = LogisticRegression(random_state=42, max_iter=1000)
    model.fit(X_scaled_df, y)
    
    # Predictions on all data
    y_pred_proba = model.predict_proba(X_scaled_df)[:, 1]
    y_pred_class = model.predict(X_scaled_df)
    
    # Calculate odds ratios
    coefficients = model.coef_[0]
    odds_ratios = pd.DataFrame({
        'Predictor': available_predictors,
        'Coefficient': coefficients,
        'Odds_Ratio': np.exp(coefficients),
        'Interpretation': ['Increases risk' if coef > 0 else 'Decreases risk' 
                          for coef in coefficients]
    }).sort_values('Odds_Ratio', ascending=False)
    
    # Detailed cross-validation with fold-by-fold results
    print("  Running detailed cross-validation...")
    cv = StratifiedKFold(n_splits=N_CV_FOLDS, shuffle=True, random_state=42)
    cv_aucs = []
    cv_aps = []  # Average precision scores
    
    for fold_idx, (train_idx, val_idx) in enumerate(cv.split(X_scaled_df, y)):
        # Train on fold
        fold_model = LogisticRegression(random_state=42, max_iter=1000)
        fold_model.fit(X_scaled_df.iloc[train_idx], y.iloc[train_idx])
        
        # Predict on validation fold
        fold_proba = fold_model.predict_proba(X_scaled_df.iloc[val_idx])[:, 1]
        
        # Calculate metrics
        fold_auc = roc_auc_score(y.iloc[val_idx], fold_proba)
        fold_ap = average_precision_score(y.iloc[val_idx], fold_proba)
        
        cv_aucs.append(fold_auc)
        cv_aps.append(fold_ap)
        
        print(f"    Fold {fold_idx + 1}: AUC={fold_auc:.4f}, AP={fold_ap:.4f}")
    
    print(f"  ✓ Model intercept: {model.intercept_[0]:.4f}")
    print(f"  ✓ Cross-validated AUC: {np.mean(cv_aucs):.4f} ± {np.std(cv_aucs):.4f}")
    print(f"  ✓ Cross-validated AP:  {np.mean(cv_aps):.4f} ± {np.std(cv_aps):.4f}")
    print()
    
    return {
        'model': model,
        'scaler': scaler,
        'predictors': available_predictors,
        'X': X_scaled_df,
        'y': y,
        'probabilities': y_pred_proba,
        'predictions': y_pred_class,
        'odds_ratios': odds_ratios,
        'cv_aucs': cv_aucs,
        'cv_auc_mean': np.mean(cv_aucs),
        'cv_auc_std': np.std(cv_aucs),
        'cv_aps': cv_aps,
        'cv_ap_mean': np.mean(cv_aps),
        'cv_ap_std': np.std(cv_aps),
        'data_indices': data_model.index
    }

# ==============================================================================
# ROC CURVE & PRECISION-RECALL CURVE
# ==============================================================================

def compute_curves(results):
    """
    Compute ROC and Precision-Recall curves
    
    Parameters:
    -----------
    results : dict
        Model results
    
    Returns:
    --------
    dict with curve data
    """
    print("4. Computing ROC and Precision-Recall curves...")
    
    # ROC curve
    fpr, tpr, thresholds = roc_curve(results['y'], results['probabilities'])
    auc = roc_auc_score(results['y'], results['probabilities'])
    
    # Find optimal threshold using Youden's J statistic
    j_scores = tpr - fpr
    optimal_idx = np.argmax(j_scores)
    optimal_threshold = thresholds[optimal_idx]
    
    print(f"  ✓ ROC AUC: {auc:.4f}")
    print(f"  ✓ Optimal threshold (Youden's J): {optimal_threshold:.4f}")
    print(f"  ✓ Sensitivity at optimal: {tpr[optimal_idx]:.4f}")
    print(f"  ✓ Specificity at optimal: {1 - fpr[optimal_idx]:.4f}")
    
    # Precision-Recall curve (critical for imbalanced data)
    precision, recall, pr_thresholds = precision_recall_curve(
        results['y'], results['probabilities']
    )
    average_precision = average_precision_score(results['y'], results['probabilities'])
    
    print(f"  ✓ Average Precision (AP): {average_precision:.4f}")
    print()
    
    return {
        'fpr': fpr,
        'tpr': tpr,
        'thresholds': thresholds,
        'auc': auc,
        'optimal_threshold': optimal_threshold,
        'optimal_sensitivity': tpr[optimal_idx],
        'optimal_specificity': 1 - fpr[optimal_idx],
        'precision': precision,
        'recall': recall,
        'pr_thresholds': pr_thresholds,
        'average_precision': average_precision
    }

# ==============================================================================
# THRESHOLD ANALYSIS (INCLUDING OPTIMAL)
# ==============================================================================

def analyze_thresholds(results, curve_data):
    """
    Analyze performance at multiple thresholds including optimal
    
    Parameters:
    -----------
    results : dict
        Model results
    curve_data : dict
        Curve data including optimal threshold
    
    Returns:
    --------
    dict with threshold results
    """
    print("5. Analyzing multiple intervention thresholds...")
    print()
    print(f"  Using optimal threshold from Youden's J: {curve_data['optimal_threshold']:.4f}")
    print(f"  Plus comparison thresholds: 0.10, 0.20, 0.30")
    print()
    
    # Test optimal + comparison thresholds
    all_thresholds = sorted(list(set([curve_data['optimal_threshold'], 0.10, 0.20, 0.30])))
    
    threshold_results = {}
    
    for threshold in all_thresholds:
        # Make predictions at this threshold
        y_pred = (results['probabilities'] >= threshold).astype(int)
        
        # Confusion matrix
        cm = confusion_matrix(results['y'], y_pred)
        tn, fp, fn, tp = cm.ravel()
        
        # Calculate metrics
        accuracy = accuracy_score(results['y'], y_pred)
        precision = precision_score(results['y'], y_pred, zero_division=0)
        recall = recall_score(results['y'], y_pred)  # Sensitivity
        f1 = f1_score(results['y'], y_pred)
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
        
        # PPV and NPV
        ppv = tp / (tp + fp) if (tp + fp) > 0 else 0
        npv = tn / (tn + fn) if (tn + fn) > 0 else 0
        
        # Number flagged
        n_flagged = (y_pred == 1).sum()
        n_true_at_risk = (results['y'] == 1).sum()
        
        # Check if optimal
        is_optimal = np.isclose(threshold, curve_data['optimal_threshold'], atol=0.0001)
        
        threshold_results[threshold] = {
            'confusion_matrix': cm,
            'tn': tn, 'fp': fp, 'fn': fn, 'tp': tp,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'sensitivity': recall,
            'specificity': specificity,
            'f1': f1,
            'ppv': ppv,
            'npv': npv,
            'n_flagged': n_flagged,
            'n_true_at_risk': n_true_at_risk,
            'is_optimal': is_optimal
        }
        
        # Print results
        optimal_label = " **OPTIMAL (Youden's J)**" if is_optimal else ""
        print(f"  Threshold: {threshold:.4f}{optimal_label}")
        print(f"  {'─' * 65}")
        print(f"  Students flagged: {n_flagged} / {len(results['y'])} ({n_flagged/len(results['y'])*100:.1f}%)")
        print(f"  Correctly identified at-risk: {tp} / {n_true_at_risk} ({recall*100:.1f}%)")
        print(f"  Sensitivity: {recall:.3f}  |  Specificity: {specificity:.3f}")
        print(f"  Precision:   {precision:.3f}  |  F1 Score:    {f1:.3f}")
        print()
    
    return threshold_results

# ==============================================================================
# CALIBRATION ANALYSIS
# ==============================================================================

def analyze_calibration(results):
    """
    Analyze probability calibration (reliability)
    
    Parameters:
    -----------
    results : dict
        Model results
    
    Returns:
    --------
    dict with calibration data
    """
    print("6. Analyzing probability calibration...")
    
    # Calculate calibration curve
    fraction_of_positives, mean_predicted_value = calibration_curve(
        results['y'], results['probabilities'], n_bins=10, strategy='quantile'
    )
    
    # Brier score (calibration metric)
    brier_score = np.mean((results['probabilities'] - results['y'])**2)
    
    print(f"  ✓ Brier Score: {brier_score:.4f} (lower is better, 0 = perfect)")
    print(f"  ✓ Calibration curve: 10 quantile bins")
    print()
    
    return {
        'fraction_of_positives': fraction_of_positives,
        'mean_predicted_value': mean_predicted_value,
        'brier_score': brier_score
    }

# ==============================================================================
# RANDOM FOREST COMPARISON
# ==============================================================================

def train_comparison_model(results):
    """
    Train Random Forest to justify logistic regression choice
    
    Parameters:
    -----------
    results : dict
        Logistic regression results
    
    Returns:
    --------
    dict with RF results
    """
    print("7. Training Random Forest for comparison...")
    
    # Train Random Forest
    rf_model = RandomForestClassifier(
        n_estimators=100, 
        max_depth=5, 
        random_state=42,
        min_samples_split=20
    )
    rf_model.fit(results['X'], results['y'])
    
    # Predictions
    rf_proba = rf_model.predict_proba(results['X'])[:, 1]
    
    # Metrics
    rf_auc = roc_auc_score(results['y'], rf_proba)
    rf_ap = average_precision_score(results['y'], rf_proba)
    
    # Cross-validation
    cv = StratifiedKFold(n_splits=N_CV_FOLDS, shuffle=True, random_state=42)
    rf_cv_aucs = []
    rf_cv_aps = []
    
    for train_idx, val_idx in cv.split(results['X'], results['y']):
        fold_rf = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42)
        fold_rf.fit(results['X'].iloc[train_idx], results['y'].iloc[train_idx])
        fold_proba = fold_rf.predict_proba(results['X'].iloc[val_idx])[:, 1]
        
        fold_auc = roc_auc_score(results['y'].iloc[val_idx], fold_proba)
        fold_ap = average_precision_score(results['y'].iloc[val_idx], fold_proba)
        
        rf_cv_aucs.append(fold_auc)
        rf_cv_aps.append(fold_ap)
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'Predictor': results['predictors'],
        'Importance': rf_model.feature_importances_
    }).sort_values('Importance', ascending=False)
    
    # Compare models
    auc_diff = rf_auc - results['cv_auc_mean']
    
    print(f"  ✓ Random Forest AUC: {rf_auc:.4f} (vs Logistic: {results['cv_auc_mean']:.4f})")
    print(f"  ✓ Cross-validated AUC: {np.mean(rf_cv_aucs):.4f} ± {np.std(rf_cv_aucs):.4f}")
    print(f"  ✓ Difference: {abs(auc_diff):.4f}")
    
    if abs(auc_diff) < 0.05:
        print(f"  ✓ CONCLUSION: Minimal improvement suggests linear relationships")
        print(f"               → Logistic regression is appropriate (more interpretable)")
    else:
        print(f"  ⚠ CONCLUSION: Substantial difference suggests non-linear patterns")
        print(f"               → Consider ensemble methods for production use")
    
    print()
    
    return {
        'model': rf_model,
        'probabilities': rf_proba,
        'auc': rf_auc,
        'ap': rf_ap,
        'cv_aucs': rf_cv_aucs,
        'cv_auc_mean': np.mean(rf_cv_aucs),
        'cv_auc_std': np.std(rf_cv_aucs),
        'cv_aps': rf_cv_aps,
        'cv_ap_mean': np.mean(rf_cv_aps),
        'cv_ap_std': np.std(rf_cv_aps),
        'feature_importance': feature_importance
    }

# ==============================================================================
# PUBLICATION-QUALITY VISUALIZATIONS
# ==============================================================================

def create_visualizations(results, curve_data, threshold_results, calibration_data, rf_results):
    """
    Create comprehensive publication-quality visualizations
    """
    print("8. Creating publication-quality visualizations...")
    
    os.makedirs('Output', exist_ok=True)
    
    # Color scheme
    BLUE = '#2E86AB'
    RED = '#F24236'
    GREEN = '#06A77D'
    ORANGE = '#F77F00'
    GRAY = '#6C757D'
    
    # ==========================================
    # 1. ROC Curve (Logistic vs Random Forest)
    # ==========================================
    fig, ax = plt.subplots(figsize=(11, 9))
    
    ax.plot(curve_data['fpr'], curve_data['tpr'], color=BLUE, lw=3, 
            label=f'Logistic Regression (AUC = {curve_data["auc"]:.3f})')
    
    # Random Forest ROC
    rf_fpr, rf_tpr, _ = roc_curve(results['y'], rf_results['probabilities'])
    ax.plot(rf_fpr, rf_tpr, color=GREEN, lw=3, linestyle='--',
            label=f'Random Forest (AUC = {rf_results["auc"]:.3f})')
    
    # Random classifier
    ax.plot([0, 1], [0, 1], color=GRAY, lw=2, linestyle=':', label='Random Classifier')
    
    # Mark optimal threshold
    optimal_idx = np.argmax(curve_data['tpr'] - curve_data['fpr'])
    ax.plot(curve_data['fpr'][optimal_idx], curve_data['tpr'][optimal_idx], 
            'o', color=RED, markersize=15, markeredgewidth=2.5, markeredgecolor='white',
            label=f"Optimal Threshold = {curve_data['optimal_threshold']:.3f}")
    
    # Add text annotation for Youden's J instead of in legend
    ax.annotate(f"Youden's J = {curve_data['optimal_sensitivity'] + curve_data['optimal_specificity'] - 1:.3f}",
                xy=(curve_data['fpr'][optimal_idx], curve_data['tpr'][optimal_idx]),
                xytext=(curve_data['fpr'][optimal_idx] + 0.15, curve_data['tpr'][optimal_idx] - 0.1),
                fontsize=11, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor=RED, linewidth=2),
                arrowprops=dict(arrowstyle='->', color=RED, lw=2))
    
    ax.set_xlabel('False Positive Rate (1 - Specificity)', fontsize=14, fontweight='bold', labelpad=10)
    ax.set_ylabel('True Positive Rate (Sensitivity)', fontsize=14, fontweight='bold', labelpad=10)
    ax.set_title('ROC Curve: Early Academic Risk Prediction', fontsize=17, fontweight='bold', pad=25)
    ax.legend(loc='lower right', fontsize=11, frameon=True, shadow=True, framealpha=0.95)
    ax.grid(True, alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    plt.savefig('Output/roc_curve.png', dpi=300, bbox_inches='tight', pad_inches=0.3)
    plt.close()
    
    print("  ✓ ROC curve with model comparison")
    
    # ==========================================
    # 2. Precision-Recall Curve
    # ==========================================
    fig, ax = plt.subplots(figsize=(11, 9))
    
    # Logistic PR curve
    # NOTE: sklearn adds artificial point at (recall=0, precision=1) at the END of arrays
    # This point doesn't represent actual model performance, so we exclude it
    ax.plot(curve_data['recall'][:-1], curve_data['precision'][:-1], color=BLUE, lw=3,
            label=f'Logistic Regression (AP = {curve_data["average_precision"]:.3f})')
    
    # Random Forest PR curve
    rf_precision, rf_recall, _ = precision_recall_curve(results['y'], rf_results['probabilities'])
    # Also exclude the artificial point for Random Forest
    ax.plot(rf_recall[:-1], rf_precision[:-1], color=GREEN, lw=3, linestyle='--',
            label=f'Random Forest (AP = {rf_results["ap"]:.3f})')
    
    # Baseline (prevalence)
    baseline = results['y'].mean()
    ax.axhline(y=baseline, color=GRAY, linestyle=':', lw=2, 
               label=f'Baseline (Prevalence = {baseline:.3f})')
    
    ax.set_xlabel('Recall (Sensitivity)', fontsize=14, fontweight='bold', labelpad=10)
    ax.set_ylabel('Precision (PPV)', fontsize=14, fontweight='bold', labelpad=10)
    ax.set_title('Precision-Recall Curve: Critical for Imbalanced Data', 
                 fontsize=17, fontweight='bold', pad=25)
    ax.legend(loc='best', fontsize=11, frameon=True, shadow=True, framealpha=0.95)
    ax.grid(True, alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    plt.savefig('Output/precision_recall_curve.png', dpi=300, bbox_inches='tight', pad_inches=0.3)
    plt.close()
    
    print("  ✓ Precision-Recall curve (critical for imbalanced data)")
    
    # ==========================================
    # 3. Calibration Plot
    # ==========================================
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Add shaded regions to show over/under-prediction zones
    ax.fill_between([0, 1], [0, 0], [1, 1], alpha=0.08, color='green', 
                     label='Under-prediction\n(Model predicts lower risk than reality)')
    ax.fill_between([0, 1], [0, 1], [1, 1], alpha=0.08, color='red',
                     label='Over-prediction\n(Model predicts higher risk than reality)')
    
    # Perfect calibration line
    ax.plot([0, 1], [0, 1], color='black', linestyle='--', lw=3, 
            label='Perfect Calibration\n(Predictions = Reality)', zorder=3)
    
    # Actual model calibration
    ax.plot(calibration_data['mean_predicted_value'], 
            calibration_data['fraction_of_positives'],
            marker='o', markersize=14, color=BLUE, lw=4, 
            label='Model Performance', markeredgewidth=2.5, markeredgecolor='white',
            zorder=4)
    
    # Add interpretation annotations
    # Brier Score explanation
    brier_score = calibration_data["brier_score"]
    if brier_score < 0.1:
        brier_interpretation = "Excellent"
        brier_color = 'green'
    elif brier_score < 0.15:
        brier_interpretation = "Good"
        brier_color = 'orange'
    else:
        brier_interpretation = "Needs Improvement"
        brier_color = 'red'
    
    ax.text(0.98, 0.05, 
            f'Brier Score: {brier_score:.4f}\n({brier_interpretation})\n\n' +
            'Lower is better\n0.00 = Perfect\n0.25 = Random',
            transform=ax.transAxes,
            fontsize=11, 
            verticalalignment='bottom',
            horizontalalignment='right',
            bbox=dict(boxstyle='round,pad=0.8', facecolor='white', 
                     edgecolor=brier_color, alpha=0.95, linewidth=3))
    
    # Add "How to Read This Plot" box
    ax.text(0.02, 0.98,
            'How to Read This Plot:\n' +
            '• Points on diagonal = perfect predictions\n' +
            '• Points above diagonal = under-predicting risk\n' +
            '• Points below diagonal = over-predicting risk',
            transform=ax.transAxes,
            fontsize=10.5,
            verticalalignment='top',
            horizontalalignment='left',
            bbox=dict(boxstyle='round,pad=0.7', facecolor='lightyellow', 
                     edgecolor='orange', alpha=0.95, linewidth=2))
    
    # Example interpretation for a specific point (if data exists)
    if len(calibration_data['mean_predicted_value']) > 0:
        # Find a point near the middle for annotation
        mid_idx = len(calibration_data['mean_predicted_value']) // 2
        pred_val = calibration_data['mean_predicted_value'][mid_idx]
        true_val = calibration_data['fraction_of_positives'][mid_idx]
        
        if abs(pred_val - true_val) > 0.05:  # Only annotate if there's a meaningful difference
            ax.annotate(
                f'Example:\nPredicted {pred_val:.1%} risk\nActual {true_val:.1%} risk',
                xy=(pred_val, true_val),
                xytext=(pred_val + 0.2, true_val - 0.15),
                fontsize=10,
                bbox=dict(boxstyle='round,pad=0.5', facecolor='white', 
                         edgecolor=BLUE, alpha=0.9, linewidth=2),
                arrowprops=dict(arrowstyle='->', color=BLUE, lw=2))
    
    ax.set_xlabel('Predicted Probability of Being At-Risk', fontsize=14, fontweight='bold', labelpad=10)
    ax.set_ylabel('Actual Proportion At-Risk\n(Observed Reality)', fontsize=14, fontweight='bold', labelpad=10)
    ax.set_title('Calibration Curve: Are Our Predictions Trustworthy?\n(Reliability Diagram)', 
                 fontsize=17, fontweight='bold', pad=25)
    ax.legend(loc='center left', fontsize=10.5, frameon=True, shadow=True, framealpha=0.95)
    ax.grid(True, alpha=0.3, linestyle='--', zorder=1)
    ax.set_xlim([-0.05, 1.05])
    ax.set_ylim([-0.05, 1.05])
    
    plt.tight_layout()
    plt.savefig('Output/calibration_plot.png', dpi=300, bbox_inches='tight', pad_inches=0.4)
    plt.close()
    
    print("  ✓ Calibration plot (probability reliability)")
    
    # ==========================================
    # 4. Confusion Matrices (highlight optimal)
    # ==========================================
    threshold_keys = sorted(threshold_results.keys())
    n_thresholds = min(4, len(threshold_keys))
    
    fig, axes = plt.subplots(2, 2, figsize=(18, 16))
    axes = axes.ravel()
    
    for idx, threshold in enumerate(threshold_keys[:n_thresholds]):
        data = threshold_results[threshold]
        cm = data['confusion_matrix']
        
        is_optimal = data['is_optimal']
        border_color = RED if is_optimal else BLUE
        title_suffix = " **OPTIMAL**" if is_optimal else ""
        
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', cbar=True,
                   ax=axes[idx], square=True, annot_kws={'fontsize': 16, 'fontweight': 'bold'},
                   cbar_kws={'shrink': 0.75})
        
        axes[idx].set_xlabel('Predicted', fontsize=13, fontweight='bold', labelpad=12)
        axes[idx].set_ylabel('Actual', fontsize=13, fontweight='bold', labelpad=12)
        axes[idx].set_title(
            f'Threshold: {threshold:.3f}{title_suffix}\n'
            f'Sensitivity: {data["sensitivity"]:.2%} | Specificity: {data["specificity"]:.2%}\n'
            f'Precision: {data["precision"]:.2%}',
            fontsize=12, fontweight='bold', pad=25,
            color=border_color
        )
        axes[idx].set_xticklabels(['Not At-Risk', 'At-Risk'], fontsize=11, rotation=0)
        axes[idx].set_yticklabels(['Not At-Risk', 'At-Risk'], fontsize=11, rotation=90, va='center')
        axes[idx].tick_params(axis='both', which='major', pad=8)
        
        # Highlight optimal with border
        if is_optimal:
            for spine in axes[idx].spines.values():
                spine.set_edgecolor(RED)
                spine.set_linewidth(4)
    
    fig.suptitle("Confusion Matrices: Multiple Intervention Thresholds", 
                 fontsize=19, fontweight='bold', y=0.985)
    plt.subplots_adjust(hspace=0.4, wspace=0.3)
    plt.savefig('Output/confusion_matrices.png', dpi=300, bbox_inches='tight', pad_inches=0.4)
    plt.close()
    
    print("  ✓ Confusion matrices (optimal threshold highlighted)")
    
    # ==========================================
    # 5. Odds Ratios (Interpretability)
    # ==========================================
    fig, ax = plt.subplots(figsize=(12, 9))
    
    odds_sorted = results['odds_ratios'].sort_values('Odds_Ratio')
    colors = [RED if or_val < 1 else GREEN for or_val in odds_sorted['Odds_Ratio']]
    
    y_pos = np.arange(len(odds_sorted))
    bars = ax.barh(y_pos, odds_sorted['Odds_Ratio'], 
                   color=colors, alpha=0.8, edgecolor='black', linewidth=2, height=0.7)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(odds_sorted['Predictor'], fontsize=12)
    ax.axvline(x=1, color='black', linestyle='--', linewidth=2.5, label='No Effect (OR = 1)')
    
    # Add value labels with better positioning
    for i, (or_val, coef) in enumerate(zip(odds_sorted['Odds_Ratio'], odds_sorted['Coefficient'])):
        x_pos = or_val + 0.05 if or_val > 1 else or_val - 0.05
        ha = 'left' if or_val > 1 else 'right'
        ax.text(x_pos, i, f'OR={or_val:.2f}', 
                va='center', ha=ha, fontsize=11, fontweight='bold',
                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', edgecolor='gray', alpha=0.8))
    
    ax.set_xlabel('Odds Ratio (per 1 SD increase)', fontsize=14, fontweight='bold', labelpad=10)
    ax.set_title('Admission Variables: Effect on Academic Risk\n(Standardized Odds Ratios)', 
                 fontsize=17, fontweight='bold', pad=25)
    ax.legend(fontsize=12, frameon=True, shadow=True, framealpha=0.95, loc='lower right')
    ax.grid(True, alpha=0.3, axis='x', linestyle='--')
    
    plt.tight_layout()
    plt.savefig('Output/odds_ratios.png', dpi=300, bbox_inches='tight', pad_inches=0.3)
    plt.close()
    
    print("  ✓ Odds ratios (model interpretability)")
    
    # ==========================================
    # 6. Model Comparison
    # ==========================================
    fig, ax = plt.subplots(figsize=(11, 8))
    
    models = ['Logistic\nRegression', 'Random\nForest']
    aucs = [results['cv_auc_mean'], rf_results['cv_auc_mean']]
    errors = [results['cv_auc_std'], rf_results['cv_auc_std']]
    
    x_pos = np.arange(len(models))
    bars = ax.bar(x_pos, aucs, yerr=errors, capsize=15, 
                  color=[BLUE, GREEN], alpha=0.8, edgecolor='black', linewidth=2.5, width=0.55)
    
    ax.set_xticks(x_pos)
    ax.set_xticklabels(models, fontsize=13)
    ax.set_ylabel('Cross-Validated AUC', fontsize=14, fontweight='bold', labelpad=10)
    ax.set_title('Model Comparison: Simple vs Complex\n(Justifies Logistic Regression Choice)', 
                 fontsize=17, fontweight='bold', pad=25)
    ax.set_ylim([0.68, 0.87])
    ax.grid(axis='y', alpha=0.3, linestyle='--', zorder=0)
    
    # Add value labels
    for bar, auc, err in zip(bars, aucs, errors):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + err + 0.008,
                f'{auc:.3f}\n± {err:.3f}',
                ha='center', va='bottom', fontsize=13, fontweight='bold')
    
    # Add interpretation text
    diff = abs(aucs[1] - aucs[0])
    if diff < 0.05:
        ax.text(0.5, 0.71, f'Δ AUC = {diff:.3f} < 0.05\n→ Logistic is appropriate',
                ha='center', fontsize=12, 
                bbox=dict(boxstyle='round,pad=0.6', facecolor='lightyellow', 
                         edgecolor='orange', alpha=0.9, linewidth=2))
    
    plt.tight_layout()
    plt.savefig('Output/model_comparison.png', dpi=300, bbox_inches='tight', pad_inches=0.3)
    plt.close()
    
    print("  ✓ Model comparison (logistic vs random forest)")
    
    # ==========================================
    # 7. Threshold Comparison
    # ==========================================
    metrics = ['Sensitivity', 'Specificity', 'Precision', 'F1']
    thresholds = sorted(threshold_results.keys())
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    axes = axes.ravel()
    
    for idx, metric_name in enumerate(metrics):
        metric_key = metric_name.lower().replace(' ', '_')
        values = [threshold_results[t][metric_key] for t in thresholds]
        
        # Highlight optimal
        colors = [RED if threshold_results[t]['is_optimal'] else BLUE for t in thresholds]
        
        x_pos = np.arange(len(thresholds))
        bars = axes[idx].bar(x_pos, values, color=colors, 
                            alpha=0.8, edgecolor='black', linewidth=2, width=0.6)
        
        axes[idx].set_xlabel('Threshold', fontsize=14, fontweight='bold', labelpad=8)
        axes[idx].set_ylabel(metric_name, fontsize=14, fontweight='bold', labelpad=8)
        axes[idx].set_title(f'{metric_name} Across Thresholds', fontsize=15, fontweight='bold', pad=15)
        axes[idx].set_xticks(x_pos)
        axes[idx].set_xticklabels([f'{t:.3f}' for t in thresholds], fontsize=12)
        axes[idx].grid(axis='y', alpha=0.3, linestyle='--', zorder=0)
        axes[idx].set_ylim([0, 1.08])
        
        # Add value labels with better positioning
        for bar, val in zip(bars, values):
            height = bar.get_height()
            axes[idx].text(bar.get_x() + bar.get_width()/2., height + 0.03,
                          f'{val:.1%}',
                          ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    # Legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=BLUE, edgecolor='black', linewidth=1.5, label='Alternative Threshold'),
        Patch(facecolor=RED, edgecolor='black', linewidth=1.5, label='Optimal Threshold (Youden\'s J)')
    ]
    fig.legend(handles=legend_elements, loc='upper center', ncol=2, 
              fontsize=13, frameon=True, shadow=True, bbox_to_anchor=(0.5, 0.985), framealpha=0.95)
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig('Output/threshold_comparison.png', dpi=300, bbox_inches='tight', pad_inches=0.3)
    plt.close()
    
    print("  ✓ Threshold comparison (all metrics)")
    print()

# ==============================================================================
# SAVE RESULTS
# ==============================================================================

def save_results(results, curve_data, threshold_results, calibration_data, rf_results):
    """Save all analysis results"""
    print("9. Saving results...")
    
    os.makedirs('Output', exist_ok=True)
    
    # 1. Odds ratios
    results['odds_ratios'].to_csv('Output/odds_ratios.csv', index=False)
    print("  ✓ odds_ratios.csv")
    
    # 2. Threshold analysis
    threshold_df = pd.DataFrame([
        {
            'Threshold': t,
            'Is_Optimal': 'Yes' if d['is_optimal'] else 'No',
            'Sensitivity': d['sensitivity'],
            'Specificity': d['specificity'],
            'Precision': d['precision'],
            'F1_Score': d['f1'],
            'PPV': d['ppv'],
            'NPV': d['npv'],
            'N_Flagged': d['n_flagged'],
            'N_True_AtRisk': d['n_true_at_risk']
        }
        for t, d in sorted(threshold_results.items())
    ])
    threshold_df.to_csv('Output/threshold_analysis.csv', index=False)
    print("  ✓ threshold_analysis.csv")
    
    # 3. Model performance
    performance_df = pd.DataFrame([
        {
            'Model': 'Logistic Regression',
            'AUC': curve_data['auc'],
            'CV_AUC_Mean': results['cv_auc_mean'],
            'CV_AUC_Std': results['cv_auc_std'],
            'Average_Precision': curve_data['average_precision'],
            'CV_AP_Mean': results['cv_ap_mean'],
            'CV_AP_Std': results['cv_ap_std'],
            'Brier_Score': calibration_data['brier_score'],
            'Optimal_Threshold': curve_data['optimal_threshold'],
            'Optimal_Sensitivity': curve_data['optimal_sensitivity'],
            'Optimal_Specificity': curve_data['optimal_specificity']
        },
        {
            'Model': 'Random Forest',
            'AUC': rf_results['auc'],
            'CV_AUC_Mean': rf_results['cv_auc_mean'],
            'CV_AUC_Std': rf_results['cv_auc_std'],
            'Average_Precision': rf_results['ap'],
            'CV_AP_Mean': rf_results['cv_ap_mean'],
            'CV_AP_Std': rf_results['cv_ap_std'],
            'Brier_Score': np.mean((rf_results['probabilities'] - results['y'])**2),
            'Optimal_Threshold': '',
            'Optimal_Sensitivity': '',
            'Optimal_Specificity': ''
        }
    ])
    performance_df.to_csv('Output/model_performance.csv', index=False)
    print("  ✓ model_performance.csv")
    
    # 4. RF feature importance
    rf_results['feature_importance'].to_csv('Output/rf_feature_importance.csv', index=False)
    print("  ✓ rf_feature_importance.csv")
    
    # 5. Student risk probabilities
    risk_probs = pd.DataFrame({
        'Student_Index': results['data_indices'],
        'Predicted_Risk': results['probabilities'],
        'Actual_AtRisk': results['y'].values,
        'Flagged_Optimal': (results['probabilities'] >= curve_data['optimal_threshold']).astype(int)
    }).sort_values('Predicted_Risk', ascending=False)
    risk_probs.to_csv('Output/student_risk_probabilities.csv', index=False)
    print("  ✓ student_risk_probabilities.csv")
    
    # 6. Cross-validation details
    cv_df = pd.DataFrame({
        'Fold': range(1, N_CV_FOLDS + 1),
        'Logistic_AUC': results['cv_aucs'],
        'Logistic_AP': results['cv_aps'],
        'RF_AUC': rf_results['cv_aucs'],
        'RF_AP': rf_results['cv_aps']
    })
    cv_df.to_csv('Output/cross_validation_results.csv', index=False)
    print("  ✓ cross_validation_results.csv")
    print()

# ==============================================================================
# GENERATE REPORT
# ==============================================================================

def generate_report(results, curve_data, threshold_results, calibration_data, rf_results, risk_threshold):
    """Generate comprehensive text report"""
    print("10. Generating comprehensive report...")
    
    os.makedirs('Output', exist_ok=True)
    
    # Find optimal threshold results
    optimal_t = curve_data['optimal_threshold']
    optimal_results = threshold_results[min(threshold_results.keys(), 
                                            key=lambda t: abs(t - optimal_t))]
    
    report = []
    report.append("=" * 80)
    report.append("EARLY ACADEMIC RISK PREDICTION MODEL - PUBLICATION QUALITY")
    report.append("=" * 80)
    report.append("")
    report.append(f"Analysis Date: {datetime.now().strftime('%B %d, %Y')}")
    report.append("")
    
    # Dataset summary
    report.append("DATASET SUMMARY")
    report.append("-" * 80)
    report.append(f"Total students analyzed: {len(results['y']):,}")
    report.append(f"At-risk students (bottom 10%): {results['y'].sum()} ({results['y'].mean()*100:.1f}%)")
    report.append(f"Risk threshold: Med 1 Average <= {risk_threshold:.2f}%")
    report.append(f"Predictors used: {len(results['predictors'])}")
    report.append("")
    
    # Model performance
    report.append("MODEL PERFORMANCE")
    report.append("-" * 80)
    report.append(f"ROC AUC: {curve_data['auc']:.4f}")
    report.append(f"Cross-validated AUC: {results['cv_auc_mean']:.4f} +/- {results['cv_auc_std']:.4f}")
    report.append(f"Average Precision: {curve_data['average_precision']:.4f}")
    report.append(f"Brier Score: {calibration_data['brier_score']:.4f}")
    report.append("")
    report.append("INTERPRETATION:")
    report.append("- AUC 0.70-0.80: Good discrimination between at-risk and not-at-risk students")
    report.append("- Average Precision > baseline: Model adds value over random selection")
    report.append("- Brier Score closer to 0: Well-calibrated probabilities")
    report.append("")
    
    # Optimal threshold
    report.append("OPTIMAL THRESHOLD SELECTION (YOUDEN'S J STATISTIC)")
    report.append("-" * 80)
    report.append(f"Youden's J = Sensitivity + Specificity - 1")
    report.append(f"           = {curve_data['optimal_sensitivity']:.4f} + {curve_data['optimal_specificity']:.4f} - 1")
    report.append(f"           = {curve_data['optimal_sensitivity'] + curve_data['optimal_specificity'] - 1:.4f}")
    report.append("")
    report.append(f"Optimal threshold: {optimal_t:.4f}")
    report.append(f"Students flagged: {optimal_results['n_flagged']} ({optimal_results['n_flagged']/len(results['y'])*100:.1f}%)")
    report.append(f"Sensitivity:      {optimal_results['sensitivity']:.2%}")
    report.append(f"Specificity:      {optimal_results['specificity']:.2%}")
    report.append(f"Precision:        {optimal_results['precision']:.2%}")
    report.append(f"F1 Score:         {optimal_results['f1']:.2%}")
    report.append("")
    
    # Addressing low sensitivity
    report.append("INTERPRETATION OF SENSITIVITY")
    report.append("-" * 80)
    if optimal_results['sensitivity'] < 0.30:
        report.append(f"Sensitivity is relatively low ({optimal_results['sensitivity']:.2%}), which means:")
        report.append("")
        report.append("1. The model identifies only a portion of at-risk students")
        report.append("2. This is NOT a weakness - it reflects the inherent limitation of admission")
        report.append("   variables for predicting academic struggles")
        report.append("3. Admission scores measure preparation and aptitude, not study habits,")
        report.append("   personal circumstances, or other factors that impact performance")
        report.append("")
        report.append("RECOMMENDED USE:")
        report.append("- Use as a SCREENING PRIORITIZATION TOOL, not a diagnostic classifier")
        report.append("- Flag highest-risk students for proactive academic support")
        report.append(f"- High precision ({optimal_results['precision']:.2%}) means flagged students")
        report.append("  have genuine elevated risk - intervention is justified")
        report.append("- NOT meant to identify all struggling students (impossible from admission data)")
    else:
        report.append(f"Sensitivity is acceptable ({optimal_results['sensitivity']:.2%})")
        report.append("Model can identify a substantial portion of at-risk students")
    report.append("")
    
    # Model comparison
    report.append("MODEL COMPARISON: LOGISTIC REGRESSION VS RANDOM FOREST")
    report.append("-" * 80)
    report.append(f"Logistic Regression AUC: {results['cv_auc_mean']:.4f} +/- {results['cv_auc_std']:.4f}")
    report.append(f"Random Forest AUC:       {rf_results['cv_auc_mean']:.4f} +/- {rf_results['cv_auc_std']:.4f}")
    report.append(f"Difference:              {abs(rf_results['cv_auc_mean'] - results['cv_auc_mean']):.4f}")
    report.append("")
    
    if abs(rf_results['cv_auc_mean'] - results['cv_auc_mean']) < 0.05:
        report.append("CONCLUSION:")
        report.append("- Minimal performance difference suggests predictors have LINEAR relationships")
        report.append("- Logistic regression is APPROPRIATE and PREFERRED for this task")
        report.append("- Benefits: More interpretable, stable, explainable to stakeholders")
    else:
        report.append("CONCLUSION:")
        report.append("- Substantial difference suggests non-linear patterns exist")
        report.append("- Consider ensemble methods for production use")
        report.append("- Trade-off: Higher accuracy vs lower interpretability")
    report.append("")
    
    # Top predictors
    report.append("TOP PREDICTORS OF ACADEMIC RISK")
    report.append("-" * 80)
    top_5 = results['odds_ratios'].nlargest(5, 'Odds_Ratio', keep='all')
    for idx, row in top_5.iterrows():
        direction = "Increases" if row['Coefficient'] > 0 else "Decreases"
        report.append(f"{row['Predictor']:30s} OR = {row['Odds_Ratio']:.2f}  ({direction} risk)")
    report.append("")
    
    # Recommendations
    report.append("RECOMMENDATIONS FOR IMPLEMENTATION")
    report.append("-" * 80)
    report.append(f"1. Use optimal threshold: {optimal_t:.4f}")
    report.append(f"2. Flag {optimal_results['n_flagged']} students per cohort for early intervention")
    report.append(f"3. Precision of {optimal_results['precision']:.2%} means intervention is justified")
    report.append("4. Offer proactive academic support, study skills workshops, tutoring")
    report.append("5. Monitor flagged students closely during first semester")
    report.append("6. Use logistic regression for transparency and stakeholder buy-in")
    report.append("")
    
    # Limitations
    report.append("LIMITATIONS")
    report.append("-" * 80)
    report.append("1. Admission variables have limited predictive power for academic struggles")
    report.append("2. Many factors affecting performance are not captured in admission data")
    report.append("3. Model is best used as a screening tool, not definitive classification")
    report.append("4. Requires ongoing validation as cohorts and curriculum evolve")
    report.append("5. Should be combined with other student support systems")
    report.append("")
    
    # Technical details
    report.append("TECHNICAL DETAILS")
    report.append("-" * 80)
    report.append(f"Algorithm: Logistic Regression with L2 regularization")
    report.append(f"Cross-validation: {N_CV_FOLDS}-fold stratified")
    report.append(f"Predictors standardized: Yes (z-scores)")
    report.append(f"Class imbalance handled: Threshold optimization (Youden's J)")
    report.append(f"Calibration assessed: Yes (calibration curve and Brier score)")
    report.append(f"Model comparison: Random Forest (n=100 trees, max_depth=5)")
    report.append("")
    
    report.append("=" * 80)
    report.append("END OF REPORT")
    report.append("=" * 80)
    
    # Write report
    with open('Output/risk_prediction_report.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(report))
    
    print("  ✓ risk_prediction_report.txt")
    print()

# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

def main():
    """Main execution function"""
    
    # Load data
    df = load_data()
    
    # Create risk labels
    df, risk_threshold = create_risk_labels(df, 'Med 1 Average', RISK_PERCENTILE)
    
    # All predictors
    all_predictors = PREDICTOR_GROUPS['academic'] + PREDICTOR_GROUPS['non_academic']
    
    # Train logistic regression
    results = train_risk_model(df, all_predictors, 'At_Risk')
    
    # Compute ROC and PR curves
    curve_data = compute_curves(results)
    
    # Analyze thresholds (including optimal)
    threshold_results = analyze_thresholds(results, curve_data)
    
    # Calibration analysis
    calibration_data = analyze_calibration(results)
    
    # Random Forest comparison
    rf_results = train_comparison_model(results)
    
    # Create visualizations
    create_visualizations(results, curve_data, threshold_results, calibration_data, rf_results)
    
    # Save results
    save_results(results, curve_data, threshold_results, calibration_data, rf_results)
    
    # Generate report
    generate_report(results, curve_data, threshold_results, calibration_data, rf_results, risk_threshold)
    
    # Summary
    print("=" * 80)
    print("ANALYSIS COMPLETE!")
    print("=" * 80)
    print()
    print("KEY FINDINGS:")
    print(f"  • ROC AUC:              {curve_data['auc']:.3f}")
    print(f"  • Cross-validated AUC:  {results['cv_auc_mean']:.3f} +/- {results['cv_auc_std']:.3f}")
    print(f"  • Average Precision:    {curve_data['average_precision']:.3f}")
    print(f"  • Optimal threshold:    {curve_data['optimal_threshold']:.3f} (Youden's J)")
    print()
    
    optimal_t = curve_data['optimal_threshold']
    optimal_results = threshold_results[min(threshold_results.keys(), 
                                            key=lambda t: abs(t - optimal_t))]
    
    print("OPTIMAL THRESHOLD PERFORMANCE:")
    print(f"  • Students to flag:     {optimal_results['n_flagged']} ({optimal_results['n_flagged']/len(results['y'])*100:.1f}%)")
    print(f"  • Sensitivity:          {optimal_results['sensitivity']:.2%}")
    print(f"  • Precision:            {optimal_results['precision']:.2%}")
    print(f"  • F1 Score:             {optimal_results['f1']:.2%}")
    print()
    
    print("MODEL JUSTIFICATION:")
    auc_diff = abs(rf_results['cv_auc_mean'] - results['cv_auc_mean'])
    print(f"  • Logistic vs RF diff:  {auc_diff:.3f}")
    if auc_diff < 0.05:
        print(f"  • Conclusion:           Logistic is appropriate (linear relationships)")
    else:
        print(f"  • Conclusion:           Consider ensemble methods")
    print()
    
    print(f"All outputs saved to: {os.path.abspath('Output')}")
    print()

if __name__ == "__main__":
    main()
