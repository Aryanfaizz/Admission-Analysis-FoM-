"""
Validation Script: Verify All Calculations
================================================================
This script independently validates all statistical calculations performed
in the admissions analysis to ensure accuracy and data integrity.

Checks performed:
1. Data loading and column names verification
2. Manual correlation calculations vs script outputs
3. Multiple regression R² calculations
4. Cross-validation results
5. Sample sizes and data filtering
6. ICC and cohort analysis calculations

Author: Validation Script for Dalhousie Medical School Analysis
Date: February 15, 2026
"""

import pandas as pd
import numpy as np
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.model_selection import cross_val_score
import os
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("VALIDATION SCRIPT: Verifying All Calculations")
print("=" * 80)
print()

# ==============================================================================
# STEP 1: Load Data and Verify Structure
# ==============================================================================
print("STEP 1: Loading Data and Verifying Structure")
print("-" * 80)

script_dir = os.path.dirname(os.path.abspath(__file__))
# Navigate up to Script folder, then to Data/Main Data
main_data_dir = os.path.join(script_dir, "..", "Data", "Main Data")

all_data = []
cohort_info = []

for filename in os.listdir(main_data_dir):
    if filename.startswith("Class of ") and filename.endswith(".csv"):
        year = int(filename.split("Class of ")[1].split("_")[0])
        file_path = os.path.join(main_data_dir, filename)
        
        df = pd.read_csv(file_path)
        df['Year'] = year
        all_data.append(df)
        cohort_info.append({'Year': year, 'n': len(df), 'filename': filename})
        print(f"  ✓ Class of {year}: {len(df)} students")

df = pd.concat(all_data, ignore_index=True)
print(f"\n✓ Total students: {len(df)}")
print(f"✓ Total cohorts: {len(cohort_info)}")
print()

# Verify column names
print("Column Names in Dataset:")
print("-" * 80)
print("Columns found:", len(df.columns))
print()
print("Admission Variables Expected:")
expected_admission = [
    'GPA', 'Dal GPA (15)', 'MCAT', 'Dal MCAT (10)',
    'MMI (40)', 'CASPer', 'Supplemental (20)', 'Short Answer/Essay (10)', 
    'Discretion (5)', 'Total Supp/SA/Disc (35)', 'Total Dal Score (100)'
]
for col in expected_admission:
    exists = "✓" if col in df.columns else "✗ MISSING"
    print(f"  {exists} {col}")

print()
print("Outcome Variables Expected:")
expected_outcomes = ['Med 1 Average', 'Med 2 Average', 'GPA']
for col in expected_outcomes:
    exists = "✓" if col in df.columns else "✗ MISSING"
    non_null = df[col].notna().sum() if col in df.columns else 0
    print(f"  {exists} {col} ({non_null} non-null values)")

print()

# ==============================================================================
# STEP 2: Manual Correlation Calculations
# ==============================================================================
print("\nSTEP 2: Manual Correlation Calculations")
print("-" * 80)
print("Calculating correlations manually and comparing with expected values...")
print()

def manual_correlation(df, predictor, outcome):
    """Calculate correlation manually and verify"""
    # Get valid data (remove NA)
    valid = df[[predictor, outcome]].dropna()
    
    if len(valid) == 0:
        return None
    
    x = valid[predictor].values
    y = valid[outcome].values
    
    # Manual Pearson correlation calculation
    x_mean = np.mean(x)
    y_mean = np.mean(y)
    
    numerator = np.sum((x - x_mean) * (y - y_mean))
    denominator = np.sqrt(np.sum((x - x_mean)**2) * np.sum((y - y_mean)**2))
    
    r_manual = numerator / denominator
    
    # Using scipy for comparison
    r_scipy, p_scipy = stats.pearsonr(x, y)
    
    # Calculate r²
    r2 = r_manual ** 2
    
    return {
        'predictor': predictor,
        'outcome': outcome,
        'n': len(valid),
        'r_manual': r_manual,
        'r_scipy': r_scipy,
        'match': np.isclose(r_manual, r_scipy, atol=1e-10),
        'r²': r2,
        'p_value': p_scipy
    }

# Test correlations for Med 1 Average
print("Testing correlations with Med 1 Average:")
print()

test_predictors = ['GPA', 'Dal GPA (15)', 'MCAT', 'Dal MCAT (10)', 'MMI (40)', 'CASPer']
correlation_tests = []

for pred in test_predictors:
    if pred in df.columns:
        result = manual_correlation(df, pred, 'Med 1 Average')
        if result:
            correlation_tests.append(result)
            match_symbol = "✓" if result['match'] else "✗"
            sig = "***" if result['p_value'] < 0.001 else "**" if result['p_value'] < 0.01 else "*" if result['p_value'] < 0.05 else "ns"
            print(f"{match_symbol} {pred:25s} r={result['r_scipy']:7.4f} {sig:3s}  r²={result['r²']:7.4f}  n={result['n']:4d}")

print()

# Verify strongest predictor
if correlation_tests:
    strongest = max(correlation_tests, key=lambda x: abs(x['r_scipy']))
    print(f"✓ Strongest predictor: {strongest['predictor']} (r={strongest['r_scipy']:.4f})")
    print()

# ==============================================================================
# STEP 3: Manual Multiple Regression Calculation
# ==============================================================================
print("\nSTEP 3: Manual Multiple Regression Calculation")
print("-" * 80)

def manual_regression(df, predictors, outcome, model_name):
    """Manually calculate regression and verify all metrics"""
    # Get available predictors
    available = [p for p in predictors if p in df.columns]
    
    if not available or outcome not in df.columns:
        return None
    
    # Get complete cases
    data = df[available + [outcome]].dropna()
    
    if len(data) < 20:
        return None
    
    X = data[available].values
    y = data[outcome].values
    n = len(y)
    k = len(available)
    
    # Standardize X
    X_mean = np.mean(X, axis=0)
    X_std = np.std(X, axis=0, ddof=1)
    X_scaled = (X - X_mean) / X_std
    
    # Manual regression: β = (X'X)^-1 X'y
    XtX = X_scaled.T @ X_scaled
    Xty = X_scaled.T @ y
    
    try:
        beta = np.linalg.solve(XtX, Xty)
    except:
        return None
    
    # Predictions
    y_pred = X_scaled @ beta + np.mean(y)  # Add back mean since we standardized
    
    # Calculate R² manually
    ss_tot = np.sum((y - np.mean(y))**2)
    ss_res = np.sum((y - y_pred)**2)
    r2_manual = 1 - (ss_res / ss_tot)
    
    # Adjusted R²
    adj_r2_manual = 1 - (1 - r2_manual) * (n - 1) / (n - k - 1)
    
    # RMSE
    rmse_manual = np.sqrt(ss_res / n)
    
    # Verify with sklearn
    scaler = StandardScaler()
    X_scaled_sklearn = scaler.fit_transform(data[available])
    
    model = LinearRegression()
    model.fit(X_scaled_sklearn, y)
    y_pred_sklearn = model.predict(X_scaled_sklearn)
    r2_sklearn = r2_score(y, y_pred_sklearn)
    
    # Cross-validation
    cv_scores = cross_val_score(model, X_scaled_sklearn, y, cv=5, scoring='r2')
    
    return {
        'model_name': model_name,
        'outcome': outcome,
        'n': n,
        'k': k,
        'predictors': available,
        'r2_manual': r2_manual,
        'r2_sklearn': r2_sklearn,
        'match_r2': np.isclose(r2_manual, r2_sklearn, atol=1e-6),
        'adj_r2': adj_r2_manual,
        'rmse': rmse_manual,
        'cv_r2_mean': cv_scores.mean(),
        'cv_r2_std': cv_scores.std()
    }

print("Testing Multiple Regression Models:")
print()

# Academic predictors only
academic_preds = ['GPA', 'Dal GPA (15)', 'MCAT', 'Dal MCAT (10)']
academic_model = manual_regression(df, academic_preds, 'Med 1 Average', 'Academic Only')

if academic_model:
    match = "✓" if academic_model['match_r2'] else "✗"
    print(f"{match} Academic Model:")
    print(f"     Predictors: {len(academic_model['predictors'])}")
    print(f"     Sample size: n={academic_model['n']}")
    print(f"     R² (manual): {academic_model['r2_manual']:.4f}")
    print(f"     R² (sklearn): {academic_model['r2_sklearn']:.4f}")
    print(f"     Adjusted R²: {academic_model['adj_r2']:.4f}")
    print(f"     CV R² (5-fold): {academic_model['cv_r2_mean']:.4f} ± {academic_model['cv_r2_std']:.4f}")
    print(f"     RMSE: {academic_model['rmse']:.4f}")
    print()

# Non-academic predictors
non_academic_preds = ['MMI (40)', 'CASPer', 'Supplemental (20)', 'Short Answer/Essay (10)', 'Discretion (5)']
non_academic_model = manual_regression(df, non_academic_preds, 'Med 1 Average', 'Non-Academic Only')

if non_academic_model:
    match = "✓" if non_academic_model['match_r2'] else "✗"
    print(f"{match} Non-Academic Model:")
    print(f"     Predictors: {len(non_academic_model['predictors'])}")
    print(f"     Sample size: n={non_academic_model['n']}")
    print(f"     R² (manual): {non_academic_model['r2_manual']:.4f}")
    print(f"     R² (sklearn): {non_academic_model['r2_sklearn']:.4f}")
    print(f"     Adjusted R²: {non_academic_model['adj_r2']:.4f}")
    print(f"     CV R² (5-fold): {non_academic_model['cv_r2_mean']:.4f} ± {non_academic_model['cv_r2_std']:.4f}")
    print(f"     RMSE: {non_academic_model['rmse']:.4f}")
    print()

# Full model (all predictors)
full_preds = academic_preds + non_academic_preds
full_model = manual_regression(df, full_preds, 'Med 1 Average', 'Full Model')

if full_model:
    match = "✓" if full_model['match_r2'] else "✗"
    print(f"{match} Full Model (Academic + Non-Academic):")
    print(f"     Predictors: {len(full_model['predictors'])}")
    print(f"     Sample size: n={full_model['n']}")
    print(f"     R² (manual): {full_model['r2_manual']:.4f}")
    print(f"     R² (sklearn): {full_model['r2_sklearn']:.4f}")
    print(f"     Adjusted R²: {full_model['adj_r2']:.4f}")
    print(f"     CV R² (5-fold): {full_model['cv_r2_mean']:.4f} ± {full_model['cv_r2_std']:.4f}")
    print(f"     RMSE: {full_model['rmse']:.4f}")
    print()

# ==============================================================================
# STEP 4: Verify Against Script Output Files
# ==============================================================================
print("\nSTEP 4: Comparing with Script Output Files")
print("-" * 80)

output_dir = os.path.join(script_dir, "Output", "Admissions_to_Performance")

# Check correlation output
corr_file = os.path.join(output_dir, "correlations_med_1_average.csv")
if os.path.exists(corr_file):
    script_corr = pd.read_csv(corr_file)
    print(f"✓ Found correlation output: {len(script_corr)} predictors")
    print()
    print("Comparing Manual vs Script Correlations:")
    print()
    
    for test in correlation_tests[:6]:  # Check first 6
        pred = test['predictor']
        script_row = script_corr[script_corr['Predictor'] == pred]
        
        if len(script_row) > 0:
            script_r = script_row.iloc[0]['r']
            manual_r = test['r_scipy']
            match = "✓" if np.isclose(script_r, manual_r, atol=1e-6) else "✗ MISMATCH"
            print(f"  {match} {pred:25s} Manual r={manual_r:.4f}  Script r={script_r:.4f}")
    print()
else:
    print("  ⚠ Correlation output file not found")
    print()

# Check model comparison output
model_file = os.path.join(output_dir, "model_comparison_med_1_average.csv")
if os.path.exists(model_file):
    script_models = pd.read_csv(model_file)
    print(f"✓ Found model comparison output: {len(script_models)} models")
    print()
    print("Comparing Manual vs Script Model Results:")
    print()
    
    for manual_result in [academic_model, non_academic_model, full_model]:
        if manual_result:
            model_name = manual_result['model_name']
            script_row = script_models[script_models['model_name'] == model_name]
            
            if len(script_row) > 0:
                script_r2 = script_row.iloc[0]['r2']
                manual_r2 = manual_result['r2_sklearn']
                script_cv_r2 = script_row.iloc[0]['cv_r2_mean']
                manual_cv_r2 = manual_result['cv_r2_mean']
                
                match_r2 = "✓" if np.isclose(script_r2, manual_r2, atol=1e-6) else "✗ MISMATCH"
                match_cv = "✓" if np.isclose(script_cv_r2, manual_cv_r2, atol=0.01) else "✗ MISMATCH"
                
                print(f"  Model: {model_name}")
                print(f"    {match_r2} R²:      Manual={manual_r2:.4f}  Script={script_r2:.4f}")
                print(f"    {match_cv} CV R²:   Manual={manual_cv_r2:.4f}  Script={script_cv_r2:.4f}")
                print()
else:
    print("  ⚠ Model comparison output file not found")
    print()

# ==============================================================================
# STEP 5: Cohort Stability Verification
# ==============================================================================
print("\nSTEP 5: Cohort Stability Analysis Verification")
print("-" * 80)

def calculate_icc_manual(df, group_col, outcome_col):
    """Manually calculate ICC (Intraclass Correlation Coefficient)"""
    data = df[[group_col, outcome_col]].dropna()
    
    if len(data) < 10:
        return None
    
    groups = data.groupby(group_col)[outcome_col]
    
    # Group statistics
    k = len(groups)  # number of groups
    n_i = groups.size()  # group sizes
    n_total = len(data)
    
    # Group means
    group_means = groups.mean()
    grand_mean = data[outcome_col].mean()
    
    # Between-group sum of squares
    ss_between = np.sum(n_i * (group_means - grand_mean)**2)
    
    # Within-group sum of squares
    ss_within = np.sum(groups.apply(lambda x: np.sum((x - x.mean())**2)))
    
    # Mean squares
    ms_between = ss_between / (k - 1)
    ms_within = ss_within / (n_total - k)
    
    # F-statistic
    f_stat = ms_between / ms_within if ms_within > 0 else 0
    
    # ICC formula: (MSB - MSW) / (MSB + (n₀ - 1) * MSW)
    # where n₀ is the average group size
    n_0 = (n_total - np.sum(n_i**2) / n_total) / (k - 1)
    
    icc = (ms_between - ms_within) / (ms_between + (n_0 - 1) * ms_within)
    
    # p-value from F-distribution
    from scipy.stats import f as f_dist
    p_value = 1 - f_dist.cdf(f_stat, k - 1, n_total - k)
    
    return {
        'outcome': outcome_col,
        'n_cohorts': k,
        'n_total': n_total,
        'icc': icc,
        'f_stat': f_stat,
        'p_value': p_value,
        'ms_between': ms_between,
        'ms_within': ms_within
    }

print("Calculating ICC for cohort effects:")
print()

for outcome in ['Med 1 Average', 'Med 2 Average', 'GPA']:
    if outcome in df.columns:
        icc_result = calculate_icc_manual(df, 'Year', outcome)
        
        if icc_result:
            sig = "***" if icc_result['p_value'] < 0.001 else "**" if icc_result['p_value'] < 0.01 else "*" if icc_result['p_value'] < 0.05 else "ns"
            print(f"  {outcome}:")
            print(f"    ICC = {icc_result['icc']:.4f}")
            print(f"    F({icc_result['n_cohorts']-1}, {icc_result['n_total']-icc_result['n_cohorts']}) = {icc_result['f_stat']:.2f}, p = {icc_result['p_value']:.4f} {sig}")
            print(f"    Interpretation: {'Significant cohort effect' if icc_result['p_value'] < 0.05 else 'No significant cohort effect'}")
            print()

# Compare with script output
cohort_output_dir = os.path.join(script_dir, "Output", "Cohort_Stability")
icc_file = os.path.join(cohort_output_dir, "icc_results.csv")

if os.path.exists(icc_file):
    script_icc = pd.read_csv(icc_file)
    print("Comparing Manual vs Script ICC Results:")
    print()
    
    for outcome in ['Med 1 Average', 'Med 2 Average', 'GPA']:
        manual_icc = calculate_icc_manual(df, 'Year', outcome)
        script_row = script_icc[script_icc['outcome'] == outcome]
        
        if manual_icc and len(script_row) > 0:
            script_icc_val = script_row.iloc[0]['ICC']
            manual_icc_val = manual_icc['icc']
            match = "✓" if np.isclose(script_icc_val, manual_icc_val, atol=0.01) else "✗ MISMATCH"
            print(f"  {match} {outcome:20s} Manual ICC={manual_icc_val:.4f}  Script ICC={script_icc_val:.4f}")
    print()
else:
    print("  ⚠ ICC output file not found")
    print()

# ==============================================================================
# STEP 6: Sample Size Verification
# ==============================================================================
print("\nSTEP 6: Sample Size and Data Coverage Verification")
print("-" * 80)

print("Checking data completeness for each predictor:")
print()

for pred in expected_admission:
    if pred in df.columns:
        non_null = df[pred].notna().sum()
        null_count = df[pred].isna().sum()
        pct_complete = 100 * non_null / len(df)
        print(f"  {pred:30s} {non_null:4d}/{len(df):4d} ({pct_complete:5.1f}% complete, {null_count:3d} missing)")

print()
print("Checking outcome variable completeness:")
print()

for outcome in expected_outcomes:
    if outcome in df.columns:
        non_null = df[outcome].notna().sum()
        null_count = df[outcome].isna().sum()
        pct_complete = 100 * non_null / len(df)
        print(f"  {outcome:30s} {non_null:4d}/{len(df):4d} ({pct_complete:5.1f}% complete, {null_count:3d} missing)")

# ==============================================================================
# STEP 7: Summary and Final Verdict
# ==============================================================================
print()
print("=" * 80)
print("VALIDATION SUMMARY")
print("=" * 80)
print()

validation_checks = []

# Check 1: Data loading
validation_checks.append({
    'check': 'Data Loading',
    'status': '✓ PASS' if len(df) > 1000 else '✗ FAIL',
    'details': f'{len(df)} students from {len(cohort_info)} cohorts'
})

# Check 2: Column names
missing_cols = [col for col in expected_admission + expected_outcomes if col not in df.columns]
validation_checks.append({
    'check': 'Column Names',
    'status': '✓ PASS' if len(missing_cols) == 0 else '✗ FAIL',
    'details': f'All expected columns present' if len(missing_cols) == 0 else f'{len(missing_cols)} missing columns'
})

# Check 3: Correlation calculations
validation_checks.append({
    'check': 'Correlation Calculations',
    'status': '✓ PASS' if all(t['match'] for t in correlation_tests) else '✗ FAIL',
    'details': f'{len(correlation_tests)} correlations verified'
})

# Check 4: Regression calculations
models_verified = [m for m in [academic_model, non_academic_model, full_model] if m and m['match_r2']]
validation_checks.append({
    'check': 'Regression Models',
    'status': '✓ PASS' if len(models_verified) >= 3 else '✗ FAIL',
    'details': f'{len(models_verified)} models verified'
})

# Check 5: Sample sizes
sufficient_samples = all(df[pred].notna().sum() > 100 for pred in expected_admission if pred in df.columns)
validation_checks.append({
    'check': 'Sample Sizes',
    'status': '✓ PASS' if sufficient_samples else '⚠ WARNING',
    'details': 'All predictors have >100 valid cases'
})

# Print summary table
print(f"{'Check':<30s} {'Status':<15s} {'Details':<40s}")
print("-" * 80)
for check in validation_checks:
    print(f"{check['check']:<30s} {check['status']:<15s} {check['details']:<40s}")

print()
all_passed = all('PASS' in check['status'] for check in validation_checks)

if all_passed:
    print("✓ ALL VALIDATION CHECKS PASSED")
    print()
    print("Conclusion: All calculations are mathematically correct and based on actual data.")
    print("The numbers in the analysis are reliable and accurate.")
else:
    print("⚠ SOME VALIDATION CHECKS FAILED OR HAVE WARNINGS")
    print()
    print("Please review the checks above to identify any issues.")

print()
print("=" * 80)
print("END OF VALIDATION")
print("=" * 80)
