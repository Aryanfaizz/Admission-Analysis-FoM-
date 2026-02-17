"""
OSCE 3 & 4 Analysis Script
Analyzes OSCE 3 and OSCE 4 performance and calculates mean and standard deviation.

Courses analyzed:
- OSCE 3 (Phase 3): Uses "Phase 3 OSCE Exam"
- OSCE 4 (Phase 4): Uses "Phase 4 OSCE Exam"

Only non-blank values are included in calculations.
Handles different column structures across years (2020-2029).
"""

import pandas as pd
import numpy as np
import os


def get_class_files():
    """
    Automatically find all 'Class of ____' files in the Main Data folder.

    Returns:
        list: List of tuples (file_path, year) for each class file found
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_data_dir = os.path.join(script_dir, "Data", "Main Data")
    
    if not os.path.exists(main_data_dir):
        raise FileNotFoundError(f"Main Data directory not found: {main_data_dir}")
    
    class_files = []
    
    # Find all files starting with "Class of "
    for filename in os.listdir(main_data_dir):
        if filename.startswith("Class of ") and filename.endswith(".csv"):
            # Extract year from filename (e.g., "Class of 2027_..." -> "2027")
            try:
                year = filename.split("Class of ")[1].split("_")[0].split(".")[0]
                file_path = os.path.join(main_data_dir, filename)
                class_files.append((file_path, year))
            except:
                print(f"⚠ Warning: Could not extract year from filename: {filename}")
    
    # Sort by year
    class_files.sort(key=lambda x: x[1])
    
    return class_files


def load_data(filepath):
    """
    Load data from CSV file.

    Args:
        filepath (str): Path to the CSV file

    Returns:
        pd.DataFrame: Loaded data
    """
    try:
        df = pd.read_csv(filepath)
        print(f"\n✓ Successfully loaded {len(df)} records from {os.path.basename(filepath)}")
        return df
    except Exception as e:
        raise Exception(f"Error loading data: {str(e)}")


def map_osce_columns(df):
    """
    Map OSCE 3 & 4 columns.
    Handles different column structures across years (2020-2029).

    Returns:
        dict: Mapping of course names to actual column names
    """
    # Define expected OSCE columns
    expected_columns = {
        # Phase 3 OSCE
        'Phase 3 OSCE Exam': ['Phase 3 OSCE Exam', 'Phase 3 OSCE', 'OSCE 3 Exam', 'OSCE 3'],
        
        # Phase 4 OSCE
        'Phase 4 OSCE Exam': ['Phase 4 OSCE Exam', 'Phase 4 OSCE', 'OSCE 4 Exam', 'OSCE 4']
    }
    
    column_mapping = {}
    
    print("\n🔍 COLUMN MAPPING - OSCE 3 & 4")
    print("─" * 80)
    
    for expected_col, alternatives in expected_columns.items():
        found = False
        for alt in alternatives:
            if alt in df.columns:
                column_mapping[expected_col] = alt
                if alt == expected_col:
                    print(f"✓ {expected_col}")
                else:
                    print(f"✓ {expected_col} → '{alt}'")
                found = True
                break
        
        if not found:
            print(f"⚠ {expected_col} - NOT FOUND (may not exist for this year)")
    
    print("─" * 80)
    
    return column_mapping


def calculate_osce_stats(df, column_mapping):
    """
    Calculate statistics for OSCE 3 & 4.
    Only counts non-blank values.

    Args:
        df (pd.DataFrame): Input dataframe
        column_mapping (dict): Mapping of expected to actual column names

    Returns:
        dict: OSCE statistics (course_name: "m=XX (sd=XX)")
    """
    stats = {}
    
    # 1. OSCE 3 (Phase 3): Use Exam
    osce3_col = column_mapping.get('Phase 3 OSCE Exam')
    if osce3_col and osce3_col in df.columns:
        values = pd.to_numeric(df[osce3_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  OSCE 3 (Phase 3): n={count}, using '{osce3_col}'")
            stats['OSCE 3 (Phase 3)'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 2. OSCE 4 (Phase 4): Use Exam
    osce4_col = column_mapping.get('Phase 4 OSCE Exam')
    if osce4_col and osce4_col in df.columns:
        values = pd.to_numeric(df[osce4_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  OSCE 4 (Phase 4): n={count}, using '{osce4_col}'")
            stats['OSCE 4 (Phase 4)'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    return stats


def display_results(stats):
    """
    Display the OSCE 3 & 4 statistics in a formatted table.

    Args:
        stats (dict): OSCE statistics (course_name: "m=XX (sd=XX)")
    """
    print("\n" + "=" * 100)
    print("  OSCE 3 & 4 - STATISTICAL SUMMARY")
    print("=" * 100)
    
    for course_name, stat_value in stats.items():
        print(f"\n📋 {course_name:40s} : {stat_value}")
    
    print("\n" + "=" * 100)


def export_to_csv(stats, output_dir, year=None):
    """
    Export OSCE 3 & 4 statistics to CSV file.

    Args:
        stats (dict): OSCE statistics (course_name: "m=XX (sd=XX)")
        output_dir (str): Directory to save the output file
        year (str): Year for filename

    Returns:
        str: Path to the exported file
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Prepare data for CSV
    rows = []
    
    for course_name, stat_value in stats.items():
        rows.append({
            'Course': course_name,
            'Statistics': stat_value
        })
    
    df = pd.DataFrame(rows)
    
    # Generate filename
    if year:
        filename = f"{year}_osce3-4_summary.csv"
    else:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_osce3-4_summary.csv"
    
    filepath = os.path.join(output_dir, filename)
    
    df.to_csv(filepath, index=False)
    print(f"\n✓ Results exported to: {filepath}")
    
    return filepath


def main():
    """
    Main function to orchestrate the OSCE 3 & 4 analysis workflow.
    Automatically processes all 'Class of ____' files from Main Data folder.
    """
    print("\n" + "=" * 100)
    print("  OSCE 3 & 4 ANALYSIS TOOL")
    print("  Automated Year-by-Year Processing")
    print("=" * 100)
    
    try:
        # Get all class files
        print("\n📂 Scanning Main Data folder for Class files...")
        class_files = get_class_files()
        
        if not class_files:
            print("\n✗ No 'Class of ____' files found in Data/Main Data/")
            return
        
        print(f"\n✓ Found {len(class_files)} class files to process:")
        for file_path, year in class_files:
            print(f"  - {os.path.basename(file_path)} → Year: {year}")
        
        # Prepare output directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(script_dir, "Data", "OSCE 3-4")
        os.makedirs(output_dir, exist_ok=True)
        
        # Process each file
        print("\n" + "=" * 100)
        for file_path, year in class_files:
            print(f"\n📊 Processing: Class of {year}")
            print("─" * 100)
            
            # Load data
            df = load_data(file_path)
            
            # Map columns
            column_mapping = map_osce_columns(df)
            
            # Calculate OSCE statistics
            stats = calculate_osce_stats(df, column_mapping)
            
            # Show if any OSCEs were skipped
            expected_osces = ['OSCE 3 (Phase 3)', 'OSCE 4 (Phase 4)']
            missing_osces = [c for c in expected_osces if c not in stats]
            if missing_osces:
                print(f"\n⚠ Skipped OSCEs (no data): {', '.join(missing_osces)}")
            
            # Display results
            display_results(stats)
            
            # Export to CSV
            output_path = export_to_csv(stats, output_dir, year)
            print(f"\n✓ Exported: {os.path.basename(output_path)}")
        
        print("\n" + "=" * 100)
        print("\n✓ All files processed successfully!")
        print(f"\n📁 Output directory: {output_dir}")
    
    except FileNotFoundError as e:
        print(f"\n✗ {e}")
    except Exception as e:
        print(f"\n✗ An error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
