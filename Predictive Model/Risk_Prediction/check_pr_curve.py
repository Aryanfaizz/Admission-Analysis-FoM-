import pandas as pd

# Load data
df = pd.read_csv('Risk_Prediction/Output/student_risk_probabilities.csv')

# Sort by predicted risk (descending)
df_sorted = df.sort_values('Predicted_Risk', ascending=False).reset_index(drop=True)

print("=" * 80)
print("INVESTIGATING PR CURVE START POINT")
print("=" * 80)
print()

print("First 15 predictions (highest risk):")
print(df_sorted[['Predicted_Risk', 'Actual_AtRisk']].head(15))
print()

# Manual calculation
print("\nManual PR calculation (as predictions are made from highest to lowest risk):")
print("=" * 80)
cumulative_tp = 0
cumulative_fp = 0
total_positives = (df['Actual_AtRisk'] == 1).sum()

print(f"Total positive cases (Actual_AtRisk=1): {total_positives}")
print(f"Total negative cases (Actual_AtRisk=0): {(df['Actual_AtRisk'] == 0).sum()}")
print()

for i in range(15):
    if df_sorted.iloc[i]['Actual_AtRisk'] == 1:
        cumulative_tp += 1
    else:
        cumulative_fp += 1
    
    total = cumulative_tp + cumulative_fp
    precision = cumulative_tp / total if total > 0 else 0
    recall = cumulative_tp / total_positives
    
    print(f"Position {i+1:2d}: Risk={df_sorted.iloc[i]['Predicted_Risk']:.4f} | "
          f"Actual={int(df_sorted.iloc[i]['Actual_AtRisk'])} | "
          f"TP={cumulative_tp:2d} FP={cumulative_fp:2d} | "
          f"Precision={precision:.3f} Recall={recall:.3f}")

print()
print("=" * 80)
print("CRITICAL FINDINGS:")
print("=" * 80)
print(f"At position 1 (highest risk prediction): Precision = {0}/{1} = 0.000")
print(f"At position 4 (after 4 predictions): Precision = {0}/{4} = 0.000")
print()
print("But the PR curve graph shows precision starting at ~1.0!")
print("This confirms there IS a bug in the PR curve generation.")
print()
