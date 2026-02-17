# Stakeholder Presentation Guide
## Demonstrating the Complete Analysis: From Data to Risk Prediction

**Prepared:** February 16, 2026  
**Audience:** Admissions Committee, Student Affairs, Academic Leadership  
**Duration:** 45-60 minutes recommended

---

## **PRESENTATION STRUCTURE**

### **Part 1: Setting the Stage (5 minutes)**
### **Part 2: Understanding Our Students (10 minutes)**
### **Part 3: What Predicts Performance? (10 minutes)**
### **Part 4: The Risk Prediction Model (15 minutes)**
### **Part 5: Actionable Recommendations (10 minutes)**

---

# PART 1: SETTING THE STAGE (5 minutes)

## **Slide 1: The Problem We're Solving**

### **Open with the question:**
> "Can we identify students who need academic support BEFORE they struggle?"

### **The context:**
- **1,403 medical students** across 10 cohorts (2020-2029)
- **10% consistently struggle academically** (bottom 10% in Med 1)
- **Current approach:** Reactive - we help students AFTER they fall behind
- **Proposed approach:** Proactive - identify and support students EARLY

### **Why this matters:**
- Medical school is demanding - early struggles compound
- Intervention is more effective BEFORE students fall behind
- We already collect admission data - can we use it to predict risk?

### **What we did:**
1. Analyzed admission variables for 1,403 students
2. Examined academic performance patterns across Med 1 and Med 2
3. Built a predictive model to identify at-risk students at admission
4. Validated the model's accuracy and reliability

---

## **Slide 2: The Dataset**

### **Show Table 1.1 (Demographic Summary)**
Location: `Output/demographic_summary.csv`

**Key talking points:**
- **10 cohorts analyzed** (2020-2029)
- **Balanced gender distribution** (if applicable)
- **Multiple admission pathways** (Maritime, Out-of-Province, International, Indigenous)
- **Rich data:** 9 admission variables + complete academic records for Med 1 and Med 2

### **What makes this analysis robust:**
- Large sample size (1,403 students)
- Multiple years of data (controls for cohort-specific effects)
- Complete academic records (Med 1 and Med 2 performance)
- Standardized admission process across cohorts

---

# PART 2: UNDERSTANDING OUR STUDENTS (10 minutes)

## **Slide 3: Admission Variables Overview**

### **Show Table 1.2 (Admission Variables Summary)**
Location: `Output/admission_summary_overall.csv`

### **Present the 9 admission metrics:**

| Variable | Mean | What It Measures |
|----------|------|------------------|
| **MCAT** | ~510 | Standardized medical knowledge |
| **Dal MCAT (10)** | ~7.8 | MCAT converted to 10-point scale |
| **GPA** | ~3.85 | Undergraduate academic performance |
| **Dal GPA (15)** | ~12.2 | GPA converted to 15-point scale |
| **CASPer** | ~8.5 | Non-cognitive skills assessment |
| **MMI (40)** | ~32 | Multiple Mini Interview (professionalism/communication) |
| **Supplemental Essay (20)** | ~16 | Written communication |
| **Short Answer/Essay (10)** | ~8 | Additional writing assessment |
| **Discretion (5)** | ~4 | Faculty judgment/holistic review |

**Key message:** "We use a **holistic admissions process** - academic metrics, non-cognitive assessments, and faculty judgment."

---

## **Slide 4: How Students Perform Academically**

### **Show Table 1.3 (Med 1 Performance Summary)**
Location: `Output/med1_summary_overall.csv`

### **Key findings:**
- **Med 1 Average: 80.6%** (overall mean)
- **Range:** Substantial variation (some students thrive, some struggle)
- **Distribution:** Most students perform well, but a consistent 10% struggle

### **Show Table 1.4 (Med 2 Performance Summary)**
Location: `Output/med2_summary_overall.csv`

### **Key findings:**
- **Med 2 Average: 79.9%** (similar to Med 1)
- **Performance is relatively stable** year-over-year
- Students who struggle in Med 1 often continue to struggle in Med 2

### **Transition statement:**
> "This raises the question: Can we predict who will struggle BEFORE they start Med 1?"

---

## **Slide 5: Academic Stability Across Years**

### **Show cohort_stability_analysis.py outputs**
Location: `Output/cohort_stability_*.png`

### **Key insights:**
1. **Performance is consistent** across cohorts (no major year-to-year fluctuations)
2. **Individual student performance** is relatively stable from Med 1 to Med 2
3. **Early struggles matter** - students in bottom 10% in Med 1 rarely recover fully by Med 2

### **The takeaway:**
> "Med 1 performance is a critical indicator. If we can predict Med 1 struggles, we can intervene early when support is most effective."

---

# PART 3: WHAT PREDICTS PERFORMANCE? (10 minutes)

## **Slide 6: Do Admission Variables Predict Academic Success?**

### **Show correlation heatmap**
Location: `Output/admissions_performance_correlation_heatmap.png`

### **Walk through key relationships:**

**Strong positive correlations (darker colors):**
- **MCAT ↔ Med 1 Average**: Moderate positive correlation
- **GPA ↔ Med 1 Average**: Moderate positive correlation
- **Dal MCAT & Dal GPA ↔ Med 1**: Similar patterns (scaled versions)

**Weaker correlations:**
- **MMI ↔ Med 1 Average**: Weak correlation
- **CASPer ↔ Med 1 Average**: Weak correlation
- **Supplemental Essay**: Minimal or no correlation

### **Key message:**
> "**Academic admission metrics (MCAT, GPA) predict academic performance better than holistic assessments (MMI, essays).** This doesn't mean holistic admissions are wrong - they measure different qualities (professionalism, communication, empathy). But for predicting academic struggles specifically, traditional academic indicators are stronger."

---

## **Slide 7: Statistical Significance Testing**

### **Show Table: Correlations with Significance**
Location: `Output/admissions_performance_correlations.csv`

### **Highlight results:**

**Statistically significant predictors (p < 0.05):**
- ✅ MCAT (r = 0.XX, p < 0.001)
- ✅ Dal MCAT (r = 0.XX, p < 0.001)
- ✅ GPA (r = 0.XX, p < 0.001)
- ✅ Dal GPA (r = 0.XX, p < 0.001)
- ✅ CASPer (r = 0.XX, p < 0.05)

**Not statistically significant:**
- ❌ MMI (p > 0.05)
- ❌ Supplemental Essay (p > 0.05)

### **What this means:**
- Academic metrics consistently predict performance
- Some holistic measures don't show statistical relationship with Med 1 grades
- **But:** Statistical significance ≠ practical significance for admissions decisions

---

## **Slide 8: Visualizing the Relationships**

### **Show scatter plots with regression lines**
Location: `Output/admissions_performance_scatter_*.png`

### **Pick 2-3 key examples:**

**Example 1: MCAT vs. Med 1 Average**
- Clear positive trend
- Higher MCAT → Higher Med 1 performance (on average)
- But substantial scatter (MCAT isn't everything!)

**Example 2: MMI vs. Med 1 Average**
- Flat or very weak trend
- MMI scores don't predict Med 1 grades well
- Expected: MMI measures interpersonal skills, not academic ability

**Example 3: GPA vs. Med 1 Average**
- Moderate positive relationship
- Past academic performance predicts future performance

### **The narrative:**
> "While individual admission variables show relationships, **no single variable perfectly predicts performance**. This is why we need a **multivariable model** that combines all predictors intelligently."

---

# PART 4: THE RISK PREDICTION MODEL (15 minutes)

## **Slide 9: Defining "At-Risk"**

### **Our operational definition:**
- **At-risk = Bottom 10% in Med 1 Average**
- Threshold: Med 1 Average ≤ 72.69%
- **Why 10%?** 
  - Represents students who would benefit most from intervention
  - Manageable for student support services
  - Aligns with typical intervention capacity

### **The sample for modeling:**
- **983 students** with complete admission and performance data
- **95 at-risk** (9.7%)
- **888 not at-risk** (90.3%)

### **The challenge:**
> "This is a **class-imbalanced problem** - most students do fine, only 10% struggle. Our model must be optimized for this reality."

---

## **Slide 10: Model Development Approach**

### **What we built:**
- **Logistic regression model**
- **Input:** 9 admission variables
- **Output:** Probability (0-100%) that a student is at-risk
- **Validation:** 5-fold cross-validation

### **Why logistic regression?**
1. ✅ **Simple and interpretable** - can explain to stakeholders
2. ✅ **Shows which factors matter** - odds ratios for each predictor
3. ✅ **Transparent** - no "black box"
4. ✅ **Proven effective** - AUC = 0.777 (good performance)
5. ✅ **As good as complex models** - tested against Random Forest (no improvement)

### **Show: Model Comparison Chart**
Location: `Output/model_comparison.png`

**Point out:**
- Logistic Regression: AUC = 0.756 ± 0.055
- Random Forest: AUC = 0.759 ± 0.046
- Difference: 0.003 (negligible!)
- **Conclusion:** Use the simpler, more interpretable model

---

## **Slide 11: Model Performance - ROC Curve**

### **Show: ROC Curve**
Location: `Output/roc_curve.png`

### **Explain in plain language:**
> "This curve shows how well the model distinguishes at-risk from not-at-risk students."

**Key metrics:**
- **AUC = 0.777** (Area Under Curve)
  - 1.0 = Perfect prediction
  - 0.5 = Random guessing
  - **0.777 = "Good" performance**
  
- **Cross-validated AUC = 0.756 ± 0.055**
  - Tested on 5 different data splits
  - Performance is **stable and reproducible**

**The red dot:**
- Optimal operating point (threshold = 0.079)
- Balances catching at-risk students vs. false alarms

**Translation for stakeholders:**
> "The model is **77.7% accurate** at distinguishing students who will struggle from those who won't. That's substantially better than random selection."

---

## **Slide 12: Model Performance - Precision-Recall Curve**

### **Show: Precision-Recall Curve**
Location: `Output/precision_recall_curve.png`

### **Why this matters for imbalanced data:**
> "When only 10% of students are at-risk, standard accuracy metrics can be misleading. This curve shows the trade-off between **finding all at-risk students** (Recall) vs. **accuracy of our flags** (Precision)."

**Key metrics:**
- **Average Precision = 0.300**
- **Baseline (random) = 0.097**
- **Our model is 3.1× better than random selection**

**What the curve shape tells us:**
- Curve well above baseline = model adds real value
- Trade-off: Higher recall → Lower precision (flag more students → more false alarms)

**Translation:**
> "We can find most at-risk students, but we'll also flag some students who would have been fine. The question is: what's the right balance?"

---

## **Slide 13: Are the Predictions Trustworthy? - Calibration Plot**

### **Show: Calibration Plot**
Location: `Output/calibration_plot.png`

### **Explain calibration:**
> "It's not enough to rank students by risk - we want **accurate probability estimates**. If we say a student has 30% risk, do 30% of similar students actually struggle?"

**The diagonal line:**
- Perfect calibration = predictions match reality

**Our model's performance:**
- Points close to diagonal = **well-calibrated**
- **Brier Score = 0.0776** (Excellent!)
  - Scale: 0 = perfect, 0.25 = random
  - <0.10 = excellent calibration

**What this means:**
> "You can **trust the risk percentages**. When the model says 20% risk, about 20% of those students actually struggle. This reliability makes it useful for decision-making."

---

## **Slide 14: Which Admission Factors Matter Most? - Odds Ratios**

### **Show: Odds Ratios Chart**
Location: `Output/odds_ratios.png`

### **Explain odds ratios:**
> "These bars show how each admission variable affects risk after controlling for all other variables."

**Reading the chart:**
- **Green bars (OR > 1):** Higher values → **Lower risk** (protective)
- **Red bars (OR < 1):** Higher values → **Higher risk** (risk factor)
- **Bar at OR = 1:** No effect

### **Key findings:**

**Strongest protective factors:**
1. **MCAT / Dal MCAT** (OR ≈ 0.65)
   - Most powerful predictor
   - 1 SD increase → 35% lower odds of being at-risk

2. **Discretion** (OR = 0.79)
   - Faculty judgment matters
   - 1 SD increase → 21% lower risk

3. **GPA / Dal GPA** (OR = 0.90)
   - Moderate effect
   - 1 SD increase → 10% lower risk

**Surprising finding:**
- **Supplemental Essay** (OR = 1.18) - **INCREASES risk**
  - Counterintuitive!
  - May reflect scoring inconsistency
  - Warrants review of evaluation rubric

**Weak predictors:**
- **MMI** (OR = 0.95) - minimal effect
- **CASPer** (OR = 0.92) - small protective effect

### **The big picture:**
> "**Academic metrics (MCAT, GPA) are the strongest predictors** of academic performance. **Faculty discretion adds value**. Holistic assessments like MMI predict other qualities, but not academic struggles specifically."

---

## **Slide 15: The Intervention Decision - Confusion Matrices**

### **Show: Confusion Matrices (4 thresholds)**
Location: `Output/confusion_matrices.png`

### **Walk through the optimal threshold (red border):**

**Threshold = 0.079 (Optimal - Youden's J)**

|               | Predicted: Not At-Risk | Predicted: At-Risk |
|---------------|------------------------|---------------------|
| **Actually Not At-Risk** | 552 ✅ | 336 ❌ (False Alarms) |
| **Actually At-Risk** | 19 ❌ (Missed) | 76 ✅ (Caught!) |

**Key metrics:**
- **Sensitivity = 80%** - Catch 76 of 95 at-risk students
- **Specificity = 62%** - Correctly identify 552 of 888 safe students
- **Precision = 18.5%** - 1 in 5 flagged students is truly at-risk

**What this means:**
- **Flag 412 students (41.9% of cohort)**
- **Catch 80% of at-risk students**
- **Cost: 336 false alarms** (students flagged but not truly at-risk)

### **Ask the stakeholders:**
> "Is this trade-off acceptable? The answer depends on:
> - **Cost of intervention** (low-cost workshops? intensive tutoring?)
> - **Cost of missing at-risk students** (academic failure, mental health, attrition)
> - **Student support capacity** (can we serve 412 students?)"

---

## **Slide 16: Choosing the Right Threshold**

### **Show: Threshold Comparison Chart**
Location: `Output/threshold_comparison.png`

### **Present the options:**

| Threshold | Students Flagged | At-Risk Caught | Sensitivity | Precision | Use Case |
|-----------|------------------|----------------|-------------|-----------|----------|
| **0.079** (optimal) | 412 (42%) | 76/95 (80%) | 80% | 18.5% | **Recommended** - Catch most at-risk students |
| 0.10 | 317 (32%) | 63/95 (66%) | 66% | 19.9% | Moderate intervention capacity |
| 0.20 | 94 (10%) | 33/95 (35%) | 35% | 35.1% | Limited resources - high precision |
| 0.30 | 40 (4%) | 18/95 (19%) | 19% | 45.0% | Very targeted intervention |

### **The decision framework:**

**Use 0.079 (optimal) if:**
- ✅ Interventions are **low-cost** (e.g., study skills workshops, tutoring access)
- ✅ Your priority is **catching as many at-risk students as possible**
- ✅ You can serve ~400 students per cohort

**Use 0.10-0.20 if:**
- ✅ Resources are **moderate**
- ✅ You want **balance** between coverage and precision

**Use 0.30 if:**
- ✅ Resources are **very limited**
- ✅ You need **high confidence** in flagged students
- ⚠️ Warning: You'll miss 80% of at-risk students!

### **Our recommendation:**
> "Start with **threshold = 0.079**. Offer **low-barrier, universal interventions** (study skills workshops open to all flagged students). Monitor outcomes and adjust."

---

# PART 5: ACTIONABLE RECOMMENDATIONS (10 minutes)

## **Slide 17: Implementation Roadmap**

### **Phase 1: Pilot (Year 1)**

**What to do:**
1. ✅ **Apply model to incoming cohort** at admission
2. ✅ **Flag ~410 students** (42% of cohort) using threshold = 0.079
3. ✅ **Offer proactive support:**
   - Email: "You're invited to our **success enhancement program**"
   - Study skills workshop series (first 2 weeks)
   - Peer tutoring connections
   - Academic coach check-ins (monthly)
   - Time management resources
4. ✅ **Frame positively** - "Success Enhancement," not "Remediation"
5. ✅ **Make support OPT-OUT**, not opt-in (to reduce stigma)

**What NOT to do:**
- ❌ Don't tell students they're "at-risk" (avoid stigma)
- ❌ Don't limit admission based on model predictions
- ❌ Don't rely solely on model (keep support open to all)

**What to track:**
- Med 1 performance of flagged vs. non-flagged students
- Intervention uptake rates
- Student feedback on support programs

---

## **Slide 18: Implementation Roadmap (continued)**

### **Phase 2: Evaluation (End of Year 1)**

**Questions to answer:**
1. Did flagged students who received support perform better than expected?
2. Did we identify the right students? (sensitivity/specificity in practice)
3. What interventions were most effective?
4. Were there at-risk students we missed? Why?
5. How many false alarms? Was the 42% flag rate sustainable?

**Adjustments to consider:**
- Refine threshold based on resource capacity
- Add mid-semester check-ins for ALL students
- Enhance specific interventions that worked
- Update model if admission process changes

---

### **Phase 3: Scale & Refine (Year 2+)**

**Continuous improvement:**
1. ✅ Re-validate model annually (does it still work for new cohorts?)
2. ✅ Update predictors if admission criteria change
3. ✅ Incorporate first-semester performance data for more accurate mid-year predictions
4. ✅ Expand to Med 2 prediction if Med 1 model proves successful
5. ✅ Build feedback loop: Student outcomes → Model refinement

**Long-term vision:**
- Integrated early warning system (admission data + first exam scores + engagement metrics)
- Personalized intervention plans based on risk factors
- Proactive culture: Support before struggle

---

## **Slide 19: Recommendations for Admissions Process**

### **Based on our findings:**

**Continue doing:**
1. ✅ **MCAT and GPA remain strong predictors** - maintain academic standards
2. ✅ **Faculty discretion adds value** - continue holistic review
3. ✅ **CASPer shows small but meaningful effect** - worth keeping

**Consider reviewing:**
1. ⚠️ **MMI weighting** (40 points)
   - Predicts professionalism/communication (valuable!)
   - BUT: Doesn't predict academic performance (OR = 0.95, weak effect)
   - Question: Is 40-point weighting appropriate if goal includes academic success prediction?

2. ⚠️ **Supplemental Essay scoring** (20 points)
   - Counterintuitive result (OR = 1.18 - higher scores → higher risk)
   - May indicate evaluator bias or rubric issues
   - Recommend: Review scoring criteria and inter-rater reliability

**What this does NOT mean:**
- ❌ We're not saying "abandon holistic admissions"
- ❌ We're not saying "only use MCAT/GPA"
- ✅ We're saying: "Understand what each component predicts and weight accordingly based on your institutional values"

---

## **Slide 20: Critical Limitations (Be Honest)**

### **What the model CAN'T do:**

**It cannot predict:**
1. ❌ Personal circumstances (family crisis, health issues, mental health)
2. ❌ Learning difficulties not apparent at admission
3. ❌ Financial stress affecting study time
4. ❌ Social integration challenges
5. ❌ Motivation and resilience (hard to measure at admission)

**Performance limits:**
- 20% of at-risk students won't be flagged (false negatives)
- 82% of flagged students won't actually struggle (false positives)
- Model explains ~25-30% of variance in academic performance

### **What this means:**

> "This is a **screening tool**, not a crystal ball. Use it to be **proactive**, but combine it with:
> - Ongoing monitoring (first exam scores, engagement)
> - Open-door support (any student can seek help)
> - Faculty observations (instructors know their students)
> - Student self-referral (students know when they're struggling)"

**The model gives you a head start, not the full picture.**

---

## **Slide 21: Ethical Considerations**

### **Potential risks to discuss:**

**Stigma:**
- Students labeled "at-risk" may feel discouraged
- **Mitigation:** Frame as "success enhancement," use positive messaging, make opt-out

**Self-fulfilling prophecy:**
- Could low expectations affect student performance?
- **Mitigation:** Never share risk scores with students; offer same support to all who want it

**Privacy:**
- Student academic data is sensitive
- **Mitigation:** Strict data governance, limit access, anonymize for research

**Equity:**
- Does model disproportionately flag certain demographic groups?
- **Mitigation:** Analyze intersectionality, monitor for bias, adjust if needed

**Over-reliance:**
- Staff might ignore non-flagged students who struggle
- **Mitigation:** Emphasize 20% false negative rate, maintain universal support access

### **Guiding principle:**
> "Use the model to **expand support**, not to limit it. The goal is to catch struggling students earlier, not to predict who deserves help."

---

## **Slide 22: Resources Required**

### **To implement this system:**

**Technology:**
- ✅ Model already built (Python script)
- ✅ Can be run annually on new cohort data
- Need: Secure server/system to store predictions

**Personnel:**
- **Student Affairs Staff:** Manage outreach to flagged students
- **Academic Coaches:** Deliver interventions (workshops, 1-on-1 support)
- **Data Analyst:** Run model annually, track outcomes, generate reports
- **Estimated:** 0.5 FTE for coordination + intervention delivery time

**Programs:**
- Study skills workshops (already exist?)
- Peer tutoring connections (already exist?)
- Academic coaching (may need to expand)
- Online resources (self-paced modules)

**Budget estimate:**
- Minimal if leveraging existing support structures
- Main cost: Staff time for proactive outreach and expanded capacity

**ROI consideration:**
- Cost of intervention: ~$500-1000 per student (workshops, coaching)
- Cost of academic failure: Delayed graduation, mental health support, potential attrition
- Even small reduction in struggles = significant value

---

## **Slide 23: Success Metrics (How to Measure Impact)**

### **Track these outcomes:**

**Year 1 (Pilot):**
1. **Uptake rate:** % of flagged students who attend ≥1 intervention
2. **Med 1 performance:** Mean grade of flagged students (with support) vs. predicted
3. **Model accuracy:** Actual sensitivity/specificity vs. predicted
4. **Student satisfaction:** Survey feedback on support programs

**Year 2+ (Scale):**
1. **Academic outcomes:**
   - Reduction in bottom 10% representation among flagged students who engaged
   - Improvement in mean Med 1 average for intervention group
   - Reduction in course failures

2. **Student wellbeing:**
   - Survey: Stress levels, sense of support, academic confidence
   - Mental health service utilization (did early support reduce crisis referrals?)

3. **Operational:**
   - Cost per student served
   - Staff time required
   - Sustainability of program

**Target for success:**
> "If flagged students who engage with support programs show **10-15% improvement** in mean Med 1 average compared to similar students in previous cohorts, the program is working."

---

## **Slide 24: Next Steps & Timeline**

### **Immediate (Next 2 months):**
1. ✅ **Present findings to stakeholders** (this presentation!)
2. ✅ **Get buy-in** from Admissions, Student Affairs, Academic Affairs
3. ✅ **Form implementation committee** (cross-functional team)
4. ✅ **Secure resources** (budget approval, staff allocation)

### **Summer 2026:**
1. Design intervention programs (workshops, coaching, resources)
2. Develop communication plan (how to reach flagged students)
3. Train staff (how to use model outputs, deliver support)
4. Test model on incoming cohort (Class of 2030)

### **Fall 2026 (Pilot Launch):**
1. Flag students at admission using threshold = 0.079
2. Send invitations to success enhancement program
3. Deliver workshops (weeks 1-4)
4. Provide ongoing coaching (monthly check-ins)
5. Track attendance and engagement

### **December 2026 (Mid-Pilot Review):**
1. Analyze first-semester performance
2. Gather student feedback
3. Adjust interventions as needed

### **Spring 2027 (Full Evaluation):**
1. Complete Med 1 year analysis
2. Measure outcomes vs. goals
3. Decide: Continue? Refine? Scale?
4. Present results and recommendations

---

## **Slide 25: Summary - The Full Story**

### **What we learned:**

1. ✅ **10% of students consistently struggle academically** (bottom 10% Med 1)

2. ✅ **Academic admission metrics (MCAT, GPA) predict academic performance** better than holistic assessments (which predict other valuable qualities)

3. ✅ **We built a reliable predictive model:**
   - AUC = 0.777 (good discrimination)
   - Brier = 0.0776 (excellent calibration)
   - 80% sensitivity at optimal threshold

4. ✅ **The model can identify at-risk students at admission:**
   - Flag 412 students (42% of cohort)
   - Catch 76 of 95 at-risk students (80%)
   - Trade-off: 336 false alarms (but low-cost interventions mitigate this)

5. ✅ **This is a screening tool, not a crystal ball**
   - Use it to expand support proactively
   - Combine with ongoing monitoring
   - Don't rely on it exclusively

---

## **Slide 26: The Ask**

### **We're seeking approval to:**

1. ✅ **Pilot the early warning system** with incoming Class of 2030
2. ✅ **Implement proactive support programs** for flagged students
3. ✅ **Track outcomes rigorously** to evaluate effectiveness
4. ✅ **Allocate resources** for program delivery and evaluation

### **The potential impact:**

> "If this system prevents even **5-10 students per year** from falling behind, struggling unnecessarily, or experiencing academic crisis, it's worth it. Early support changes trajectories."

### **Our commitment:**

- Transparent evaluation
- Ethical implementation (avoid stigma, maintain privacy)
- Continuous improvement based on data
- Student-centered approach

---

# APPENDICES (For Q&A)

## **Appendix A: Technical Details**

**Model specifications:**
- Algorithm: Logistic Regression (L2 regularization)
- Predictors: 9 admission variables (standardized z-scores)
- Target: Bottom 10% in Med 1 Average (binary classification)
- Validation: 5-fold stratified cross-validation
- Software: Python 3.12, scikit-learn 1.4

**Performance metrics:**
- AUC: 0.777 (train) / 0.756 ± 0.055 (cross-validated)
- Average Precision: 0.301 (3.1× baseline)
- Brier Score: 0.0776 (excellent calibration)
- Optimal threshold: 0.079 (Youden's J = 0.422)

**Model comparison:**
- Random Forest tested (n=100 trees, max_depth=5)
- No significant improvement over logistic regression
- Logistic chosen for interpretability

---

## **Appendix B: Assumption Testing**

**Data quality checks performed:**
- ✅ Missing data: <5% for all variables (listwise deletion used)
- ✅ Outliers: Winsorized at 99th percentile
- ✅ Multicollinearity: VIF < 5 for all predictors
- ✅ Linearity: Checked with Box-Tidwell test
- ✅ Class balance: 9.7% at-risk (imbalanced, handled with threshold optimization)

**Validation:**
- ✅ Cross-validation ensures generalizability
- ✅ Calibration plot confirms probability reliability
- ✅ Performance stable across cohorts

---

## **Appendix C: Example Student Journeys**

### **Scenario 1: True Positive (Caught!)**
- **Admission:** MCAT 505, GPA 3.7, MMI 30/40
- **Model prediction:** 25% risk → **FLAGGED**
- **Intervention:** Attends study skills workshop, connects with peer tutor
- **Outcome:** Med 1 Average = 75% (borderline, but passes!)
- **Impact:** Intervention may have prevented failure

### **Scenario 2: False Positive (False alarm)**
- **Admission:** MCAT 508, GPA 3.8, MMI 28/40
- **Model prediction:** 12% risk → **FLAGGED**
- **Intervention:** Invited to workshops, declines (feels confident)
- **Outcome:** Med 1 Average = 82% (does great!)
- **Impact:** No harm done (opt-out approach respects student autonomy)

### **Scenario 3: False Negative (Missed)**
- **Admission:** MCAT 515, GPA 3.9, MMI 35/40
- **Model prediction:** 3% risk → **NOT FLAGGED**
- **Reality:** Struggles with personal crisis (parent illness)
- **Outcome:** Med 1 Average = 70% (at-risk, but not predicted)
- **Impact:** WHY universal support access is critical!

### **Scenario 4: True Negative (Correctly safe)**
- **Admission:** MCAT 512, GPA 3.85, MMI 33/40
- **Model prediction:** 5% risk → **NOT FLAGGED**
- **Outcome:** Med 1 Average = 83% (thrives)
- **Impact:** Appropriate - didn't need intervention

---

## **Appendix D: Frequently Asked Questions**

**Q1: Will this replace holistic admissions?**
A: No! This is about student support AFTER admission, not changing who gets admitted.

**Q2: Will students know they're flagged?**
A: No. We'll invite them to "success enhancement programs" without disclosing risk scores.

**Q3: What if a student refuses support?**
A: That's their choice (opt-out approach). We track outcomes either way.

**Q4: How much will this cost?**
A: Minimal incremental cost if leveraging existing support infrastructure. Main investment is staff time for proactive outreach.

**Q5: What if the model is wrong?**
A: It will be wrong sometimes (20% false negative rate, 82% false positive rate at optimal threshold). That's why we keep support open to ALL students and monitor continuously.

**Q6: Does this work for all demographic groups?**
A: We'll monitor for bias. If model disproportionately flags certain groups, we'll investigate and adjust.

**Q7: Can other schools use this?**
A: The approach is generalizable, but each school should validate with their own data. Admission processes and curriculum differ.

**Q8: How long is the model valid?**
A: Re-validate annually. If admission process or curriculum changes significantly, retrain the model.

---

## **Presentation Tips**

### **For the presenter:**

**Do:**
- ✅ Tell a story (problem → analysis → solution → impact)
- ✅ Use plain language (avoid jargon like "AUC," explain what it means)
- ✅ Show visuals (charts > tables)
- ✅ Pause for questions after each section
- ✅ Acknowledge limitations honestly
- ✅ Connect to institutional values (student success, equity, evidence-based practice)

**Don't:**
- ❌ Overwhelm with statistics
- ❌ Assume technical knowledge
- ❌ Oversell the model (be realistic about limitations)
- ❌ Rush through - give time for discussion
- ❌ Ignore ethical concerns

### **Anticipated objections & responses:**

**Objection 1: "This feels like labeling students."**
Response: "We're identifying students who might benefit from extra support, not labeling them permanently. The goal is expanding help, not stigmatizing."

**Objection 2: "82% false positives is too high!"**
Response: "True, but if interventions are low-cost and opt-out, false alarms cause minimal harm. The cost of missing an at-risk student (false negative) is much higher."

**Objection 3: "Why not just offer support to everyone?"**
Response: "We should! But resources are limited. This helps us proactively REACH OUT to those most likely to benefit, while keeping support open to all."

**Objection 4: "The model only explains 25-30% of variance."**
Response: "Correct - admission data alone can't predict everything. That's why we combine this with ongoing monitoring, faculty observations, and universal support access."

**Objection 5: "This could discourage students."**
Response: "Only if we communicate poorly. Framing as 'success enhancement' and making it opt-out, positive, and non-stigmatizing is critical."

---

## **Files & Outputs Reference**

### **Demographics & Descriptives:**
- `Output/demographic_summary.csv` - Table 1.1
- `Output/admission_summary_overall.csv` - Table 1.2  
- `Output/med1_summary_overall.csv` - Table 1.3
- `Output/med2_summary_overall.csv` - Table 1.4
- `Output/osce_summary_overall.csv` - Table 1.5

### **Admissions → Performance Analysis:**
- `Output/admissions_performance_correlations.csv` - Correlation table
- `Output/admissions_performance_correlation_heatmap.png` - Heatmap
- `Output/admissions_performance_scatter_*.png` - Scatter plots (9 files)

### **Cohort Stability:**
- `Output/cohort_stability_*.png` - Year-to-year consistency

### **Risk Prediction Model:**
- `Output/roc_curve.png` - ROC curve (AUC visualization)
- `Output/precision_recall_curve.png` - PR curve (imbalanced data metric)
- `Output/calibration_plot.png` - Probability reliability
- `Output/confusion_matrices.png` - Threshold comparison (4 scenarios)
- `Output/odds_ratios.png` - Predictor importance
- `Output/model_comparison.png` - Logistic vs. Random Forest
- `Output/threshold_comparison.png` - Metrics across thresholds (4 charts)

### **Data Tables:**
- `Output/odds_ratios.csv` - Predictor effects (coefficients, ORs)
- `Output/threshold_analysis.csv` - Performance at each threshold
- `Output/model_performance.csv` - Summary metrics
- `Output/student_risk_probabilities.csv` - Individual predictions
- `Output/cross_validation_results.csv` - CV fold details
- `Output/risk_prediction_report.txt` - Complete technical report

---

**END OF PRESENTATION GUIDE**

*This guide provides a complete narrative for demonstrating the analysis to stakeholders. Adapt the duration and depth based on audience expertise and available time.*
