"""
Early Academic Risk Prediction Model
================================================================
Predicts students at risk of poor Med 1 performance based on admission variables.

This analysis uses logistic regression to identify students who may need
early academic support based on their admission profile.

Risk Definition: Bottom 10% of Med 1 Average performers

Outputs:
- ROC curve and AUC score
- Confusion matrices at multiple thresholds
- Odds ratios for admission variables
- Risk probabilities for each student
- Recommended intervention threshold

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
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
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
# Note: Will also use optimal threshold from Youden's J statistic
RISK_THRESHOLDS = [0.10, 0.20, 0.30]  # Test multiple intervention thresholds
N_CV_FOLDS = 5  # Cross-validation folds

# Admission variables to use as predictors
PREDICTOR_GROUPS = {
    'academic': ['GPA', 'Dal GPA (15)', 'MCAT', 'Dal MCAT (10)'],
    'non_academic': ['MMI (40)', 'CASPer', 'Supplemental (20)', 
                     'Short Answer/Essay (10)', 'Discretion (5)'],
    'composite': ['Total Supp/SA/Disc (35)', 'Total Dal Score (100)']
}

# ==============================================================================
# LOAD DATA
# ==============================================================================

def load_data():
    """Load all class data and combine"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_data_dir = os.path.join(script_dir, "..", "..", "Data", "Main Data")
    
    all_data = []
    
    print("=" * 80)
    print("EARLY ACADEMIC RISK PREDICTION MODEL")
    print("=" * 80)
    print()
    print("1. Loading data...")
    
    for filename in os.listdir(main_data_dir):
        if filename.startswith("Class of ") and filename.endswith(".csv"):
            year = int(filename.split("Class of ")[1].split("_")[0])
            file_path = os.path.join(main_data_dir, filename)
            
            try:
                df = pd.read_csv(file_path)
                df['Year'] = year
                all_data.append(df)
                print(f"  ✓ Loaded Class of {year}: {len(df)} records")
            except Exception as e:
                print(f"  ⚠ Error loading {year}: {str(e)}")
    
    combined_df = pd.concat(all_data, ignore_index=True)
    print(f"\n✓ Total records: {len(combined_df)} from {len(all_data)} cohorts")
    print()
    
    return combined_df

# ==============================================================================
# CREATE RISK LABELS
# ==============================================================================

def create_risk_labels(df, outcome='Med 1 Average', percentile=0.10):
    """
    Create binary risk labels based on performance percentile
    
    Parameters:
    -----------
    df : DataFrame
        Student data
    outcome : str
        Outcome variable name
    percentile : float
        Percentile cutoff (0.10 = bottom 10%)
    
    Returns:
    --------
    DataFrame with risk labels added
    """
    print(f"2. Creating risk labels (bottom {percentile*100:.0f}% performers)...")
    
    # Calculate risk threshold
    threshold = df[outcome].quantile(percentile)
    
    # Create binary risk label
    df['At_Risk'] = (df[outcome] < threshold).astype(int)
    
    # Statistics
    n_total = df[outcome].notna().sum()
    n_at_risk = df['At_Risk'].sum()
    pct_at_risk = 100 * n_at_risk / n_total
    mean_at_risk = df[df['At_Risk'] == 1][outcome].mean()
    mean_not_at_risk = df[df['At_Risk'] == 0][outcome].mean()
    
    print(f"  ✓ Risk threshold: {outcome} < {threshold:.2f}%")
    print(f"  ✓ At-risk students: {n_at_risk}/{n_total} ({pct_at_risk:.1f}%)")
    print(f"  ✓ Mean performance (at-risk): {mean_at_risk:.2f}%")
    print(f"  ✓ Mean performance (not at-risk): {mean_not_at_risk:.2f}%")
    print()
    
    return df, threshold

# ==============================================================================
# TRAIN LOGISTIC REGRESSION MODEL
# ==============================================================================

def train_risk_model(df, predictors, outcome='At_Risk'):
    """
    Train logistic regression model to predict academic risk
    
    Parameters:
    -----------
    df : DataFrame
        Student data
    predictors : list
        List of predictor variable names
    outcome : str
        Binary outcome variable name
    
    Returns:
    --------
    dict with model, predictions, and metrics
    """
    print("3. Training logistic regression model...")
    
    # Get available predictors
    available_predictors = [p for p in predictors if p in df.columns]
    
    # Get complete cases
    cols = available_predictors + [outcome]
    data = df[cols].dropna()
    
    print(f"  ✓ Predictors: {len(available_predictors)}")
    print(f"  ✓ Sample size: {len(data)} students")
    
    # Separate features and target
    X = data[available_predictors]
    y = data[outcome]
    
    # Standardize features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled_df = pd.DataFrame(X_scaled, columns=available_predictors)
    
    # Train logistic regression
    model = LogisticRegression(random_state=42, max_iter=1000)
    model.fit(X_scaled_df, y)
    
    # Predictions
    y_pred_proba = model.predict_proba(X_scaled_df)[:, 1]  # Probability of being at risk
    y_pred_class = model.predict(X_scaled_df)
    
    # Calculate odds ratios
    # OR = exp(coefficient) for standardized predictors
    odds_ratios = pd.DataFrame({
        'Predictor': available_predictors,
        'Coefficient': model.coef_[0],
        'Odds_Ratio': np.exp(model.coef_[0]),
        'Log_Odds': model.coef_[0]
    })Detailed cross-validation with fold-by-fold results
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
        'cv_ap_std': np.std(cv_aps
        'cv_auc': cv_scores.mean(),
        'cv_auc_std': cv_scores.std(),
        'data_indices': data.index
    }

# ==============================================================================
# COMPUTE ROC CURVE AND AUC
# ==============================================================================

def compute_roc_auc(results):
    """
    Compute ROC curve and AUC score
    
    Parameters:
    -----------
    results : dict
        Model results from train_risk_model()
    
    Returns:
    # Calculate Precision-Recall curve
    precision, recall, pr_thresholds = precision_recall_curve(results['y'], results['probabilities'])
    average_precision = average_precision_score(results['y'], results['probabilities'])
    
    print(f"  ✓ Average Precision (AP): {average_precision:.4f}")
    print()
    
    return {
        'fpr': fpr,
        'tpr': tpr,
        'thresholds': thresholds,
  THRESHOLD JUSTIFICATION (YOUDEN'S J)
# ==============================================================================

def justify_optimal_threshold(roc_data):
    """
    Explain optimal threshold selection using Youden's J statistic
    
    Parameters:
    -----------
    roc_data : dict
        ROC curve data including optimal threshold
    
    Returns:
    --------
    dict with justification details
    """
    print("5. Justifying optimal threshold selection...")
    print()
    print("  Youden's J Statistic:")
    print(f"  J = Sensitivity + Specificity - 1")
    print(f"  J = {roc_data['optimal_sensitivity']:.4f} + {roc_data['optimal_specificity']:.4f} - 1")
    print(f"  J = {roc_data['optimal_sensitivity'] + roc_data['optimal_specificity'] - 1:.4f}")
    print()
    print(f"  ✓ Optimal threshold: {roc_data['optimal_threshold']:.4f}")
    print(f"  ✓ Maximizes balance between sensitivity and specificity")
    print()
    
    return {
        'j_statistic': roc_data['optimal_sensitivity'] + roc_data['optimal_specificity'] - 1,
        'threshold': roc_data['optimal_threshold'],
        'sensitivity': roc_data['optimal_sensitivity'],
        'specificity': roc_data['optimal_specificity']
    }
    roc_data : dict
        ROC data including optimal threshold
    thresholds : list
        Risk probability thresholds to test
    
    Returns:
    --------
    dict with metrics for each threshold
    """
    print("6. Analyzing multiple intervention thresholds...")
    print()
    
    # Add optimal threshold to analysis
    optimal_threshold = roc_data['optimal_threshold']
    all_thresholds = sorted(list(set(thresholds + [optimal_threshold])))
    print(f"  Testing thresholds: {[f'{t:.2%}' for t in all_thresholds]}")
    print(f"  (Includes optimal threshold from Youden's J: {optimal_threshold:.4f})")
        'pr_thresholds': pr_thresholds,
        'average_precision': average_precision
    # Calculate AUC
    auc = roc_auc_score(results['y'], results['probabilities'])
    
    # Find optimal threshold (Youden's J statistic)
    j_scores = tpr - fpr
    optimal_idx = np.argmax(j_scores)
    optimal_threshold = thresholds[optimal_idx]
    
    print(f"  ✓ AUC: {auc:.4f}")
    print(f"  ✓ Optimal threshold (Youden): {optimal_threshold:.4f}")
    print(f"  ✓ Sensitivity at optimal: {tpr[optimal_idx]:.4f}")
    print(f"  ✓ Specificity at optimal: {1 - fpr[optimal_idx]:.4f}")
    print()
    
    return {
        'fpr': fpr,
        'tpr': tpr,
        'thresholds': thresholds,
        'auc': auc,
        'optimal_threshold': optimal_threshold,
        'optimal_sensitivity': tpr[optimal_idx],
        'optimal_specificity': 1 - fpr[optimal_idx]
    }

# ==============================================================================
# CONFUSION MATRICES AT MULTIPLE THRESHOLDS
# ==============================================================================

def analyze_thresholds(results, thresholds=[0.30, 0.40, 0.50]):
    """
    Compute confusion matrix and metrics at multiple thresholds
    
    Parameters:
    -----------
    results : dict
        Model results
    thresholds : list
        Risk probability thresholds to test
    
    Returns:all_
    --------
    dict with metrics for each threshold
    """
    print("5. Analyzing multiple intervention thresholds...")
    print()
    
    threshold_results = {}
    
    for threshold in thresholds:
        # Make predictions at this threshold
        y_pred = (results['probabilities'] >= threshold).astype(int)
        
        # Confusion matrix
        cm = confusion_matrix(results['y'], y_pred)
        tn, fp, fn, tp = cm.ravel()
        
        # Calculate metrics
        accuracy = accuracy_score(results['y'], y_pred)
        precision = precision_score(results['y'], y_pred, zero_division=0)
        recall = recall_score(results['y'], y_pred)  # Same as sensitivity
        f1 = f1_score(results['y'], y_pred)
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
        
        # Positive and negative predictive values
        ppv = tp / (tp + fp) if (tp + fp) > 0 else 0  # Precision
        npv = tn / (tn + fn) if (tn + fn) > 0 else 0
        
        # Number of students flagged for intervention
        n_flagged = (y_pred == 1).sum()
        n_true_at_risk = (results['y'] == 1).sum()
        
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
            'is_optimal': np.isclose(threshold, optimal_threshold, atol=0.001)
        }
        
        optimal_marker = " (OPTIMAL - Youden's J)" if np.isclose(threshold, optimal_threshold, atol=0.001) else ""
        print(f"  Threshold: {threshold:.4f} risk{optimal_marker}")
        print(f"  {'─' * 60}")
        print(f"  Students flagged for intervention: {n_flagged} / {len(results['y'])}")
        print(f"  True positives (correctly identified): {tp} / {n_true_at_risk}")
        print(f"  False positives (flagged but not at risk): {fp}")
        print(f"  False negatives (missed at-risk students): {fn}")
        print(f"  ")
        print(f"  Accuracy:    {accuracy:.3f}")
        print(f"  Sensitivity: {recall:.3f}  (% of at-risk students identified)")
        print(f"  Specificity: {specificity:.3f}  (% of not-at-risk correctly classified)")
        print(f"  Precision:   {precision:.3f}  (% of flagged who are truly at-risk)")
        print(f"  F1 Score:    {f1:.3f}")
        print(f"  PPV:         {ppv:.3f}  (same as precision)")
        print(f"  NPV:         {npv:.3f}  (% of not-flagged who are truly not at risk)")
        print()
    
    return threshold_results
CALIBRATION ANALYSIS
# ==============================================================================

def analyze_calibration(results):
    """
    Analyze probability calibration
    
    Parameters:
    -----------
    results : dict
        Model results
    
    Returns:
    --------
    dict with calibration data
    """
    print("7. Analyzing probability calibration...")
    
    # Calculate calibration curve
    fraction_of_positives, mean_predicted_value = calibration_curve(
        results['y'], results['probabilities'], n_bins=10, strategy='quantile'
    )
    
    # Calculate Brier score (measure of calibration)
    brier_score = np.mean((results['probabilities'] - results['y'])**2)
    
    print(f"  ✓ Brier Score: {brier_score:.4f} (lower is better, 0 = perfect)")
    print(f"  ✓ Generated calibration curve with 10 bins")
    print()
    
    return {
        'fraction_of_positives': fraction_of_positives,
        'mean_predicted_value': mean_predicted_value,
        'brier_score': brier_score
    }

# ==============================================================================
# COMPARISON MODEL (Random Forest)
# ==============================================================================

def train_comparison_model(results):
    """
    Train Random Forest for comparison
    
    Parameters:
    -----------
    results : dict
        Logistic regression results
    
    Returns:
    --------
    dict with RF results
    """
    print("8. Training comparison model (Random Forest)...")
    
    # Train Random Forest
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=5)
    rf_model.fit(results['X'], results['y'])
    
    # Predictions
    rf_proba = rf_model.predict_proba(results['X'])[:, 1]
    
    # Metrics
    rf_auc = roc_auc_score(results['y'], rf_proba)
    rf_ap = average_precision_score(results['y'], rf_proba)
    
    # Cross-validation
    cv = StratifiedKFold(n_splits=N_CV_FOLDS, shuffle=True, random_state=42)
    rf_cv_aucs = []
    
    for train_idx, val_idx in cv.split(results['X'], results['y']):
        fold_rf = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=5)
        fold_rf.fit(results['X'].iloc[train_idx], results['y'].iloc[train_idx])
        fold_proba = fold_rf.predict_proba(results['X'].iloc[val_idx])[:, 1]
        fold_auc = roc_auc_score(results['y'].iloc[val_idx], fold_proba)
        rf_cv_aucs.append(fold_auc)
    
    # Feature importance
    feature_importance = pd.DataFrame({
        'Predictor': results['predictors'],
        'Importance': rf_model.feature_importances_
    }).sort_values('Importance', ascending=False)
    
    print(f"  ✓ Random Forest AUC: {rf_auc:.4f}")
    print(f"  ✓ Cross-validated AUC: {np.mean(rf_cv_aucs):.4f} ± {np.std(rf_cv_aucs):.4f}")
    print(f"  ✓ Difference from Logistic: {rf_auc - results['cv_auc_mean']:.4f}")
    
    if abs(rf_auc - results['cv_auc_mean']) < 0.05:
        print(f"  ✓ Minimal improvement suggests linear relationships (logistic is appropriate)")
    else:
        print(f"  ⚠ Substantial difference suggests non-linear patterns")
    
    print()
    
    return {
        'model': rf_model,
        'probabilities': rf_proba,
        'auc': rf_auc,
        'ap': rf_ap,
        'cv_aucs': rf_cv_aucs,
        'cv_auc_mean': np.mean(rf_cv_aucs),
        'cv_auc_std': np.std(rf_cv_aucs),
        'feature_importance': feature_importance
    }

# ==============================================================================
# 
# ==============================================================================
# VISUALIZATIONS
# ==============================================================================

def plot_roc_curve(roc_data, output_dir):
    """Create ROC curve visualization"""
    plt.figure(figsize=(10, 8))
    
    plt.plot(roc_data['fpr'], roc_data['tpr'], 
             linewidth=2, label=f'ROC Curve (AUC = {roc_data["auc"]:.3f})')
    plt.plot([0, 1], [0, 1], 'k--', linewidth=1, label='Random Classifier')
    
    # Mark optimal threshold
    optimal_idx = np.argmin(np.abs(roc_data['thresholds'] - roc_data['optimal_threshold']))
    plt.plot(roc_data['fpr'][optimal_idx], roc_data['tpr'][optimal_idx], 
             'ro', markersize=10, label=f'Optimal Threshold = {roc_data["optimal_threshold"]:.3f}')
    
    plt.xlabel('False Positive Rate (1 - Specificity)', fontsize=12)
    plt.ylabel('True Positive Rate (Sensitivity)', fontsize=12)
    plt.title('ROC Curve: Early Academic Risk Prediction', fontsize=14, fontweight='bold')
    plt.legend(loc='lower right', fontsize=11)
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, 'roc_curve.png')
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: roc_curve.png")

def plot_confusion_matrices(threshold_results, output_dir):
    """Create confusion matrix visualizations for all thresholds"""
    n_thresholds = len(threshold_results)
    fig, axes = plt.subplots(1, n_thresholds, figsize=(6*n_thresholds, 5))
    
    if n_thresholds == 1:
        axes = [axes]
    
    for idx, (threshold, results) in enumerate(threshold_results.items()):
        cm = results['confusion_matrix']
        
        # Create heatmap
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                    xticklabels=['Not At Risk', 'At Risk'],
                    yticklabels=['Not At Risk', 'At Risk'],
                    ax=axes[idx], cbar=False)
        
        axes[idx].set_title(f'Threshold: {threshold:.0%}\n' + 
                           f'Sensitivity: {results["sensitivity"]:.2f} | ' +
                           f'Specificity: {results["specificity"]:.2f}',
                           fontsize=12, fontweight='bold')
        axes[idx].set_ylabel('True Label', fontsize=11)
        axes[idx].set_xlabel('Predicted Label', fontsize=11)
    
    plt.suptitle('Confusion Matrices at Different Intervention Thresholds', 
                 fontsize=14, fontweight='bold', y=1.02)
    plt.tight_layout()
    
    filepath = os.path.join(output_dir, 'confusion_matrices.png')
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: confusion_matrices.png")

def plot_odds_ratios(odds_ratios, output_dir):
    """Create odds ratio visualization"""
    plt.figure(figsize=(10, 8))
    
    # Sort by odds ratio
    odds_ratios_sorted = odds_ratios.sort_values('Odds_Ratio')
    
    # Create horizontal bar chart
    colors = ['red' if or_val < 1 else 'green' for or_val in odds_ratios_sorted['Odds_Ratio']]
    
    plt.barh(range(len(odds_ratios_sorted)), odds_ratios_sorted['Odds_Ratio'], color=colors, alpha=0.7)
    plt.yticks(range(len(odds_ratios_sorted)), odds_ratios_sorted['Predictor'])
    plt.axvline(x=1, color='black', linestyle='--', linewidth=1, label='No Effect (OR = 1)')
    
    plt.xlabel('Odds Ratio', fontsize=12)
    plt.title('Admission Variables: Effect on Academic Risk\n(Odds Ratios for Standardized Predictors)', 
              fontsize=14, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3, axis='x')
    
    # Add value labels
    for i, (or_val, coef) in enumerate(zip(odds_ratios_sorted['Odds_Ratio'], 
                                             odds_ratios_sorted['Coefficient'])):
        plt.text(or_val, i, f' OR={or_val:.2f} (β={coef:.2f})', 
                va='center', fontsize=9)
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, 'odds_ratios.png')
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: odds_ratios.png")

def plot_threshold_comparison(threshold_results, output_dir):
    """Create threshold comparison visualization"""
    thresholds = list(threshold_results.keys())
    metrics = ['sensitivity', 'specificity', 'precision', 'f1']
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    x = np.arange(len(thresholds))
    width = 0.2
    
    for i, metric in enumerate(metrics):
        values = [threshold_results[t][metric] for t in thresholds]
        ax.bar(x + i*width, values, width, label=metric.capitalize())
    
    ax.set_xlabel('Risk Threshold', fontsize=12)
    ax.set_ylabel('Score', fontsize=12)
    ax.set_title('Performance Metrics Across Intervention Thresholds', 
                 fontsize=14, fontweight='bold')
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels([f'{t:.0%}' for t in thresholds])
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_ylim([0, 1])
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, 'threshold_comparison.png')
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: threshold_comparison.png")

# ==============================================================================
# SAVE RESULTS
# ==============================================================================

def save_results(df, results, roc_data, threshold_results, risk_threshold, output_dir):
    """Save all results to files"""
    
    print("6. Saving results...")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Save odds ratios
    odds_file = os.path.join(output_dir, 'odds_ratios.csv')
    results['odds_ratios'].to_csv(odds_file, index=False)
    print(f"  ✓ Saved: odds_ratios.csv")
    
    # 2. Save threshold comparison
    threshold_df = pd.DataFrame([
        {
            'Threshold': threshold,
            'Students_Flagged': res['n_flagged'],
            'True_At_Risk': res['n_true_at_risk'],
            'True_Positives': res['tp'],
            'False_Positives': res['fp'],
            'False_Negatives': res['fn'],
            'True_Negatives': res['tn'],
            'Accuracy': res['accuracy'],
            'Sensitivity': res['sensitivity'],
            'Specificity': res['specificity'],
            'Precision': res['precision'],
            'F1_Score': res['f1'],
            'PPV': res['ppv'],
            'NPV': res['npv']
        }
        for threshold, res in threshold_results.items()
    ])
    threshold_file = os.path.join(output_dir, 'threshold_analysis.csv')
    threshold_df.to_csv(threshold_file, index=False)
    print(f"  ✓ Saved: threshold_analysis.csv")
    
    # 3. Save model performance
    model_perf = pd.DataFrame([{
        'AUC': roc_data['auc'],
        'CV_AUC_Mean': results['cv_auc'],
        'CV_AUC_Std': results['cv_auc_std'],
        'Optimal_Threshold': roc_data['optimal_threshold'],
        'Optimal_Sensitivity': roc_data['optimal_sensitivity'],
        'Optimal_Specificity': roc_data['optimal_specificity'],
        'N_Predictors': len(results['predictors']),
        'N_Students': len(results['y']),
        'N_At_Risk': results['y'].sum(),
        'Risk_Definition': f'Bottom {RISK_PERCENTILE*100:.0f}%',
        'Risk_Threshold': risk_threshold
    }])
    perf_file = os.path.join(output_dir, 'model_performance.csv')
    model_perf.to_csv(perf_file, index=False)
    print(f"  ✓ Saved: model_performance.csv")
    
    # 4. Save student risk probabilities
    risk_df = pd.DataFrame({
        'Student_Index': results['data_indices'],
        'Risk_Probability': results['probabilities'],
        'At_Risk_Label': results['y'].values,
        'Risk_Category': pd.cut(results['probabilities'], 
                                bins=[0, 0.30, 0.50, 0.70, 1.0],
                                labels=['Low Risk', 'Moderate Risk', 'High Risk', 'Very High Risk'])
    })
    risk_file = os.path.join(output_dir, 'student_risk_probabilities.csv')
    risk_df.to_csv(risk_file, index=False)
    print(f"  ✓ Saved: student_risk_probabilities.csv")
    
    # 5. Create visualizations
    plot_roc_curve(roc_data, output_dir)
    plot_confusion_matrices(threshold_results, output_dir)
    plot_odds_ratios(results['odds_ratios'], output_dir)
    plot_threshold_comparison(threshold_results, output_dir)
    
    print()

# ==============================================================================
# GENERATE REPORT
# ==============================================================================

def generate_report(results, roc_data, threshold_results, risk_threshold, output_dir):
    """Generate comprehensive text report"""
    
    report_lines = []
    
    report_lines.append("=" * 80)
    report_lines.append("EARLY ACADEMIC RISK PREDICTION MODEL - REPORT")
    report_lines.append("=" * 80)
    report_lines.append("")
    report_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("")
    
    # Model Overview
    report_lines.append("MODEL OVERVIEW")
    report_lines.append("-" * 80)
    report_lines.append(f"Risk Definition: Students in bottom {RISK_PERCENTILE*100:.0f}% of Med 1 Average")
    report_lines.append(f"Risk Threshold: Med 1 Average < {risk_threshold:.2f}%")
    report_lines.append(f"Total Students: {len(results['y'])}")
    report_lines.append(f"At-Risk Students: {results['y'].sum()} ({100*results['y'].sum()/len(results['y']):.1f}%)")
    report_lines.append(f"Predictors Used: {len(results['predictors'])}")
    report_lines.append("")
    
    # Model Performance
    report_lines.append("MODEL PERFORMANCE")
    report_lines.append("-" * 80)
    report_lines.append(f"AUC (Area Under ROC Curve): {roc_data['auc']:.4f}")
    report_lines.append(f"Cross-Validated AUC: {results['cv_auc']:.4f} ± {results['cv_auc_std']:.4f}")
    report_lines.append(f"")
    report_lines.append("Interpretation:")
    if roc_data['auc'] >= 0.90:
        interp = "Excellent discrimination"
    elif roc_data['auc'] >= 0.80:
        interp = "Good discrimination"
    elif roc_data['auc'] >= 0.70:
        interp = "Acceptable discrimination"
    else:
        interp = "Poor discrimination"
    report_lines.append(f"  AUC = {roc_data['auc']:.3f}: {interp}")
    report_lines.append("")
    
    # Optimal Threshold
    report_lines.append("OPTIMAL THRESHOLD (Youden's J Statistic)")
    report_lines.append("-" * 80)
    report_lines.append(f"Optimal Probability Threshold: {roc_data['optimal_threshold']:.3f}")
    report_lines.append(f"Sensitivity at Optimal: {roc_data['optimal_sensitivity']:.3f}")
    report_lines.append(f"Specificity at Optimal: {roc_data['optimal_specificity']:.3f}")
    report_lines.append("")
    
    # Odds Ratios
    report_lines.append("ADMISSION VARIABLES - ODDS RATIOS")
    report_lines.append("-" * 80)
    report_lines.append("Note: Odds ratios for standardized predictors (mean=0, SD=1)")
    report_lines.append("OR > 1: Increases risk | OR < 1: Decreases risk")
    report_lines.append("")
    
    for _, row in results['odds_ratios'].iterrows():
        direction = "Increases risk" if row['Odds_Ratio'] > 1 else "Decreases risk"
        report_lines.append(f"  {row['Predictor']:30s} OR = {row['Odds_Ratio']:6.3f}  {direction}")
    report_lines.append("")
    
    # Threshold Analysis
    report_lines.append("INTERVENTION THRESHOLD ANALYSIS")
    report_lines.append("-" * 80)
    report_lines.append("Comparing different risk probability thresholds for flagging students:")
    report_lines.append("")
    
    for threshold, res in threshold_results.items():
        report_lines.append(f"  THRESHOLD: {threshold:.0%} Risk Probability")
        report_lines.append(f"  {'─' * 76}")
        report_lines.append(f"  Students Flagged: {res['n_flagged']} ({100*res['n_flagged']/len(results['y']):.1f}% of cohort)")
        report_lines.append(f"  True At-Risk Identified: {res['tp']} / {res['n_true_at_risk']} ({100*res['sensitivity']:.1f}%)")
        report_lines.append(f"  False Positives: {res['fp']}")
        report_lines.append(f"  False Negatives (Missed): {res['fn']}")
        report_lines.append(f"")
        report_lines.append(f"  Sensitivity (Recall):    {res['sensitivity']:.3f}")
        report_lines.append(f"  Specificity:             {res['specificity']:.3f}")
        report_lines.append(f"  Precision (PPV):         {res['precision']:.3f}")
        report_lines.append(f"  NPV:                     {res['npv']:.3f}")
        report_lines.append(f"  F1 Score:                {res['f1']:.3f}")
        report_lines.append("")
    
    # Recommendations
    report_lines.append("RECOMMENDATIONS")
    report_lines.append("-" * 80)
    
    # Find best threshold by F1 score
    best_threshold = max(threshold_results.items(), key=lambda x: x[1]['f1'])[0]
    best_res = threshold_results[best_threshold]
    
    report_lines.append(f"Recommended Intervention Threshold: {best_threshold:.0%}")
    report_lines.append("")
    report_lines.append("Rationale:")
    report_lines.append(f"  - Highest F1 score ({best_res['f1']:.3f}) = best balance of precision and recall")
    report_lines.append(f"  - Identifies {100*best_res['sensitivity']:.1f}% of at-risk students")
    report_lines.append(f"  - {100*best_res['precision']:.1f}% of flagged students are truly at-risk")
    report_lines.append(f"  - Flags {best_res['n_flagged']} students ({100*best_res['n_flagged']/len(results['y']):.1f}% of cohort)")
    report_lines.append("")
    report_lines.append("Alternative Strategies:")
    report_lines.append(f"  - For HIGH SENSITIVITY (catch more at-risk): Use 30% threshold")
    report_lines.append(f"  - For BALANCED approach: Use 40% threshold (recommended)")
    report_lines.append(f"  - For HIGH PRECISION (fewer false positives): Use 50% threshold")
    report_lines.append("")
    
    # Implementation
    report_lines.append("IMPLEMENTATION GUIDE")
    report_lines.append("-" * 80)
    report_lines.append("1. After admission decisions, calculate risk probability for each student")
    report_lines.append(f"2. Flag students with risk probability ≥ {best_threshold:.0%}")
    report_lines.append("3. Proactively reach out before or during first semester")
    report_lines.append("4. Offer:")
    report_lines.append("   - Academic advising")
    report_lines.append("   - Study skills workshops")
    report_lines.append("   - Peer tutoring")
    report_lines.append("   - Mental health resources")
    report_lines.append("   - Regular check-ins")
    report_lines.append("5. Monitor performance and adjust support as needed")
    report_lines.append("")
    
    # Files Generated
    report_lines.append("OUTPUT FILES")
    report_lines.append("-" * 80)
    report_lines.append("CSV Files:")
    report_lines.append("  - odds_ratios.csv: Effect of each admission variable on risk")
    report_lines.append("  - threshold_analysis.csv: Performance metrics at each threshold")
    report_lines.append("  - model_performance.csv: Overall model statistics")
    report_lines.append("  - student_risk_probabilities.csv: Risk score for each student")
    report_lines.append("")
    report_lines.append("Visualizations:")
    report_lines.append("  - roc_curve.png: ROC curve with AUC")
    report_lines.append("  - confusion_matrices.png: Confusion matrices at different thresholds")
    report_lines.append("  - odds_ratios.png: Odds ratio chart")
    report_lines.append("  - threshold_comparison.png: Metrics comparison across thresholds")
    report_lines.append("")
    
    report_lines.append("=" * 80)
    report_lines.append("END OF REPORT")
    report_lines.append("=" * 80)
    
    # Save report
    report_file = os.path.join(output_dir, 'risk_prediction_report.txt')
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))
    
    print(f"  ✓ Saved: risk_prediction_report.txt")
    print()

# ==============================================================================
# MAIN EXECUTION
# ==============================================================================

def main():
    """Main execution function"""
    
    # Output directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "Output")
    
    # Load data
    df = load_data()
    
    # Create risk labels
    df, risk_threshold = create_risk_labels(df, 'Med 1 Average', RISK_PERCENTILE)
    
    # Get all predictors
    all_predictors = (PREDICTOR_GROUPS['academic'] + 
                     PREDICTOR_GROUPS['non_academic'])
    
    # Train model
    results = train_risk_model(df, all_predictors, 'At_Risk')
    
    # Compute ROC/AUC
    roc_data = compute_roc_auc(results)
    
    # Analyze thresholds
    threshold_results = analyze_thresholds(results, RISK_THRESHOLDS)
    
    # Save all results
    save_results(df, results, roc_data, threshold_results, risk_threshold, output_dir)
    
    # Generate report
    generate_report(results, roc_data, threshold_results, risk_threshold, output_dir)
    
    print("=" * 80)
    print("ANALYSIS COMPLETE!")
    print("=" * 80)
    print()
    print(f"All outputs saved to: {output_dir}")
    print()
    print("Key Findings:")
    print(f"  • AUC: {roc_data['auc']:.3f}")
    print(f"  • Best threshold: {max(threshold_results.items(), key=lambda x: x[1]['f1'])[0]:.0%}")
    print(f"  • Students to flag: {max(threshold_results.items(), key=lambda x: x[1]['f1'])[1]['n_flagged']}")
    print()

if __name__ == "__main__":
    main()
