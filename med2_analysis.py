"""
Med 2 Courses Analysis Script
Analyzes Med 2 course performance and calculates mean and standard deviation.

Courses analyzed:
- Neuroscience: Uses "Neuroscience Average"
- Metabolism 2: Uses "Metabolism 2 Average"
- MSK/Derm: Uses "Musculoskeletal & Dermatology Average"
- Integration: Uses "Integration Exam"
- Pro Comp 2: Uses "Pro Comp 2 Exam" (falls back to "Pro Comp 2 Deferred Exam" for blank cells)
- OSCE 2: Uses "Skilled Clinician 2 Exam"
- Med 2 Average: Uses "Med 2 Average" (overall average)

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


def map_med2_columns(df):
    """
    Map Med 2 course columns.
    Handles different column structures across years (2020-2029).

    Returns:
        dict: Mapping of course names to actual column names
    """
    # Define expected Med 2 columns
    expected_columns = {
        # Neuroscience: Average
        'Neuroscience Average': ['Neuroscience Average', 'Neuroscience Avg'],
        
        # Metabolism 2: Average
        'Metabolism 2 Average': ['Metabolism 2 Average', 'Metabolism II Average', 'Metabolism 2 Avg'],
        
        # MSK/Derm: Average
        'Musculoskeletal & Dermatology Average': [
            'Musculoskeletal & Dermatology Average',
            'Musculoskeletal and Dermatology Average',
            'MSK & Derm Average',
            'MSK/Derm Average',
            'MSK and Derm Average'
        ],
        
        # Integration: Exam
        'Integration Exam': ['Integration Exam', 'Integration'],
        
        # Pro Comp 2: Exam with deferred fallback
        'Pro Comp 2 Exam': ['Pro Comp 2 Exam', 'ProComp 2 Exam'],
        'Pro Comp 2 Deferred Exam': ['Pro Comp 2 Deferred Exam', 'ProComp 2 Deferred Exam'],
        
        # OSCE 2: Exam
        'Skilled Clinician 2 Exam': ['Skilled Clinician 2 Exam', 'OSCE 2', 'OSCE 2 Exam'],
        
        # Overall Med 2 Average
        'Med 2 Average': ['Med 2 Average', 'Med2 Average', 'Medicine 2 Average']
    }
    
    column_mapping = {}
    
    print("\n🔍 COLUMN MAPPING - Med 2 Courses")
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
            # Don't warn about optional deferred columns
            if 'Deferred' not in expected_col:
                print(f"⚠ {expected_col} - NOT FOUND (may not exist for this year)")
    
    print("─" * 80)
    
    return column_mapping


def calculate_course_stats(df, column_mapping):
    """
    Calculate statistics for Med 2 courses.
    Only counts non-blank values.

    Args:
        df (pd.DataFrame): Input dataframe
        column_mapping (dict): Mapping of expected to actual column names

    Returns:
        dict: Course statistics (course_name: "m=XX (sd=XX)")
    """
    stats = {}
    
    # 1. Neuroscience: Use Average
    neuroscience_col = column_mapping.get('Neuroscience Average')
    if neuroscience_col and neuroscience_col in df.columns:
        values = pd.to_numeric(df[neuroscience_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Neuroscience: n={count}, using '{neuroscience_col}'")
            stats['Neuroscience'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 2. Metabolism 2: Use Average
    metabolism_col = column_mapping.get('Metabolism 2 Average')
    if metabolism_col and metabolism_col in df.columns:
        values = pd.to_numeric(df[metabolism_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Metabolism 2: n={count}, using '{metabolism_col}'")
            stats['Metabolism 2'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 3. MSK/Derm: Use Average
    msk_col = column_mapping.get('Musculoskeletal & Dermatology Average')
    if msk_col and msk_col in df.columns:
        values = pd.to_numeric(df[msk_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  MSK/Derm: n={count}, using '{msk_col}'")
            stats['MSK/Derm'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 4. Integration: Use Exam
    integration_col = column_mapping.get('Integration Exam')
    if integration_col and integration_col in df.columns:
        values = pd.to_numeric(df[integration_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Integration: n={count}, using '{integration_col}'")
            stats['Integration'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 5. Pro Comp 2: Use Exam with deferred fallback
    procomp_exam = column_mapping.get('Pro Comp 2 Exam')
    procomp_deferred = column_mapping.get('Pro Comp 2 Deferred Exam')
    if procomp_exam and procomp_exam in df.columns:
        combined_values = pd.to_numeric(df[procomp_exam], errors='coerce')
        if procomp_deferred and procomp_deferred in df.columns:
            deferred_values = pd.to_numeric(df[procomp_deferred], errors='coerce')
            combined_values = combined_values.fillna(deferred_values)
        values = combined_values.dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Pro Comp 2: n={count}, using '{procomp_exam}' (with deferred fallback)")
            stats['Pro Comp 2'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 6. OSCE 2 (Skilled Clinician 2): Use Exam
    osce_col = column_mapping.get('Skilled Clinician 2 Exam')
    if osce_col and osce_col in df.columns:
        values = pd.to_numeric(df[osce_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  OSCE 2 (Skilled Clinician 2): n={count}, using '{osce_col}'")
            stats['OSCE 2 (Skilled Clinician 2)'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    # 7. Med 2 Average: Use overall average
    med2_avg_col = column_mapping.get('Med 2 Average')
    if med2_avg_col and med2_avg_col in df.columns:
        values = pd.to_numeric(df[med2_avg_col], errors='coerce').dropna()
        if len(values) > 0:
            mean_val = values.mean()
            std_val = values.std()
            count = len(values)
            print(f"  Med 2 Average: n={count}, using '{med2_avg_col}'")
            stats['Med 2 Average'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
    
    return stats


def display_results(stats):
    """
    Display the Med 2 course statistics in a formatted table.

    Args:
        stats (dict): Course statistics (course_name: "m=XX (sd=XX)")
    """
    print("\n" + "=" * 100)
    print("  MED 2 COURSES - STATISTICAL SUMMARY")
    print("=" * 100)
    
    for course_name, stat_value in stats.items():
        print(f"\n📚 {course_name:40s} : {stat_value}")
    
    print("\n" + "=" * 100)


def export_to_csv(stats, output_dir, year=None):
    """
    Export Med 2 statistics to CSV file.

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
        filename = f"{year}_med2_summary.csv"
    else:
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_med2_summary.csv"
    
    filepath = os.path.join(output_dir, filename)
    
    df.to_csv(filepath, index=False)
    print(f"\n✓ Results exported to: {filepath}")
    
    return filepath


def main():
    """
    Main function to orchestrate the Med 2 analysis workflow.
    Automatically processes all 'Class of ____' files from Main Data folder.
    """
    print("\n" + "=" * 100)
    print("  MED 2 COURSES ANALYSIS TOOL")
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
        output_dir = os.path.join(script_dir, "Data", "Med 2")
        os.makedirs(output_dir, exist_ok=True)
        
        # Process each file
        print("\n" + "=" * 100)
        for file_path, year in class_files:
            print(f"\n📊 Processing: Class of {year}")
            print("─" * 100)
            
            # Load data
            df = load_data(file_path)
            
            # Map columns
            column_mapping = map_med2_columns(df)
            
            # Calculate course statistics
            stats = calculate_course_stats(df, column_mapping)
            
            # Show if any courses were skipped
            expected_courses = ['Neuroscience', 'Metabolism 2', 'MSK/Derm', 'Integration',
                               'Pro Comp 2', 'OSCE 2 (Skilled Clinician 2)', 'Med 2 Average']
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
