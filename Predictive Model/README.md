# Predictive Modeling Scripts

## Overview
This folder contains statistical analysis scripts for investigating predictive relationships between admissions variables and academic performance at Dalhousie Medical School.

## Research Questions Addressed

### 1. Admissions → Early Academic Performance
**Script:** `admissions_to_performance.py`

**Research Question:** Which admissions variables are associated with Med 1 and Med 2 averages? Do academic admissions measures explain early performance more strongly than non-academic measures?

**Analyses Performed:**
- Bivariate correlations between all admission variables and Med 1/2 averages
- Multiple regression models comparing:
  - Academic predictors only (GPA, MCAT)
  - Non-academic predictors only (MMI, CASPer, Essay, etc.)
  - Full model (academic + non-academic)
  - Composite scores only
- Relative importance analysis
- Cross-validated model performance

**Outputs:**
- Correlation tables (CSV)
- Model comparison tables (CSV)
- Correlation heatmaps (PNG)
- Model comparison bar charts (PNG)
- Scatterplot matrices showing top predictors (PNG)
- Comprehensive text summary report (TXT)

---

### 2. Cohort Stability Analysis
**Script:** `cohort_stability_analysis.py`

**Research Question:** To what extent do cohort effects contribute to variance in early academic outcomes after accounting for admissions variables?

**Analyses Performed:**
- Descriptive statistics by cohort (means, SDs, ranges)
- Intraclass Correlation Coefficient (ICC) - quantifies cohort-level variance
- Trend analysis - tests for systematic changes across cohorts over time
- Hierarchical model comparison - tests whether adding cohort improves prediction
- Variance decomposition visualization

**Outputs:**
- Descriptive statistics by cohort (CSV)
- ICC results (CSV) - shows % variance attributable to cohorts
- Trend analysis results (CSV) - linear trends over time
- Multi-level model comparison (CSV) - R² with/without cohort
- Cohort trends over time (PNG) - line plots with 95% CIs
- Variance decomposition chart (PNG) - between vs within cohort variance
- R² comparison chart (PNG) - impact of adding cohort to models
- Comprehensive text summary report (TXT)

---

## How to Run

### Prerequisites
Ensure you have the required Python packages installed:
```bash
pip install pandas numpy matplotlib seaborn scipy scikit-learn
```

### Running the Scripts

#### 1. Admissions to Performance Analysis
```bash
cd "Predictive Model"
python admissions_to_performance.py
```

**Expected runtime:** ~2-5 minutes depending on data size

**Output location:** `Predictive Model/Output/Admissions_to_Performance/`

#### 2. Cohort Stability Analysis
```bash
cd "Predictive Model"
python cohort_stability_analysis.py
```

**Expected runtime:** ~1-3 minutes depending on data size

**Output location:** `Predictive Model/Output/Cohort_Stability/`

---

## Data Requirements

Both scripts automatically load data from:
```
../Data/Main Data/Class of YYYY_scaled_ScholarshipsReport_export.csv
```

**Required columns:**
- **Admission variables:** GPA, Dal GPA, MCAT Total, Dal MCAT score (out of 10), Total MMI Score (out of 40), Supplemental Score (out of 20), Essay Score (out of 10), Discretionary Score (out of 5), Total Supp (Essay Score) (out of 35), Total Application Score (out of 100)
- **Outcome variables:** Med 1 Average, Med 2 Average
- **Optional for detailed analysis:** Individual course scores (Foundations Average, Host Defence Average, etc.)

---

## Interpreting Results

### Admissions to Performance

**Correlations:**
- **r > 0.3:** Moderate positive association
- **r > 0.5:** Strong positive association
- **p < 0.05:** Statistically significant

**Model R²:**
- **R² = 0.10:** Predictors explain 10% of variance
- **R² = 0.25:** Predictors explain 25% of variance (moderate)
- **R² = 0.50:** Predictors explain 50% of variance (strong)

**Key Comparisons:**
- Compare "Academic Only" vs "Non-Academic Only" R² to determine which category is more predictive
- Check "Full Model" R² to see if combining both adds value
- Compare "Composite Scores" R² to evaluate whether summary scores capture meaningful information

---

### Cohort Stability

**ICC (Intraclass Correlation Coefficient):**
- **ICC < 0.05:** Small cohort effect (< 5% of variance between cohorts)
- **ICC 0.05-0.10:** Medium cohort effect (5-10% of variance)
- **ICC > 0.10:** Large cohort effect (> 10% of variance)

**Practical Interpretation:**
- **Low ICC:** Outcomes primarily driven by individual student differences
- **High ICC:** Cohort-level factors (curriculum changes, admission policy shifts) meaningfully affect outcomes

**Trend Analysis:**
- **Significant positive trend:** Outcomes increasing over time (possible grade inflation)
- **Significant negative trend:** Outcomes decreasing over time (increasing rigor?)
- **Non-significant trend:** Stable outcomes across cohorts

**Model Comparison:**
- **Significant ΔR²:** Adding cohort to prediction model significantly improves fit
- **Non-significant ΔR²:** Admissions variables already capture most predictable variance

---

## Statistical Methods

### Admissions to Performance
- **Pearson correlation:** Bivariate associations
- **Multiple linear regression:** Multivariate prediction
- **Standardization:** All predictors z-scored for comparability
- **Cross-validation:** 5-fold CV to assess generalizability
- **Adjusted R²:** Penalizes for number of predictors

### Cohort Stability
- **ICC:** One-way random effects ANOVA to partition variance
- **F-test:** Tests significance of between-cohort variance
- **Linear regression:** Tests for linear trends across cohorts
- **Hierarchical regression:** Compares models with fixed effects only vs fixed + cohort effects
- **R² change test:** F-test for significance of adding cohort predictors

---

## Limitations & Future Directions

### Current Limitations
1. **Sample size:** Some cohorts may have smaller sample sizes affecting ICC precision
2. **Missing data:** Students with incomplete outcomes are excluded from analyses
3. **Simplified MLM:** True multi-level models (e.g., using `statsmodels` or `pymer4`) would provide more sophisticated variance decomposition
4. **Licensure data:** Currently missing MCCQE Part I scores for Questions 2 & 3

### Future Enhancements
1. **Add MCCQE data:** Enable full attenuation and mediation analyses (Questions 2 & 3)
2. **Advanced MLM:** Implement proper random intercepts/slopes models
3. **Non-linear relationships:** Test polynomial or spline terms
4. **Interaction effects:** Test whether predictive relationships vary by cohort or demographic groups
5. **Machine learning:** Implement random forests, gradient boosting for non-linear prediction
6. **Longitudinal tracking:** Follow individual students across Med 1, Med 2, and licensure

---

## Troubleshooting

**Error: "File not found"**
- Ensure you're running from the `Predictive Model` folder
- Check that data files exist in `../Data/Main Data/`

**Error: "Column not found"**
- Verify column names in your CSV files match expected names
- Check for extra spaces or different capitalization

**Warning: "Insufficient sample size"**
- Some analyses require minimum n (typically 20+)
- Check cohort sizes in descriptive statistics

**Low R² values:**
- Normal for human behavioral data
- R² of 0.10-0.25 is typical for admissions → performance relationships
- Focus on relative comparisons (academic vs non-academic) rather than absolute values

---

## Contact & Support

For questions about:
- **Statistical methods:** Review method documentation in script comments
- **Data issues:** Check source data files in `Data/Main Data/`
- **Results interpretation:** Refer to comprehensive text reports generated by each script

---

## Version History

**v1.0** (February 2026)
- Initial implementation
- Admissions to performance analysis
- Cohort stability analysis
- Automated visualization and reporting
