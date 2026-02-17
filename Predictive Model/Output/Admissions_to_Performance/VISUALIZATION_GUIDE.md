# Admission Variables Analysis - Visualization Guide

## Overview
This analysis examines which admission variables predict early academic performance (Med 1 and Med 2 averages) using **11 admission predictors** across **1,403 students** from **10 cohorts (2020-2029)**.

---

## 📊 Visualization Files Explained

### 1. **Correlation Heatmaps** 
*Files: `correlation_heatmap_med_1_average.png` & `correlation_heatmap_med_2_average.png`*

**What it shows:**
- Sorted ranking of all admission variables by correlation strength with outcomes
- Color coding: Red = positive correlation, Blue = negative correlation, intensity = strength
- Each cell displays:
  - Correlation coefficient (r)  
  - Significance stars (*** p<0.001, ** p<0.01, * p<0.05, ns = not significant)
  - Sample size (n)

**How to interpret:**
- Variables at the TOP have the strongest relationships with the outcome
- **Dal MCAT (10)** is consistently the #1 predictor for both Med 1 and Med 2
- Look for darker red colors and *** symbols = strongest, most reliable predictors
- Blue colors = negative relationships (higher admission score → lower performance)

**Key Finding - Med 1:**
- **Dal MCAT (10)**: r=0.478*** (strongest) - explains 22.9% of variance alone
- **GPA/Dal GPA**: r=0.293*** - explains 8.6% of variance
- **Total Dal Score**: r=0.222*** - composite admission score
- **CASPer & MMI**: r=0.10-0.11*** - modest but significant

**Key Finding - Med 2:**
- **Dal MCAT (10)**: r=0.289*** (strongest) - explains 8.3% of variance
- **GPA/Dal GPA**: r=0.268*** - explains 7.2% of variance
- Similar pattern but weaker overall correlations

---

### 2. **Model Comparison Charts**
*Files: `model_comparison_med_1_average.png` & `model_comparison_med_2_average.png`*

**What it shows:**
- Horizontal bar chart comparing 4 different prediction models
- **Bars** = Training R² (proportion of variance explained, 0-1 scale)
- **Error bars** = Cross-validation uncertainty (±1 SD)
- Labels show: R², CV R², RMSE, number of predictors, sample size

**How to interpret:**
- **Longer bars** = better prediction accuracy
- **R² values:** 
  - < 0.01 = Negligible effect
  - 0.01-0.09 = Small effect
  - 0.09-0.25 = Medium effect
  - > 0.25 = Large effect
- **Cross-validated R²** (CV R²) = more realistic estimate of real-world performance
- Gray reference lines at 1%, 5%, 10% variance explained

**Key Finding - Med 1:**
1. **Full Model (Academic + Non-Academic)**: R²=0.311 (31.1% variance explained!)
   - Best overall prediction
   - CV R²=0.287 ± 0.097 → stable, generalizable
   - RMSE=4.61 → average prediction error ~4.6 percentage points
   
2. **Academic Only**: R²=0.260 (26%)
   - GPA, Dal GPA, MCAT, Dal MCAT
   - Shows academic metrics do most of the heavy lifting
   
3. **Composite Scores Only**: R²=0.082 (8.2%)
   - Total Dal Score & Total Supp/SA/Disc
   - Simpler but less predictive
   
4. **Non-Academic Only**: R²=0.032 (3.2%)
   - MMI, CASPer, Supplemental, Essay, Discretion
   - Weakest standalone prediction

**Key Finding - Med 2:**
- Similar pattern but overall weaker prediction
- **Full Model**: R²=0.161 (16.1%)
- **Academic Only**: R²=0.124 (12.4%)
- **Non-Academic Only**: R²=0.017 (1.7%)

**Clinical Interpretation:**
- Academic admission variables (especially Dal MCAT) are 8x more predictive than non-academic variables
- Combining all variables improves prediction by ~5% over academic alone
- Non-academic variables add modest incremental validity

---

### 3. **Scatterplot Matrices**
*Files: `scatterplot_matrix_med_1_average.png` & `scatterplot_matrix_med_2_average.png`*

**What it shows:**
- Top 6 admission predictors plotted against outcome
- **Blue dots** = individual students
- **Red line** = best-fit regression line (average relationship)
- **Pink shading** = 95% confidence interval (uncertainty range)
- **Statistics box** (top-left of each plot):
  - r = correlation coefficient
  - R² = variance explained (r²)
  - p-value with significance stars
  - n = sample size

**How to interpret:**
- **Upward slope** = positive relationship (higher admission score → higher performance)
- **Tight clustering around red line** = stronger, more consistent relationship
- **Wide scatter** = lots of individual variability
- **Statistics box** gives quantitative strength

**Key Patterns - Med 1:**
1. **Dal MCAT (10)** plot:
   - Clear upward trend (r=0.478***)
   - Students scoring 8-10 on Dal MCAT typically score 68-78 in Med 1
   - Students scoring 3-5 typically score 60-72 → wide overlap but clear advantage
   
2. **GPA** plot:
   - Moderate upward trend (r=0.293***)
   - GPAs 3.7-4.0 → Med 1 averages 65-75
   - Shows more individual variability than Dal MCAT
   
3. **CASPer** plot:
   - Modest upward trend (r=0.105***)
   - Much wider scatter = weak predictor alone
   - Still statistically significant with large sample

4. **Supplemental/Essay** plots:
   - Nearly flat lines (r close to 0)
   - Non-significant relationships
   - Shows these don't predict academic performance well

**Clinical Interpretation:**
- Individual prediction is uncertain (wide scatter), but group-level trends exist
- No admission variable perfectly predicts performance (max R²=22.9%)
- Most students perform in 65-75 range regardless of admission scores
- Outliers exist: some low-admission-score students excel, some high-scorers struggle

---

## 📈 Statistical Summary Tables

### Correlation Tables (CSV files)
- `correlations_med_1_average.csv` & `correlations_med_2_average.csv`
- Contains exact values for all correlations shown in heatmaps
- Sorted by correlation strength
- Use for: Exact statistics, manuscript tables, further analysis

### Model Comparison Tables (CSV files)
- `model_comparison_med_1_average.csv` & `model_comparison_med_2_average.csv`
- Detailed model statistics: R², Adjusted R², RMSE, CV metrics
- Use for: Comparing model performance, reporting in papers

---

## 🎯 Key Takeaways for Specialists

### Predictive Strength Hierarchy (Med 1):
1. **Dal MCAT (10)**: r=0.478*** → 22.9% variance (strongest single predictor)
2. **GPA/Dal GPA (15)**: r=0.293*** → 8.6% variance
3. **Total Dal Score**: r=0.222*** → 4.9% variance  
4. **CASPer**: r=0.105*** → 1.1% variance (significant but small)
5. **MMI (40)**: r=0.099*** → 1.0% variance (significant but small)
6. **Short Answer/Essay**: r=0.075** → 0.6% variance (weak)
7. **MCAT, Supplemental, Discretion, Total Supp**: Not significant (r<0.05, p>0.05)

### Model Performance:
- **Best predictive model**: All 9 admission variables → R²=0.311 (31.1% for Med 1)
- **Academic variables alone**: R²=0.260 (26.0% for Med 1)
- **Non-academic variables alone**: R²=0.032 (3.2% for Med 1)

### Implications for Admissions:
1. **Academic metrics dominate**: 81% of predictable variance comes from academic variables
2. **Dal MCAT is king**: Standardized scaled MCAT (out of 10) is 5x stronger than raw MCAT
3. **Non-academic tools have marginal utility**: MMI, CASPer, essays add only ~5% incremental R²
4. **Holistic still important**: 69% of variance is unexplained → many unmeasured factors matter
5. **Med 2 harder to predict**: R² drops from 31% to 16%, suggesting different skills assessed

### Limitations:
- Correlations ≠ causation (selection effects, restriction of range in admitted students)
- Missing data for some variables reduces sample size
- Predictions are probabilistic, not deterministic (individuals vary widely)
- Results specific to this institution and time period

---

## 🔍 How to Use These Results

### For Admissions Committees:
- Prioritize Dal MCAT and GPA in holistic review (strongest evidence-based predictors)
- Recognize non-academic tools provide unique but limited predictive information
- Consider incremental validity when evaluating multiple data points
- Remember: 70% of variance is unexplained → don't over-rely on metrics alone

### For Researchers:
- Correlation tables = data for meta-analyses
- Model comparison = benchmark for validation studies
- Scatter plots = visual evidence for presentations
- Cross-validated R² = unbiased effect size estimates

### For Educators:
- Students with lower admission scores can succeed (wide scatter in plots)
- Consider additional support for students in lower quartiles of Dal MCAT/GPA
- Med 2 prediction is weaker → clinical/integration skills may differ from Med 1 foundations

---

## 📞 Questions About Visualizations?

**Common Questions:**

1. **Why is Dal MCAT (10) so much stronger than raw MCAT?**
   - Dal MCAT is a scaled/weighted version that may account for MCAT subscores and local norms
   - Demonstrates value of institutional-specific scaling

2. **Why are R² values "low" (e.g., 31%)?**
   - In educational/behavioral science, R²=0.10-0.30 is typical
   - Academic performance depends on many factors beyond admissions (motivation, study habits, personal life, etc.)
   - 31% is actually a strong effect in this context

3. **What's the difference between r and R²?**
   - r = correlation (-1 to +1), measures direction and strength
   - R² = variance explained (0 to 1), easier to interpret as "% of variation explained"
   - r²=0.10 means "10% of differences in performance are explained by this predictor"

4. **Why do some models have negative cross-validated R²?**
   - Indicates severe overfitting or instability
   - Often due to small sample size or multicollinearity
   - Use with caution - may not generalize well

5. **How do I report these findings?**
   - Example: "Dal MCAT demonstrated the strongest bivariate association with Med 1 performance (r=0.478, p<0.001, n=1304), explaining 22.9% of the variance. A full regression model including all 9 admission variables accounted for 31.1% of variance (Adjusted R²=0.305, cross-validated R²=0.287±0.097), with academic predictors contributing the majority of predictive power."

---

**Generated:** February 15, 2026  
**Analysis:** Admissions → Early Academic Performance  
**Data:** 1,403 students, 10 cohorts (2020-2029)  
**Script:** admissions_to_performance.py (corrected version)
