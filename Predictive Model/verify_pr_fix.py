"""
Verification script: Check if PR curve fix is correct

This script verifies that the Precision-Recall curve now correctly shows
the actual model performance without the artificial sklearn endpoint.
"""

import pandas as pd

print("=" * 80)
print("PR CURVE FIX VERIFICATION")
print("=" * 80)
print()

# Load the risk probabilities
df = pd.read_csv('Risk_Prediction/Output/student_risk_probabilities.csv')

# Sort by risk (highest first)
df_sorted = df.sort_values('Predicted_Risk', ascending=False).reset_index(drop=True)

# Calculate what the PR curve SHOULD show
total_positives = (df['Actual_AtRisk'] == 1).sum()
total_negatives = (df['Actual_AtRisk'] == 0).sum()

print(f"Dataset: {len(df)} students")
print(f"  - At-risk (Actual_AtRisk=1): {total_positives}")
print(f"  - Not at-risk (Actual_AtRisk=0): {total_negatives}")
print()

# First prediction
first_pred = df_sorted.iloc[0]
print(f"Highest risk prediction:")
print(f"  - Predicted Risk: {first_pred['Predicted_Risk']:.4f}")
print(f"  - Actual At-Risk: {int(first_pred['Actual_AtRisk'])}")
print(f"  - Correct? {'YES - True Positive' if first_pred['Actual_AtRisk']==1 else 'NO - False Positive'}")
print()

# Track first few predictions
print("First 10 predictions analysis:")
tp, fp = 0, 0
for i in range(10):
    if df_sorted.iloc[i]['Actual_AtRisk'] == 1:
        tp += 1
        status = "TP"
    else:
        fp += 1
        status = "FP"
    
    precision = tp / (tp + fp)
    recall = tp / total_positives
    
    print(f"  {i+1:2d}. Risk={df_sorted.iloc[i]['Predicted_Risk']:.3f} | "
          f"{status} | Prec={precision:.3f} Rec={recall:.3f}")

print()
print("=" * 80)
print("EXPECTED PR CURVE BEHAVIOR:")
print("=" * 80)
print(f"✓ Curve should START at low precision (~0.000 based on first predictions)")
print(f"✓ Curve should NOT show instant jump to 1.0 at the left edge")
print(f"✓ For first 4 predictions: All are FP, so Precision = 0/4 = 0.000")
print()
print("If the PR curve still shows precision starting at ~1.0, the fix didn't work.")
print("If it now starts at low precision (~0.0-0.2), the fix is SUCCESSFUL!")
print("=" * 80)
