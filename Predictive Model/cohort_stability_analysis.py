"""
Cohort Stability Analysis
================================================================
Research Question 4: To what extent do cohort effects contribute to variance 
in early academic and licensure outcomes after accounting for admissions variables?

Analysis Components:
1. Descriptive statistics by cohort
2. Intraclass Correlation Coefficient (ICC) - variance decomposition
3. Multi-level modeling (students nested within cohorts)
4. Test for cohort-by-admissions interactions
5. Visual trend analysis across cohorts

Author: Generated for Dalhousie Medical School Analysis
Date: February 2026
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 10

def load_data():
    """Load all class data and combine"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_data_dir = os.path.join(script_dir, "..", "Data", "Main Data")
    
    all_data = []
    years = []
    
    for filename in os.listdir(main_data_dir):
        if filename.startswith("Class of ") and filename.endswith(".csv"):
            year = int(filename.split("Class of ")[1].split("_")[0])
            file_path = os.path.join(main_data_dir, filename)
            
            try:
                df = pd.read_csv(file_path)
                df['Cohort'] = year
                all_data.append(df)
                years.append(year)
                print(f"  ✓ Loaded Class of {year}: {len(df)} records")
            except Exception as e:
                print(f"  ⚠ Error loading {year}: {str(e)}")
    
    combined_df = pd.concat(all_data, ignore_index=True)
    print(f"\n✓ Total records: {len(combined_df)} from {len(years)} cohorts ({min(years)}-{max(years)})")
    
    return combined_df

def calculate_descriptive_by_cohort(df, variables):
    """Calculate descriptive statistics by cohort"""
    results = []
    
    for var in variables:
        if var not in df.columns:
            continue
        
        for cohort in sorted(df['Cohort'].unique()):
            cohort_data = df[df['Cohort'] == cohort][var].dropna()
            
            if len(cohort_data) > 0:
                results.append({
                    'Variable': var,
                    'Cohort': cohort,
                    'n': len(cohort_data),
                    'Mean': cohort_data.mean(),
                    'SD': cohort_data.std(ddof=1),
                    'Min': cohort_data.min(),
                    'Max': cohort_data.max(),
                    'Median': cohort_data.median()
                })
    
    return pd.DataFrame(results)

def calculate_icc(df, outcome_var):
    """
    Calculate Intraclass Correlation Coefficient (ICC)
    ICC = Between-group variance / Total variance
    Indicates proportion of variance attributable to cohort differences
    """
    if outcome_var not in df.columns:
        return None
    
    # Remove missing values
    data = df[['Cohort', outcome_var]].dropna()
    
    if len(data) < 20:
        return None
    
    # Calculate group means and overall mean
    grand_mean = data[outcome_var].mean()
    cohort_means = data.groupby('Cohort')[outcome_var].mean()
    cohort_sizes = data.groupby('Cohort')[outcome_var].count()
    
    # Between-group variance (MS_between)
    ss_between = sum(cohort_sizes * (cohort_means - grand_mean) ** 2)
    df_between = len(cohort_means) - 1
    ms_between = ss_between / df_between
    
    # Within-group variance (MS_within)
    ss_within = sum((data.groupby('Cohort')[outcome_var].apply(
        lambda x: sum((x - x.mean()) ** 2)
    )))
    df_within = len(data) - len(cohort_means)
    ms_within = ss_within / df_within
    
    # Average group size
    k = len(data) / len(cohort_means)
    
    # ICC calculation
    icc = (ms_between - ms_within) / (ms_between + (k - 1) * ms_within)
    
    # F-test for significance
    f_stat = ms_between / ms_within
    p_value = 1 - stats.f.cdf(f_stat, df_between, df_within)
    
    results = {
        'outcome': outcome_var,
        'n_cohorts': len(cohort_means),
        'n_total': len(data),
        'ICC': icc,
        'ICC_percent': icc * 100,
        'MS_between': ms_between,
        'MS_within': ms_within,
        'F_statistic': f_stat,
        'p_value': p_value,
        'interpretation': interpret_icc(icc)
    }
    
    return results

def interpret_icc(icc):
    """Interpret ICC value"""
    if icc < 0:
        return "Negative (no cohort effect)"
    elif icc < 0.05:
        return "Small cohort effect"
    elif icc < 0.10:
        return "Medium cohort effect"
    else:
        return "Large cohort effect"

def test_cohort_trends(df, outcome_var):
    """Test for linear trend across cohorts"""
    if outcome_var not in df.columns:
        return None
    
    # Calculate cohort means
    cohort_stats = df.groupby('Cohort')[outcome_var].agg(['mean', 'count']).reset_index()
    cohort_stats = cohort_stats[cohort_stats['count'] > 0]
    
    if len(cohort_stats) < 3:
        return None
    
    # Linear regression: cohort year predicts outcome mean
    X = cohort_stats['Cohort'].values.reshape(-1, 1)
    y = cohort_stats['mean'].values
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Calculate R² and p-value
    y_pred = model.predict(X)
    ss_res = np.sum((y - y_pred) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = 1 - (ss_res / ss_tot)
    
    # Correlation test for significance
    r, p_value = stats.pearsonr(cohort_stats['Cohort'], cohort_stats['mean'])
    
    results = {
        'outcome': outcome_var,
        'slope': model.coef_[0],
        'intercept': model.intercept_,
        'r': r,
        'r2': r2,
        'p_value': p_value,
        'trend_direction': 'Increasing' if model.coef_[0] > 0 else 'Decreasing',
        'significant': p_value < 0.05
    }
    
    return results

def multilevel_analysis_simulation(df, outcome_var, predictor_vars):
    """
    Simulate multi-level analysis by comparing models with/without cohort
    This is a simplified approach - proper MLM would require statsmodels or pymer4
    """
    if outcome_var not in df.columns:
        return None
    
    # Prepare data
    available_predictors = [p for p in predictor_vars if p in df.columns]
    if not available_predictors:
        return None
    
    cols = available_predictors + [outcome_var, 'Cohort']
    data = df[cols].dropna()
    
    if len(data) < 50:
        return None
    
    X = data[available_predictors]
    y = data[outcome_var]
    cohorts = data['Cohort']
    
    # Standardize predictors
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Model 1: Without cohort (fixed effects only)
    model1 = LinearRegression()
    model1.fit(X_scaled, y)
    y_pred1 = model1.predict(X_scaled)
    r2_model1 = 1 - (np.sum((y - y_pred1) ** 2) / np.sum((y - np.mean(y)) ** 2))
    
    # Model 2: With cohort as dummy variables (fixed effects + cohort)
    # Create cohort dummies
    cohort_dummies = pd.get_dummies(cohorts, prefix='Cohort', drop_first=True)
    X_with_cohort = np.column_stack([X_scaled, cohort_dummies.values])
    
    model2 = LinearRegression()
    model2.fit(X_with_cohort, y)
    y_pred2 = model2.predict(X_with_cohort)
    r2_model2 = 1 - (np.sum((y - y_pred2) ** 2) / np.sum((y - np.mean(y)) ** 2))
    
    # Calculate R² change
    r2_change = r2_model2 - r2_model1
    
    # F-test for R² change
    n = len(data)
    k1 = len(available_predictors)
    k2 = k1 + (len(cohorts.unique()) - 1)
    
    f_stat = ((r2_model2 - r2_model1) / (k2 - k1)) / ((1 - r2_model2) / (n - k2 - 1))
    p_value = 1 - stats.f.cdf(f_stat, k2 - k1, n - k2 - 1)
    
    results = {
        'outcome': outcome_var,
        'n': n,
        'n_predictors': len(available_predictors),
        'n_cohorts': len(cohorts.unique()),
        'r2_without_cohort': r2_model1,
        'r2_with_cohort': r2_model2,
        'r2_change': r2_change,
        'r2_change_percent': r2_change * 100,
        'f_statistic': f_stat,
        'p_value': p_value,
        'cohort_adds_variance': p_value < 0.05
    }
    
    return results

def plot_cohort_trends(df, variables, output_dir):
    """Plot outcome variables across cohorts - simple and clear"""
    n_vars = len(variables)
    
    fig, axes = plt.subplots(n_vars, 1, figsize=(14, 5 * n_vars))
    
    if n_vars == 1:
        axes = [axes]
    
    for idx, var in enumerate(variables):
        if var not in df.columns:
            continue
        
        ax = axes[idx]
        
        # Calculate cohort statistics
        cohort_stats = df.groupby('Cohort')[var].agg(['mean', 'std', 'count']).reset_index()
        cohort_stats = cohort_stats[cohort_stats['count'] > 0]
        
        # Calculate SE and CI
        cohort_stats['se'] = cohort_stats['std'] / np.sqrt(cohort_stats['count'])
        cohort_stats['ci'] = cohort_stats['se'] * 1.96  # 95% CI
        
        # Simple line with error bars
        ax.errorbar(cohort_stats['Cohort'], cohort_stats['mean'],
                   yerr=cohort_stats['ci'],
                   fmt='o-', linewidth=2, markersize=8,
                   capsize=5, capthick=2,
                   color='steelblue', ecolor='gray',
                   label='Mean ± 95% CI')
        
        # Add trend line
        z = np.polyfit(cohort_stats['Cohort'], cohort_stats['mean'], 1)
        p = np.poly1d(z)
        r, p_val = stats.pearsonr(cohort_stats['Cohort'], cohort_stats['mean'])
        
        ax.plot(cohort_stats['Cohort'], p(cohort_stats['Cohort']),
               'r--', linewidth=2, alpha=0.6,
               label=f'Trend (r={r:.2f}, p={p_val:.3f})')
        
        # Simple formatting
        ax.set_xlabel('Cohort Year', fontsize=12, fontweight='bold')
        ax.set_ylabel(var, fontsize=12, fontweight='bold')
        ax.set_title(f'{var} Across Cohorts', fontsize=13, fontweight='bold', pad=10)
        
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        ax.set_xticks(sorted(cohort_stats['Cohort'].unique()))
        ax.tick_params(labelsize=10)
        
        ax.legend(loc='best', fontsize=10, framealpha=0.9)
    
    plt.tight_layout()
    
    filename = "cohort_trends_over_time.png"
    plt.savefig(os.path.join(output_dir, filename), dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: {filename}")

def plot_cohort_variance_decomposition(icc_results, output_dir):
    """Visualize variance decomposition from ICC with enhanced formatting"""
    # Prepare data
    outcomes = [r['outcome'] for r in icc_results if r is not None]
    icc_values = [r['ICC'] * 100 for r in icc_results if r is not None]
    within_values = [100 - (r['ICC'] * 100) for r in icc_results if r is not None]
    f_values = [r.get('F_statistic', np.nan) for r in icc_results if r is not None]
    p_values = [r.get('p_value', np.nan) for r in icc_results if r is not None]
    
    if not outcomes:
        return
    
    fig, ax = plt.subplots(figsize=(14, max(7, len(outcomes) * 1.2)))
    
    # Create stacked bar chart
    y_pos = np.arange(len(outcomes))
    
    p1 = ax.barh(y_pos, icc_values, color='#e74c3c', alpha=0.85, 
                label='Between-Cohort Variance (ICC)', edgecolor='black', linewidth=1.5)
    p2 = ax.barh(y_pos, within_values, left=icc_values, color='#3498db', alpha=0.85, 
                label='Within-Cohort Variance (Individual)', edgecolor='black', linewidth=1.5)
    
    # Add percentage labels with better formatting
    for i, (icc, within, f_val, p_val) in enumerate(zip(icc_values, within_values, f_values, p_values)):
        # Show ICC percentage if meaningful (>0.5%) or even if small
        if icc > 0.5:
            ax.text(icc/2, i, f'{icc:.2f}%', ha='center', va='center', 
                   fontweight='bold', color='white', fontsize=11)
        else:
            # Show small ICC with arrow pointing to it
            ax.text(2, i, f'ICC={icc:.2f}%', ha='left', va='center',
                   fontweight='bold', color='black', fontsize=9,
                   bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.6))
        
        # Always show within-cohort percentage
        ax.text(icc + within/2, i, f'{within:.1f}%', ha='center', va='center',
               fontweight='bold', color='white', fontsize=11)
        
        # Add significance indicator
        if not np.isnan(p_val):
            if p_val < 0.001:
                sig = '***'
            elif p_val < 0.01:
                sig = '**'
            elif p_val < 0.05:
                sig = '*'
            else:
                sig = 'ns'
            
            # Add F-statistic and significance to the right
            ax.text(102, i, f'F={f_val:.2f} {sig}', ha='left', va='center',
                   fontsize=9, style='italic')
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(outcomes, fontsize=12, fontweight='bold')
    ax.set_xlabel('Percentage of Total Variance', fontsize=13, fontweight='bold')
    ax.set_title('Variance Decomposition: How Much Do Cohorts Matter?\n'
                'ICC Analysis - Between-Cohort vs Within-Cohort Variance', 
                fontsize=14, fontweight='bold', pad=20)
    ax.set_xlim(0, 115)  # Extended to show F-statistics
    ax.legend(loc='lower right', fontsize=12, framealpha=0.9)
    ax.grid(axis='x', alpha=0.3, linestyle='--')
    
    # Add interpretation guide
    interpretation = ('Interpretation: Low ICC (<5%) = Outcomes driven by individual differences | '
                     'High ICC (>10%) = Cohort-level factors matter\n'
                     '*** p<0.001  ** p<0.01  * p<0.05  ns = not significant')
    plt.figtext(0.5, 0.02, interpretation, ha='center', fontsize=9, style='italic',
               bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.4))
    
    plt.tight_layout(rect=[0, 0.05, 1, 1])
    
    filename = "variance_decomposition_icc.png"
    plt.savefig(os.path.join(output_dir, filename), dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: {filename}")

def plot_r2_comparison(mlm_results, output_dir):
    """Compare R² with and without cohort effects - enhanced visualization"""
    # Prepare data
    outcomes = [r['outcome'] for r in mlm_results if r is not None]
    r2_without = [r['r2_without_cohort'] * 100 for r in mlm_results if r is not None]
    r2_with = [r['r2_with_cohort'] * 100 for r in mlm_results if r is not None]
    r2_change = [r['r2_change'] * 100 for r in mlm_results if r is not None]
    p_values = [r.get('p_value', np.nan) for r in mlm_results if r is not None]
    
    if not outcomes:
        return
    
    fig, ax = plt.subplots(figsize=(14, max(7, len(outcomes) * 1.2)))
    
    x = np.arange(len(outcomes))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, r2_without, width, label='Admissions Only (Baseline)', 
                   color='#3498db', alpha=0.85, edgecolor='black', linewidth=1.5)
    bars2 = ax.bar(x + width/2, r2_with, width, label='Admissions + Cohort', 
                   color='#2ecc71', alpha=0.85, edgecolor='black', linewidth=1.5)
    
    # Add value labels and change annotations
    for i, (r2wo, r2w, change, p_val) in enumerate(zip(r2_without, r2_with, r2_change, p_values)):
        # Add R² labels on bars
        ax.text(i - width/2, r2wo + max(r2_with) * 0.02, f'{r2wo:.2f}%', 
               ha='center', fontsize=10, fontweight='bold')
        ax.text(i + width/2, r2w + max(r2_with) * 0.02, f'{r2w:.2f}%', 
               ha='center', fontsize=10, fontweight='bold')
        
        # Add change information with significance
        if not np.isnan(p_val):
            if p_val < 0.05:
                sig = '***' if p_val < 0.001 else '**' if p_val < 0.01 else '*'
                color = 'darkgreen'
            else:
                sig = 'ns'
                color = 'gray'
            
            # Show change with arrow if meaningful (>0.5%) or significant
            if change > 0.3 or p_val < 0.05:
                y_pos = max(r2w, r2wo) + max(r2_with) * 0.08
                ax.text(i, y_pos, f'ΔR²={change:.2f}% {sig}', 
                       ha='center', color=color, fontsize=10, fontweight='bold',
                       bbox=dict(boxstyle='round', facecolor='yellow' if p_val < 0.05 else 'white', 
                                alpha=0.6))
                
                # Add arrow if significant
                if p_val < 0.05:
                    ax.annotate('', xy=(i + width/2, r2w - max(r2_with) * 0.01), 
                              xytext=(i - width/2, r2wo + max(r2_with) * 0.03),
                              arrowprops=dict(arrowstyle='->', color='red', lw=2, alpha=0.7))
            else:
                # Small/non-significant change - show below
                ax.text(i, -max(r2_with) * 0.08, f'Δ={change:.2f}% (ns)', 
                       ha='center', fontsize=9, color='gray', style='italic')
    
    ax.set_xlabel('Outcome Variable', fontsize=13, fontweight='bold')
    ax.set_ylabel('R² (% Variance Explained)', fontsize=13, fontweight='bold')
    ax.set_title('Does Adding Cohort Improve Prediction?\n'
                'Comparing Models With vs Without Cohort Effects', 
                fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(outcomes, rotation=0, ha='center', fontsize=11, fontweight='bold')
    ax.legend(fontsize=12, loc='upper left', framealpha=0.9)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    ax.set_ylim(bottom=-max(r2_with) * 0.15, top=max(r2_with) * 1.25)
    
    # Add interpretation guide
    interpretation = ('Interpretation: Large ΔR² with * = Cohort adds significant predictive value | '
                     'Small ΔR² with ns = Cohort does not improve prediction\n'
                     '*** p<0.001  ** p<0.01  * p<0.05  ns = not significant')
    plt.figtext(0.5, 0.02, interpretation, ha='center', fontsize=9, style='italic',
               bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.4))
    
    plt.tight_layout(rect=[0, 0.06, 1, 1])
    
    filename = "r2_comparison_with_without_cohort.png"
    plt.savefig(os.path.join(output_dir, filename), dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: {filename}")

def generate_summary_report(all_results, output_dir):
    """Generate comprehensive text summary report"""
    report_path = os.path.join(output_dir, "cohort_stability_report.txt")
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("COHORT STABILITY ANALYSIS\n")
        f.write("=" * 80 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 80 + "\n\n")
        
        f.write("RESEARCH QUESTION 4:\n")
        f.write("To what extent do cohort effects contribute to variance in early academic\n")
        f.write("outcomes after accounting for admissions variables?\n\n")
        
        # ICC Results
        if 'icc_results' in all_results:
            f.write("\n" + "=" * 80 + "\n")
            f.write("1. INTRACLASS CORRELATION COEFFICIENT (ICC) ANALYSIS\n")
            f.write("=" * 80 + "\n")
            f.write("\nICC represents the proportion of total variance attributable to cohort differences.\n")
            f.write("Higher ICC = greater cohort effects\n\n")
            
            f.write(f"{'Outcome':<30} {'ICC':>8} {'%Var':>8} {'F':>10} {'p-value':>12} {'Interpretation':<20}\n")
            f.write("-" * 95 + "\n")
            
            for result in all_results['icc_results']:
                if result:
                    f.write(f"{result['outcome']:<30} {result['ICC']:>8.4f} {result['ICC_percent']:>7.2f}% "
                           f"{result['F_statistic']:>10.2f} {result['p_value']:>12.4f} {result['interpretation']:<20}\n")
            
            f.write("\n")
        
        # Trend Analysis
        if 'trend_results' in all_results:
            f.write("\n" + "=" * 80 + "\n")
            f.write("2. COHORT TREND ANALYSIS\n")
            f.write("=" * 80 + "\n")
            f.write("\nTests for linear trends in outcomes across cohorts over time.\n\n")
            
            f.write(f"{'Outcome':<30} {'Slope':>10} {'r':>8} {'r²':>8} {'p-value':>12} {'Trend':>12} {'Sig':>5}\n")
            f.write("-" * 95 + "\n")
            
            for result in all_results['trend_results']:
                if result:
                    sig = 'Yes' if result['significant'] else 'No'
                    f.write(f"{result['outcome']:<30} {result['slope']:>10.4f} {result['r']:>8.4f} "
                           f"{result['r2']:>8.4f} {result['p_value']:>12.4f} {result['trend_direction']:>12} {sig:>5}\n")
            
            f.write("\n")
        
        # Multi-level Analysis
        if 'mlm_results' in all_results:
            f.write("\n" + "=" * 80 + "\n")
            f.write("3. HIERARCHICAL MODEL COMPARISON\n")
            f.write("=" * 80 + "\n")
            f.write("\nCompares prediction models with and without cohort effects.\n")
            f.write("Tests whether cohort adds significant variance beyond admissions variables.\n\n")
            
            f.write(f"{'Outcome':<25} {'R² w/o':>10} {'R² w/':>10} {'ΔR²':>10} {'Δ%':>8} {'p-value':>12} {'Sig':>5}\n")
            f.write("-" * 90 + "\n")
            
            for result in all_results['mlm_results']:
                if result:
                    sig = 'Yes' if result['cohort_adds_variance'] else 'No'
                    f.write(f"{result['outcome']:<25} {result['r2_without_cohort']:>10.4f} "
                           f"{result['r2_with_cohort']:>10.4f} {result['r2_change']:>10.4f} "
                           f"{result['r2_change_percent']:>7.2f}% {result['p_value']:>12.4f} {sig:>5}\n")
            
            f.write("\n")
        
        # Key Findings
        f.write("\n" + "=" * 80 + "\n")
        f.write("KEY FINDINGS & INTERPRETATION\n")
        f.write("=" * 80 + "\n\n")
        
        f.write("ICC INTERPRETATION:\n")
        f.write("  • ICC < 0.05: Small cohort effect (< 5% of variance)\n")
        f.write("  • ICC 0.05-0.10: Medium cohort effect (5-10% of variance)\n")
        f.write("  • ICC > 0.10: Large cohort effect (> 10% of variance)\n\n")
        
        f.write("PRACTICAL IMPLICATIONS:\n")
        f.write("  • Low ICC: Outcomes primarily driven by individual differences\n")
        f.write("  • High ICC: Cohort-level factors (curriculum changes, admission policies)\n")
        f.write("    meaningfully contribute to outcome variance\n\n")
        
        f.write("MODEL COMPARISON:\n")
        f.write("  • Significant ΔR²: Cohort effects add predictive value beyond admissions\n")
        f.write("  • Non-significant ΔR²: Admissions variables capture most variance\n\n")
        
        f.write("TREND ANALYSIS:\n")
        f.write("  • Significant trends: Outcomes systematically changing over cohorts\n")
        f.write("  • May indicate curriculum evolution, changing standards, or grade drift\n\n")
    
    print(f"\n✓ Saved comprehensive report: cohort_stability_report.txt")

def main():
    """Main analysis pipeline"""
    print("\n" + "=" * 80)
    print("COHORT STABILITY ANALYSIS")
    print("=" * 80)
    print("\nResearch Question 4: Cohort effects on early academic outcomes\n")
    
    # Create output directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "Output", "Cohort_Stability")
    os.makedirs(output_dir, exist_ok=True)
    
    # Load data
    print("\n1. Loading data...")
    df = load_data()
    
    # Define variables to analyze
    outcome_vars = [
        'Med 1 Average',
        'Med 2 Average',
        'GPA',
        'Total Application Score (out of 100)'
    ]
    
    admission_predictors = [
        'GPA',
        'MCAT Total',
        'Total MMI Score (out of 40)',
        'Total Application Score (out of 100)'
    ]
    
    # Store all results
    all_results = {}
    
    # 1. Descriptive statistics by cohort
    print("\n2. Calculating descriptive statistics by cohort...")
    desc_stats = calculate_descriptive_by_cohort(df, outcome_vars)
    desc_stats.to_csv(os.path.join(output_dir, "descriptive_by_cohort.csv"), index=False)
    print("  ✓ Saved: descriptive_by_cohort.csv")
    
    # 2. ICC Analysis
    print("\n3. Calculating Intraclass Correlation Coefficients (ICC)...")
    icc_results = []
    for var in outcome_vars:
        result = calculate_icc(df, var)
        if result:
            icc_results.append(result)
            print(f"  ✓ {var}: ICC = {result['ICC']:.4f} ({result['ICC_percent']:.2f}% variance)")
    
    all_results['icc_results'] = icc_results
    
    # Save ICC results
    icc_df = pd.DataFrame(icc_results)
    icc_df.to_csv(os.path.join(output_dir, "icc_results.csv"), index=False)
    print("  ✓ Saved: icc_results.csv")
    
    # 3. Trend Analysis
    print("\n4. Testing for cohort trends...")
    trend_results = []
    for var in outcome_vars:
        result = test_cohort_trends(df, var)
        if result:
            trend_results.append(result)
            trend_str = "↑ Increasing" if result['trend_direction'] == 'Increasing' else "↓ Decreasing"
            sig_str = "*" if result['significant'] else "ns"
            print(f"  ✓ {var}: {trend_str}, r = {result['r']:.3f} {sig_str}")
    
    all_results['trend_results'] = trend_results
    
    # Save trend results
    trend_df = pd.DataFrame(trend_results)
    trend_df.to_csv(os.path.join(output_dir, "trend_analysis.csv"), index=False)
    print("  ✓ Saved: trend_analysis.csv")
    
    # 4. Multi-level Model Comparison
    print("\n5. Comparing models with/without cohort effects...")
    mlm_results = []
    for outcome in ['Med 1 Average', 'Med 2 Average']:
        result = multilevel_analysis_simulation(df, outcome, admission_predictors)
        if result:
            mlm_results.append(result)
            sig_str = "*" if result['cohort_adds_variance'] else "ns"
            print(f"  ✓ {outcome}: ΔR² = {result['r2_change']:.4f} ({result['r2_change_percent']:.2f}%) {sig_str}")
    
    all_results['mlm_results'] = mlm_results
    
    # Save MLM results
    mlm_df = pd.DataFrame(mlm_results)
    mlm_df[[col for col in mlm_df.columns if col != 'predictors']].to_csv(
        os.path.join(output_dir, "multilevel_comparison.csv"), index=False
    )
    print("  ✓ Saved: multilevel_comparison.csv")
    
    # 5. Generate Visualizations
    print("\n6. Creating visualizations...")
    plot_cohort_trends(df, outcome_vars, output_dir)
    plot_cohort_variance_decomposition(icc_results, output_dir)
    plot_r2_comparison(mlm_results, output_dir)
    
    # 6. Generate Summary Report
    print("\n7. Generating summary report...")
    generate_summary_report(all_results, output_dir)
    
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE!")
    print("=" * 80)
    print(f"\nAll outputs saved to: {output_dir}")
    print("\nGenerated files:")
    print("  - Descriptive statistics by cohort (CSV)")
    print("  - ICC analysis results (CSV)")
    print("  - Trend analysis results (CSV)")
    print("  - Multi-level model comparison (CSV)")
    print("  - Cohort trends visualization (PNG)")
    print("  - Variance decomposition chart (PNG)")
    print("  - R² comparison chart (PNG)")
    print("  - Comprehensive summary report (TXT)")
    print()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
