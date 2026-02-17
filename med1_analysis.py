"""
Med 1 Courses Analysis Script
Analyzes Med 1 course performance and calculates mean and standard deviation.

Courses analyzed (with column priority):
- Foundations: Tries "Foundations Average" first, falls back to "Foundations Exam"
- Host Defence: Uses "Host Defence Exam" (with "Host Defence Deferred Exam" for blank cells)
- Pro Comp 1: Uses "Pro Comp 1 Exam" (falls back to 3 "Pro Comp 1 Deferred Exam" columns for blank cells)
- Metabolism 1: Tries "Metabolism 1 Average" first, falls back to "Metabolism 1 Exam"
- Human Development: Tries "Human Development Average" first, falls back to "Human Development Exam"
- OSCE 1: Uses "Skilled Clinician 1 Exam"
- Med 1 Average: Uses "Med 1 Average" (overall average)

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


def map_med1_columns(df):
    """
    Map Med 1 course columns.
    Priority: Average columns first, then Exam columns.
    Handles different column structures across years (2020-2029).

    Returns:
        dict: Mapping of course names to actual column names
    """
    # Define expected Med 1 columns with priority order
    # For each course, we try Average first, then fall back to Exam
    expected_columns = {
        # Foundations: Average (2027-2029) or Exam (all years)
        'Foundations Average': ['Foundations Average'],
        'Foundations Exam': ['Foundations Exam'],
        
        # Host Defence: Only Exam available (no Average column exists)
        'Host Defence Exam': ['Host Defence Exam', 'Host Defense Exam'],
        'Host Defence Deferred Exam': ['Host Defence Deferred Exam', 'Host Defense Deferred Exam'],
        
        # Pro Comp 1: Only Exam available (no Average column exists)
        'Pro Comp 1 Exam': ['Pro Comp 1 Exam', 'ProComp 1 Exam'],
        'Pro Comp 1 Deferred Exam': ['Pro Comp 1 Deferred Exam', 'ProComp 1 Deferred Exam'],
        'Pro Comp 1 Deferred Exam.1': ['Pro Comp 1 Deferred Exam.1'],
        'Pro Comp 1 Deferred Exam.2': ['Pro Comp 1 Deferred Exam.2'],
        
        # Metabolism 1: Average (2020-2028) or Exam fallback
        'Metabolism 1 Average': ['Metabolism 1 Average', 'Metabolism I Average'],
        'Metabolism 1 Exam': ['Metabolism 1 Exam', 'Metabolism I Exam'],
        
        # Human Development: Average (2020-2028) or Exam fallback
        'Human Development Average': ['Human Development Average', 'Human Dev Average'],
        'Human Development Exam': ['Human Development Exam', 'Human Dev Exam'],
        
        # OSCE 1: Only Exam available (no Average column exists)
        'Skilled Clinician 1 Exam': ['Skilled Clinician 1 Exam', 'OSCE 1', 'OSCE 1 Exam'],
        
        # Overall Med 1 Average
        'Med 1 Average': ['Med 1 Average', 'Med1 Average', 'Medicine 1 Average']
    }
    
    column_mapping = {}
    
    print("\n🔍 COLUMN MAPPING - Med 1 Courses")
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
            # Don't warn about optional deferred/fallback columns
            if '.1' not in expected_col and '.2' not in expected_col:
                if expected_col not in ['Foundations Exam', 'Metabolism 1 Exam', 'Human Development Exam', 'Host Defence Deferred Exam', 'Pro Comp 1 Deferred Exam']:
                    print(f"⚠ {expected_col} - NOT FOUND (may try fallback)")
    
    print("─" * 80)
    
    return column_mapping


def calculate_course_stats(df, column_mapping):
    """
    Calculate statistics for Med 1 courses.
    Priority for each course:
    - Foundations: Try Average first, fall back to Exam
    - Host Defence: Use Exam (with deferred fallback for blank cells)
    - Metabolism 1: Try Average first, fall back to Exam
    - Human Development: Try Average first, fall back to Exam
    - Pro Comp 1: Use Exam (with deferred fallback for blank cells)
    - OSCE 1: Use Exam only
    - Med 1 Average: Use Average
    
    Only counts non-blank values.

    Args:
        df (pd.DataFrame): Input dataframe
        column_mapping (dict): Mapping of expected to actual column names

    Returns:
        dict: Course statistics (course_name: "m=XX (sd=XX)")
    """
    stats = {}
    
    # 1. Foundations: Try Average first, fall back to Exam
    foundations_col = column_mapping.get('Foundations Average') or column_mapping.get('Foundations Exam')
    if foundations_col and foundations_col in df.columns:
        values = pd.to_numeric(df[foundations_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Foundations: n={count}, using '{foundations_col}'")
            stats['Foundations'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 2. Host Defence: Use Exam (with deferred fallback)
    host_defence_exam = column_mapping.get('Host Defence Exam')
    host_defence_deferred = column_mapping.get('Host Defence Deferred Exam')
    if host_defence_exam and host_defence_exam in df.columns:
        combined_values = pd.to_numeric(df[host_defence_exam], errors='coerce')
        if host_defence_deferred and host_defence_deferred in df.columns:
            deferred_values = pd.to_numeric(df[host_defence_deferred], errors='coerce')
            combined_values = combined_values.fillna(deferred_values)
        values = combined_values.dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Host Defence: n={count}, using '{host_defence_exam}'")
            stats['Host Defence'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 3. Metabolism 1: Try Average first, fall back to Exam
    metabolism_col = column_mapping.get('Metabolism 1 Average') or column_mapping.get('Metabolism 1 Exam')
    if metabolism_col and metabolism_col in df.columns:
        values = pd.to_numeric(df[metabolism_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Metabolism 1: n={count}, using '{metabolism_col}'")
            stats['Metabolism 1'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 4. Human Development: Try Average first, fall back to Exam
    human_dev_col = column_mapping.get('Human Development Average') or column_mapping.get('Human Development Exam')
    if human_dev_col and human_dev_col in df.columns:
        values = pd.to_numeric(df[human_dev_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Human Development: n={count}, using '{human_dev_col}'")
            stats['Human Development'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 5. Pro Comp 1: Use Exam with multiple deferred fallbacks
    regular_col = column_mapping.get('Pro Comp 1 Exam')
    deferred_col_1 = column_mapping.get('Pro Comp 1 Deferred Exam')
    deferred_col_2 = column_mapping.get('Pro Comp 1 Deferred Exam.1')
    deferred_col_3 = column_mapping.get('Pro Comp 1 Deferred Exam.2')
    
    if regular_col and regular_col in df.columns:
        combined_values = pd.to_numeric(df[regular_col], errors='coerce')
        
        if deferred_col_1 and deferred_col_1 in df.columns:
            deferred_values_1 = pd.to_numeric(df[deferred_col_1], errors='coerce')
            combined_values = combined_values.fillna(deferred_values_1)
        
        if deferred_col_2 and deferred_col_2 in df.columns:
            deferred_values_2 = pd.to_numeric(df[deferred_col_2], errors='coerce')
            combined_values = combined_values.fillna(deferred_values_2)
        
        if deferred_col_3 and deferred_col_3 in df.columns:
            deferred_values_3 = pd.to_numeric(df[deferred_col_3], errors='coerce')
            combined_values = combined_values.fillna(deferred_values_3)
        
        values = combined_values.dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Pro Comp 1: n={count}, using '{regular_col}' (with deferred fallbacks)")
            stats['Pro Comp 1'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 6. OSCE 1 (Skilled Clinician 1): Use Exam only
    osce_col = column_mapping.get('Skilled Clinician 1 Exam')
    if osce_col and osce_col in df.columns:
        values = pd.to_numeric(df[osce_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  OSCE 1 (Skilled Clinician 1): n={count}, using '{osce_col}'")
            stats['OSCE 1 (Skilled Clinician 1)'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 7. Med 1 Average: Use overall average
    med1_avg_col = column_mapping.get('Med 1 Average')
    if med1_avg_col and med1_avg_col in df.columns:
        values = pd.to_numeric(df[med1_avg_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Med 1 Average: n={count}, using '{med1_avg_col}'")
            stats['Med 1 Average'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    return stats


def display_results(stats):
    """
    Display the Med 1 course statistics in a formatted table.

    Args:
        stats (dict): Course statistics (course_name: "m=XX (sd=XX)")
    """
    print("\n" + "=" * 100)
    print("  MED 1 COURSES - STATISTICAL SUMMARY")
    print("  (Priority: Average columns → Exam columns → Deferred columns for blank cells)")
    print("=" * 100)
    
    for course_name, stat_value in stats.items():
        print(f"\n📚 {course_name:40s} : {stat_value}")
    
    print("\n" + "=" * 100)


def export_to_csv(stats, output_dir, year=None):
    """
    Export Med 1 statistics to CSV file.

    Args:
        stats (dict): Course statistics (course_name: "m=XX (sd=XX)")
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
        filename = f"{year}_med1_summary.csv"
    else:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_med1_summary.csv"
    
    filepath = os.path.join(output_dir, filename)
    
    df.to_csv(filepath, index=False)
    print(f"\n✓ Results exported to: {filepath}")
    
    return filepath


def main():
    """
    Main function to orchestrate the Med 1 analysis workflow.
    Automatically processes all 'Class of ____' files from Main Data folder.
    """
    print("\n" + "=" * 100)
    print("  MED 1 COURSES ANALYSIS TOOL")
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
        output_dir = os.path.join(script_dir, "Data", "Med 1")
        os.makedirs(output_dir, exist_ok=True)
        
        # Process each file
        print("\n" + "=" * 100)
        for file_path, year in class_files:
            print(f"\n📊 Processing: Class of {year}")
            print("─" * 100)
            
            # Load data
            df = load_data(file_path)
            
            # Map columns
            column_mapping = map_med1_columns(df)
            
            # Calculate course statistics
            stats = calculate_course_stats(df, column_mapping)
            
            # Show if any courses were skipped
            expected_courses = ['Foundations', 'Host Defence', 'Pro Comp 1', 'Metabolism 1', 
                               'Human Development', 'OSCE 1 (Skilled Clinician 1)', 'Med 1 Average']
            missing_courses = [c for c in expected_courses if c not in stats]
            if missing_courses:
                print(f"\n⚠ Skipped courses (no data): {', '.join(missing_courses)}")
            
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
