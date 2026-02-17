import pandas as pd
import sys
sys.path.append('.')

# Import sklearn
try:
    from sklearn.metrics import precision_recall_curve
    
    # Load data
    df = pd.read_csv('Risk_Prediction/Output/student_risk_probabilities.csv')
    
    # Get PR curve from sklearn
    precision, recall, thresholds = precision_recall_curve(
        df['Actual_AtRisk'], 
        df['Predicted_Risk']
    )
    
    print("=" * 80)
    print("sklearn precision_recall_curve ARRAY ANALYSIS")
    print("=" * 80)
    print(f"\nArray lengths:")
    print(f"  Precision: {len(precision)}")
    print(f"  Recall: {len(recall)}")
    print(f"  Thresholds: {len(thresholds)}")
    print()
    
    print("First 10 points (start of curve):")
    for i in range(min(10, len(precision))):
        thresh_str = f"{thresholds[i]:.4f}" if i < len(thresholds) else "N/A"
        print(f"  [{i}] Recall={recall[i]:.4f}, Precision={precision[i]:.4f}, Threshold={thresh_str}")
    
    print()
    print("Last 10 points (end of curve):")
    for i in range(max(0, len(precision)-10), len(precision)):
        thresh_str = f"{thresholds[i]:.4f}" if i < len(thresholds) else "N/A"
        print(f"  [{i}] Recall={recall[i]:.4f}, Precision={precision[i]:.4f}, Threshold={thresh_str}")
    
    print()
    print("=" * 80)
    print("ANALYSIS:")
    print(f"sklearn adds artificial point at END: (recall={recall[-1]:.4f}, precision={precision[-1]:.4f})")
    print(f"This is the point that makes curve start at top-left in typical plots.")
    print(f"When plotting with recall on x-axis, this appears as the leftmost point.")
    print()
    print("The FIX: Skip the last point when plotting!")
    print("  Use: ax.plot(recall[:-1], precision[:-1], ...)")
    print("=" * 80)
    
except ImportError:
    print("ERROR: sklearn not available in this Python environment")
    print("This diagnostic requires sklearn to be installed")
