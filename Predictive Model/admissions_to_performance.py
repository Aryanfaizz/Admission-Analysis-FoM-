"""
Admissions → Early Academic Performance Analysis
================================================================
Research Question 1: Which admissions variables are associated with Med 1 and Med 2 averages?

Analysis Components:
1. Bivariate correlations (admission variables vs Med 1/2 averages)
2. Multiple regression models
3. Academic vs Non-Academic predictor comparison
4. Composite score validation
5. Relative importance analysis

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
from sklearn.metrics import r2_score, mean_squared_error
from sklearn.model_selection import cross_val_score
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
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
                df['Year'] = year
                all_data.append(df)
                years.append(year)
                print(f"  ✓ Loaded Class of {year}: {len(df)} records")
            except Exception as e:
                print(f"  ⚠ Error loading {year}: {str(e)}")
    
    combined_df = pd.concat(all_data, ignore_index=True)
    print(f"\n✓ Total records: {len(combined_df)} from {len(years)} cohorts")
    
    return combined_df

def define_variable_groups():
    """Define admission variable groups for analysis"""
    
    # Academic admission variables (using actual column names from data)
    academic_vars = [
        'GPA',
        'Dal GPA (15)',
        'MCAT',
        'Dal MCAT (10)'
    ]
    
    # Non-academic admission variables (using actual column names)
    non_academic_vars = [
        'MMI (40)',
        'CASPer',
        'Supplemental (20)',
        'Short Answer/Essay (10)',
        'Discretion (5)'
    ]
    
    # Composite scores (using actual column names)
    composite_vars = [
        'Total Supp/SA/Disc (35)',
        'Total Dal Score (100)'
    ]
    
    # Outcome variables
    outcome_vars = [
        'Med 1 Average',
        'Med 2 Average'
    ]
    
    # Additional Med 1 courses for detailed analysis (using actual column names)
    med1_courses = [
        'Foundations Exam',
        'Host Defence Exam',
        'Metabolism 1 Average',
        'Human Development Average',
        'Pro Comp 1 Exam',
        'Skilled Clinician 1 Exam'
    ]
    
    # Additional Med 2 courses (using actual column names)
    med2_courses = [
        'Neuroscience Average',
        'Metabolism 2 Average',
        'Musculoskeletal & Dermatology Average',
        'Integration Exam',
        'Pro Comp 2 Exam',
        'Skilled Clinician 2 Exam'
    ]
    
    return {
        'academic': academic_vars,
        'non_academic': non_academic_vars,
        'composite': composite_vars,
        'outcomes': outcome_vars,
        'med1_courses': med1_courses,
        'med2_courses': med2_courses
    }

def calculate_correlations(df, predictors, outcome):
    """Calculate correlations between predictors and outcome"""
    results = []
    
    for pred in predictors:
        if pred in df.columns and outcome in df.columns:
            # Remove missing values
            valid_data = df[[pred, outcome]].dropna()
            
            if len(valid_data) > 0:
                # Pearson correlation
                r, p = stats.pearsonr(valid_data[pred], valid_data[outcome])
                
                results.append({
                    'Predictor': pred,
                    'Outcome': outcome,
                    'r': r,
                    'r²': r**2,
                    'p-value': p,
                    'n': len(valid_data),
                    'Significant': '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else 'ns'
                })
    
    return pd.DataFrame(results)

def fit_regression_model(df, predictors, outcome, model_name):
    """Fit multiple regression model"""
    # Prepare data
    available_predictors = [p for p in predictors if p in df.columns]
    
    if not available_predictors or outcome not in df.columns:
        return None
    
    # Get complete cases
    cols = available_predictors + [outcome]
    data = df[cols].dropna()
    
    if len(data) < 20:  # Minimum sample size
        return None
    
    X = data[available_predictors]
    y = data[outcome]
    
    # Standardize predictors
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    X_scaled_df = pd.DataFrame(X_scaled, columns=available_predictors)
    
    # Fit model
    model = LinearRegression()
    model.fit(X_scaled_df, y)
    
    # Predictions
    y_pred = model.predict(X_scaled_df)
    
    # Calculate metrics
    r2 = r2_score(y, y_pred)
    adj_r2 = 1 - (1 - r2) * (len(y) - 1) / (len(y) - len(available_predictors) - 1)
    rmse = np.sqrt(mean_squared_error(y, y_pred))
    
    # Cross-validation
    cv_scores = cross_val_score(model, X_scaled_df, y, cv=5, scoring='r2')
    
    # Create results dictionary
    results = {
        'model_name': model_name,
        'outcome': outcome,
        'n': len(data),
        'n_predictors': len(available_predictors),
        'predictors': available_predictors,
        'r2': r2,
        'adj_r2': adj_r2,
        'rmse': rmse,
        'cv_r2_mean': cv_scores.mean(),
        'cv_r2_std': cv_scores.std(),
        'coefficients': dict(zip(available_predictors, model.coef_)),
        'intercept': model.intercept_
    }
    
    return results

def compare_model_groups(df, outcome):
    """Compare academic vs non-academic vs full models"""
    var_groups = define_variable_groups()
    
    models = []
    
    # Academic only
    academic_result = fit_regression_model(
        df, var_groups['academic'], outcome, 'Academic Only'
    )
    if academic_result:
        models.append(academic_result)
    
    # Non-academic only
    non_academic_result = fit_regression_model(
        df, var_groups['non_academic'], outcome, 'Non-Academic Only'
    )
    if non_academic_result:
        models.append(non_academic_result)
    
    # Full model (academic + non-academic)
    full_predictors = var_groups['academic'] + var_groups['non_academic']
    full_result = fit_regression_model(
        df, full_predictors, outcome, 'Full Model (Academic + Non-Academic)'
    )
    if full_result:
        models.append(full_result)
    
    # Composite scores only
    composite_result = fit_regression_model(
        df, var_groups['composite'], outcome, 'Composite Scores Only'
    )
    if composite_result:
        models.append(composite_result)
    
    return pd.DataFrame(models)

def plot_correlation_heatmap(corr_df, outcome_name, output_dir):
    """Create professional correlation heatmap with significance annotations"""
    if len(corr_df) == 0:
        print(f"  ⚠ No data for heatmap: {outcome_name}")
        return
    
    # Sort by correlation strength
    corr_df_sorted = corr_df.sort_values('r', key=abs, ascending=False)
    
    # Create figure with larger size for better readability
    fig, ax = plt.subplots(figsize=(10, max(8, len(corr_df_sorted) * 0.6)))
    
    # Prepare data for heatmap
    predictors = corr_df_sorted['Predictor'].values
    correlations = corr_df_sorted['r'].values.reshape(-1, 1)
    p_values = corr_df_sorted['p-value'].values
    n_values = corr_df_sorted['n'].values
    
    # Create heatmap with better color scheme
    im = ax.imshow(correlations, cmap='RdBu_r', aspect='auto', vmin=-0.6, vmax=0.6)
    
    # Add colorbar with descriptive label
    cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label('Pearson Correlation (r)', rotation=270, labelpad=25, fontsize=12, fontweight='bold')
    
    # Set ticks and labels
    ax.set_xticks([0])
    ax.set_xticklabels([outcome_name], fontsize=12, fontweight='bold')
    ax.set_yticks(range(len(predictors)))
    ax.set_yticklabels(predictors, fontsize=10)
    
    # Add annotations with correlation values and significance
    for i in range(len(predictors)):
        r_val = correlations[i, 0]
        p_val = p_values[i]
        n_val = n_values[i]
        
        # Determine significance stars
        if p_val < 0.001:
            sig = '***'
        elif p_val < 0.01:
            sig = '**'
        elif p_val < 0.05:
            sig = '*'
        else:
            sig = 'ns'
        
        # Choose text color based on background
        text_color = 'white' if abs(r_val) > 0.3 else 'black'
        
        # Add correlation value with significance
        ax.text(0, i, f'{r_val:.3f}{sig}\n(n={int(n_val)})', 
                ha='center', va='center', fontsize=10, fontweight='bold',
                color=text_color)
    
    # Add title and labels
    ax.set_title(f'Admission Variables Predicting {outcome_name}\n(Pearson Correlations)', 
                fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Outcome', fontsize=12, fontweight='bold')
    ax.set_ylabel('Admission Variables (sorted by strength)', fontsize=12, fontweight='bold')
    
    # Add significance legend
    legend_text = '*** p<0.001  ** p<0.01  * p<0.05  ns = not significant'
    plt.figtext(0.5, 0.02, legend_text, ha='center', fontsize=10, style='italic')
    
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    
    filename = f"correlation_heatmap_{outcome_name.replace(' ', '_').lower()}.png"
    plt.savefig(os.path.join(output_dir, filename), dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: {filename}")

def plot_model_comparison(comparison_df, outcome_name, output_dir):
    """Create simple, easy-to-read bar plot comparing model R² values"""
    if len(comparison_df) == 0:
        print(f"  ⚠ No models to compare for {outcome_name}")
        return
    
    # Sort by R²
    plot_data = comparison_df.sort_values('r2', ascending=True)
    
    # Simple single figure
    fig, ax = plt.subplots(figsize=(12, max(5, len(plot_data) * 0.9)))
    
    # Simple colors
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
    bar_colors = [colors[i % len(colors)] for i in range(len(plot_data))]
    
    # Create bars
    y_pos = np.arange(len(plot_data))
    bars = ax.barh(y_pos, plot_data['r2'], color=bar_colors, alpha=0.8)
    
    # Add labels - just R² and CV R²
    for i, (idx, row) in enumerate(plot_data.iterrows()):
        label = f"R²={row['r2']:.3f}  (CV: {row['cv_r2_mean']:.3f})"
        ax.text(row['r2'] + 0.01, i, label, va='center', fontsize=10)
    
    # Format
    ax.set_yticks(y_pos)
    ax.set_yticklabels(plot_data['model_name'], fontsize=11)
    ax.set_xlabel('R² (Proportion of Variance Explained)', fontsize=12, fontweight='bold')
    ax.set_title(f'Model Comparison: {outcome_name}', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlim(0, max(0.4, plot_data['r2'].max() * 1.25))
    ax.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    filename = f"model_comparison_{outcome_name.replace(' ', '_').lower()}.png"
    plt.savefig(os.path.join(output_dir, filename), dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved: {filename}")

def plot_scatterplot_matrix(df, predictors, outcome, output_dir):
    """Create professional scatterplot matrix with regression lines and confidence intervals"""
    # Get top 6 predictors by correlation
    correlations = []
    for pred in predictors:
        if pred in df.columns and outcome in df.columns:
            valid_data = df[[pred, outcome]].dropna()
            if len(valid_data) > 0:
                r, _ = stats.pearsonr(valid_data[pred], valid_data[outcome])
                correlations.append((pred, abs(r), r))
    
    correlations.sort(key=lambda x: x[1], reverse=True)
    top_predictors = [(c[0], c[2]) for c in correlations[:6]]  # Keep actual r value
    
    if not top_predictors:
        print(f"  ⚠ No predictors available for scatter plots")
        return
    
    # Determine grid size
    n_plots = len(top_predictors)
    n_cols = 3
    n_rows = int(np.ceil(n_plots / n_cols))
    
    # Create plots with larger figure
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(18, n_rows * 5))
    if n_rows == 1:
        axes = axes.reshape(1, -1)
    axes = axes.flatten()
    
    for idx, (pred, r_actual) in enumerate(top_predictors):
        valid_data = df[[pred, outcome]].dropna()
        
        if len(valid_data) > 0:
            ax = axes[idx]
            
            # Scatter plot with transparency
            ax.scatter(valid_data[pred], valid_data[outcome], 
                      alpha=0.4, s=40, color='steelblue', edgecolors='darkblue', linewidth=0.5)
            
            # Calculate regression line
            z = np.polyfit(valid_data[pred], valid_data[outcome], 1)
            p = np.poly1d(z)
            x_line = np.linspace(valid_data[pred].min(), valid_data[pred].max(), 100)
            y_pred = p(x_line)
            
            # Plot regression line
            ax.plot(x_line, y_pred, "r-", linewidth=3, alpha=0.9, label='Best fit line')
            
            # Calculate 95% confidence interval for regression line
            from scipy import stats as sp_stats
            predict_vals = p(valid_data[pred])
            residuals = valid_data[outcome] - predict_vals
            se = np.sqrt(np.sum(residuals**2) / (len(valid_data) - 2))
            ci = 1.96 * se
            
            ax.fill_between(x_line, y_pred - ci, y_pred + ci, alpha=0.2, color='red', 
                          label='95% CI')
            
            # Calculate statistics
            r, p_val = stats.pearsonr(valid_data[pred], valid_data[outcome])
            r_squared = r**2
            n = len(valid_data)
            
            # Format p-value for display
            if p_val < 0.001:
                p_str = 'p < 0.001***'
            elif p_val < 0.01:
                p_str = f'p = {p_val:.3f}**'
            elif p_val < 0.05:
                p_str = f'p = {p_val:.3f}*'
            else:
                p_str = f'p = {p_val:.3f} ns'
            
            # Add statistics box
            stats_text = f'r = {r:.3f}\nR² = {r_squared:.3f}\n{p_str}\nn = {n}'
            ax.text(0.05, 0.95, stats_text, transform=ax.transAxes, 
                   fontsize=10, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.7))
            
            # Labels and formatting
            ax.set_xlabel(pred, fontsize=12, fontweight='bold')
            ax.set_ylabel(outcome, fontsize=12, fontweight='bold')
            ax.set_title(f'{pred}\nvs {outcome}', fontsize=11, fontweight='bold', pad=10)
            ax.grid(True, alpha=0.3, linestyle='--')
            ax.legend(loc='lower right', fontsize=9)
    
    # Hide unused subplots
    for idx in range(n_plots, len(axes)):
        axes[idx].set_visible(False)
    
    plt.suptitle(f'Top Admission Predictors of {outcome}\n' +
                f'Bivariate Relationships with Regression Lines and 95% Confidence Intervals', 
                fontsize=15, fontweight='bold', y=0.995)
    plt.tight_layout(rect=[0, 0, 1, 0.99])
    
    filename = f"scatterplot_matrix_{outcome.replace(' ', '_').lower()}.png"
    plt.savefig(os.path.join(output_dir, filename), dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ Saved: {filename}")

def generate_summary_report(all_results, output_dir):
    """Generate comprehensive text summary report"""
    report_path = os.path.join(output_dir, "analysis_summary_report.txt")
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("=" * 80 + "\n")
        f.write("ADMISSIONS → EARLY ACADEMIC PERFORMANCE ANALYSIS\n")
        f.write("=" * 80 + "\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 80 + "\n\n")
        
        # Summary statistics
        f.write("SUMMARY OF FINDINGS\n")
        f.write("-" * 80 + "\n\n")
        
        for outcome in ['Med 1 Average', 'Med 2 Average']:
            f.write(f"\n{'='*80}\n")
            f.write(f"OUTCOME: {outcome}\n")
            f.write(f"{'='*80}\n\n")
            
            # Correlations
            if f'correlations_{outcome}' in all_results:
                corr_df = all_results[f'correlations_{outcome}']
                f.write("1. BIVARIATE CORRELATIONS\n")
                f.write("-" * 40 + "\n")
                
                # Sort by absolute correlation
                corr_df_sorted = corr_df.sort_values('r', key=abs, ascending=False)
                
                f.write(f"\n{'Predictor':<35} {'r':>7} {'r²':>7} {'p-value':>10} {'n':>5} {'Sig':>5}\n")
                f.write("-" * 74 + "\n")
                
                for _, row in corr_df_sorted.iterrows():
                    f.write(f"{row['Predictor']:<35} {row['r']:>7.3f} {row['r²']:>7.4f} "
                           f"{row['p-value']:>10.4f} {row['n']:>5.0f} {row['Significant']:>5}\n")
                
                f.write("\n")
            
            # Model comparisons
            if f'models_{outcome}' in all_results:
                models_df = all_results[f'models_{outcome}']
                f.write("\n2. REGRESSION MODEL COMPARISON\n")
                f.write("-" * 40 + "\n\n")
                
                for _, model in models_df.iterrows():
                    f.write(f"Model: {model['model_name']}\n")
                    f.write(f"  Sample size: n = {model['n']}\n")
                    f.write(f"  Predictors: {model['n_predictors']}\n")
                    f.write(f"  R² = {model['r2']:.4f}\n")
                    f.write(f"  Adjusted R² = {model['adj_r2']:.4f}\n")
                    f.write(f"  RMSE = {model['rmse']:.4f}\n")
                    f.write(f"  Cross-validated R² = {model['cv_r2_mean']:.4f} ± {model['cv_r2_std']:.4f}\n")
                    f.write("\n")
        
        # Key findings
        f.write("\n" + "=" * 80 + "\n")
        f.write("KEY FINDINGS SUMMARY\n")
        f.write("=" * 80 + "\n\n")
        
        f.write("1. Academic vs Non-Academic Predictors:\n")
        f.write("   - Compare R² values between 'Academic Only' and 'Non-Academic Only' models\n")
        f.write("   - Higher R² indicates stronger predictive power\n\n")
        
        f.write("2. Incremental Validity:\n")
        f.write("   - Compare 'Full Model' R² to individual group R² values\n")
        f.write("   - Indicates whether combining predictors improves prediction\n\n")
        
        f.write("3. Composite Score Performance:\n")
        f.write("   - Compare 'Composite Scores Only' R² to full model\n")
        f.write("   - Evaluates whether composite scores capture meaningful variance\n\n")
        
        f.write("4. Strongest Individual Predictors:\n")
        f.write("   - Review correlation tables for highest r values\n")
        f.write("   - Focus on significant correlations (p < 0.05)\n\n")
        
        f.write("\nNote: *** p < 0.001, ** p < 0.01, * p < 0.05, ns = not significant\n")
    
    print(f"\n✓ Saved comprehensive report: analysis_summary_report.txt")

def main():
    """Main analysis pipeline"""
    print("\n" + "=" * 80)
    print("ADMISSIONS → EARLY ACADEMIC PERFORMANCE ANALYSIS")
    print("=" * 80)
    print("\nResearch Question 1: Which admissions variables predict Med 1 and Med 2 performance?\n")
    
    # Create output directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(script_dir, "Output", "Admissions_to_Performance")
    os.makedirs(output_dir, exist_ok=True)
    
    # Load data
    print("\n1. Loading data...")
    df = load_data()
    
    # Get variable groups
    var_groups = define_variable_groups()
    all_predictors = (var_groups['academic'] + var_groups['non_academic'] + 
                     var_groups['composite'])
    
    # Store all results
    all_results = {}
    
    # Analyze each outcome
    for outcome in var_groups['outcomes']:
        if outcome not in df.columns:
            print(f"\n⚠ Warning: {outcome} not found in data, skipping...")
            continue
        
        print(f"\n{'='*80}")
        print(f"ANALYZING: {outcome}")
        print(f"{'='*80}")
        
        # 1. Calculate correlations
        print(f"\n2. Calculating correlations with {outcome}...")
        corr_df = calculate_correlations(df, all_predictors, outcome)
        all_results[f'correlations_{outcome}'] = corr_df
        
        # Save correlations to CSV
        corr_file = f"correlations_{outcome.replace(' ', '_').lower()}.csv"
        corr_df.to_csv(os.path.join(output_dir, corr_file), index=False)
        print(f"  ✓ Saved: {corr_file}")
        
        # 2. Compare model groups
        print(f"\n3. Comparing regression models for {outcome}...")
        models_df = compare_model_groups(df, outcome)
        all_results[f'models_{outcome}'] = models_df
        
        # Save model comparisons
        models_file = f"model_comparison_{outcome.replace(' ', '_').lower()}.csv"
        models_df[['model_name', 'n', 'n_predictors', 'r2', 'adj_r2', 'rmse', 
                  'cv_r2_mean', 'cv_r2_std']].to_csv(
            os.path.join(output_dir, models_file), index=False
        )
        print(f"  ✓ Saved: {models_file}")
        
        # 3. Generate visualizations
        print(f"\n4. Creating visualizations for {outcome}...")
        plot_correlation_heatmap(corr_df, outcome, output_dir)
        plot_model_comparison(models_df, outcome, output_dir)
        plot_scatterplot_matrix(df, all_predictors, outcome, output_dir)
    
    # Generate comprehensive report
    print("\n5. Generating summary report...")
    generate_summary_report(all_results, output_dir)
    
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE!")
    print("=" * 80)
    print(f"\nAll outputs saved to: {output_dir}")
    print("\nGenerated files:")
    print("  - Correlation tables (CSV)")
    print("  - Model comparison tables (CSV)")
    print("  - Correlation heatmaps (PNG)")
    print("  - Model comparison charts (PNG)")
    print("  - Scatterplot matrices (PNG)")
    print("  - Comprehensive summary report (TXT)")
    print()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
