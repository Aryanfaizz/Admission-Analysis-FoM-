"""
Admission Variables Analysis Script
Analyzes quantitative admission metrics and calculates mean and standard deviation.
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime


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
    Load admissions data from CSV file.

    Args:
        filepath (str): Path to the CSV file

    Returns:
        pd.DataFrame: Loaded data

    Raises:
        FileNotFoundError: If the file doesn't exist
        pd.errors.EmptyDataError: If the file is empty
    """
    try:
        df = pd.read_csv(filepath)
        print(
            f"\n✓ Successfully loaded {len(df)} records from {os.path.basename(filepath)}")
        return df
    except FileNotFoundError:
        raise FileNotFoundError(f"Error: File not found at {filepath}")
    except pd.errors.EmptyDataError:
        raise pd.errors.EmptyDataError("Error: The CSV file is empty")
    except Exception as e:
        raise Exception(f"Error loading data: {str(e)}")


def detect_year_column(df):
    """
    Detect or prompt for the year column in the dataset.
    Prioritizes 'Class' column which contains 'Class of YYYY' format.

    Args:
        df (pd.DataFrame): Input dataframe

    Returns:
        str or None: Name of the year column, or None if not found
    """
    # Check for Class column first (Class of YYYY format)
    if 'Class' in df.columns:
        print(f"\n✓ Found year column: 'Class' (will extract year from 'Class of YYYY')")
        return 'Class'
    
    # Check other common year column names
    possible_names = ['Entry_Year', 'Entry Year', 'Year', 'Admission_Year',
                      'Application_Year', 'Academic_Year']

    for col in possible_names:
        if col in df.columns:
            print(f"\n✓ Found year column: '{col}'")
            return col

    # Show available columns and ask user
    print("\n⚠ Could not automatically detect year column.")
    print("\nAvailable columns:")
    for i, col in enumerate(df.columns[:20], 1):  # Show first 20 columns
        print(f"  {i:2d}. {col}")
    if len(df.columns) > 20:
        print(f"  ... and {len(df.columns) - 20} more columns")

    print("\nOptions:")
    print("  - Enter the column name containing years")
    print("  - Press Enter to analyze ALL data without year grouping")

    user_input = input("\nYear column name (or Enter to skip): ").strip()

    if user_input and user_input in df.columns:
        return user_input
    elif user_input:
        print(
            f"✗ Column '{user_input}' not found. Proceeding without year grouping.")

    return None


def map_admission_columns(df):
    """
    Map expected admission variable column names to actual column names in the dataset.
    Uses fuzzy matching and prompts user if unable to auto-detect.
    
    Args:
        df (pd.DataFrame): Input dataframe
        
    Returns:
        dict: Mapping of expected column names to actual column names
    """
    # Expected columns and their possible alternatives - based on actual CSV structure
    expected_columns = {
        'GPA': ['GPA', 'gpa', 'Grade Point Average', 'grade_point_average'],
        'Dal GPA (15)': ['Dal GPA (15)', 'Dal GPA Score (15)', 'Dal-GPA', 'Dal GPA', 'DalGPA', 'Dal_GPA_Score'],
        'MCAT': ['MCAT', 'mcat', 'MCAT Score', 'MCAT_Score'],
        'Dal MCAT (10)': ['Dal MCAT (10)', 'Dal MCAT Score (10)', 'DalMCATScore10', 'Dal_MCAT_Score', 'Dal MCAT'],
        'Supplemental (20)': ['Supplemental (20)', 'Supplemental Score (20)', 'Supp Score', 'Supplemental_Score', 'Supplemental Score'],
        'Short Answer/Essay (10)': ['Short Answer/Essay (10)', 'Essay (10)', 'Essay Score (10)', 'Essay Score', 'Essay_Score', 'Short Answer'],
        'Discretion (5)': ['Discretion (5)', 'Discretionary (5)', 'Discretionary Score (5)', 'Discretionary Score', 'Discretionary_Score'],
        'Total Supp/SA/Disc (35)': ['Total Supp/SA/Disc (35)', 'Total Supp,Essay & Disc Score (35)', 
                                     'Total Supp Essay Score', 'Total_Supp_Essay_Score', 'Total Supplemental Score'],
        'MMI (40)': ['MMI (40)', 'Total MMI (40)', 'Total MMI Score (40)', 'Total MMI Score', 'MMI Score', 'MMI_Score', 'Total_MMI_Score'],
        'Total Dal Score (100)': ['Total Dal Score (100)', 'Total Application Score (100)', 'Total Application Score', 
                                  'Application Score', 'Total_Application_Score', 'Total Dal Score']
    }
    
    column_mapping = {}
    missing_columns = []
    
    print("\n🔍 COLUMN MAPPING")  
    print("─" * 70)
    print("Detecting admission variable columns in your dataset...")
    
    # Try to auto-detect columns
    for expected, alternatives in expected_columns.items():
        found = False
        for alt in alternatives:
            if alt in df.columns:
                column_mapping[expected] = alt
                print(f"  ✓ {expected:<40} → '{alt}'")
                found = True
                break
        
        if not found:
            # Try case-insensitive partial match
            for col in df.columns:
                # Check if any alternative matches part of the column name
                if any(alt.lower() in col.lower() for alt in alternatives):
                    column_mapping[expected] = col
                    print(f"  ✓ {expected:<40} → '{col}' (fuzzy match)")
                    found = True
                    break
        
        if not found:
            column_mapping[expected] = None
            missing_columns.append(expected)
    
    # If any columns are missing, show options
    if missing_columns:
        print(f"\n⚠ Could not auto-detect: {', '.join(missing_columns[:3])}")
        if len(missing_columns) > 3:
            print(f"   ... and {len(missing_columns) - 3} more")
        
        print("\nOptions:")
        print("  1. Continue without these columns (they'll be skipped)")
        print("  2. Manually map columns")
        
        choice = input("\nYour choice (1 or 2): ").strip()
        
        if choice == '2':
            print("\n📋 Available columns in your CSV:")
            for i, col in enumerate(df.columns, 1):
                print(f"  {i:2d}. {col}")
            
            print("\nEnter the exact column name for each missing field")
            print("(or press Enter to skip that field):")
            
            for missing in missing_columns:
                user_input = input(f"\n  {missing}: ").strip()
                if user_input and user_input in df.columns:
                    column_mapping[missing] = user_input
                    print(f"    ✓ Mapped to '{user_input}'")
                elif user_input:
                    print(f"    ✗ Column '{user_input}' not found. Skipping.")
                else:
                    print(f"    → Skipping {missing}")
    
    print("\n✓ Column mapping complete")
    print("─" * 70)
    
    return column_mapping


def calculate_variables_by_year(df, year_col=None, column_mapping=None):
    """
    Calculate admission variable statistics, optionally grouped by year.

    Args:
        df (pd.DataFrame): Input dataframe
        year_col (str): Name of year column, or None for overall analysis
        column_mapping (dict): Mapping of expected to actual column names

    Returns:
        dict: Dictionary with years as keys, variable statistics as values
    """
    if column_mapping is None:
        column_mapping = {}
    
    results = {}

    if year_col and year_col in df.columns:
        # Group by year
        years = sorted(df[year_col].dropna().unique())

        for year in years:
            year_df = df[df[year_col] == year]
            
            # Extract year from different formats
            if 'Class of ' in str(year):
                # Extract year from "Class of YYYY" format
                try:
                    year_key = str(year).split('Class of ')[-1].strip()
                except:
                    year_key = str(year)
            else:
                # Handle year ranges like "2022-2023" or simple years like "2022"
                try:
                    # Try to convert to int (for simple years)
                    year_key = str(int(year))
                except (ValueError, TypeError):
                    # If it's a string like "2022-2023", use as is
                    year_key = str(year)
            
            results[year_key] = calculate_year_variables(year_df, column_mapping)

    return results


def calculate_year_variables(df, column_mapping):
    """
    Calculate mean and standard deviation for admission variables for a single year/group.

    Args:
        df (pd.DataFrame): Input dataframe
        column_mapping (dict): Mapping of expected to actual column names

    Returns:
        dict: Variable statistics
    """
    stats = {}
    total = len(df)
    stats['n'] = total
    
    # List of variables to analyze (using the correct keys that match the mapping)
    variables = [
        'GPA',
        'Dal GPA (15)',
        'MCAT',
        'Dal MCAT (10)',
        'Supplemental (20)',
        'Short Answer/Essay (10)',
        'Discretion (5)',
        'Total Supp/SA/Disc (35)',
        'MMI (40)',
        'Total Dal Score (100)'
    ]
    
    for var in variables:
        col_name = column_mapping.get(var)
        if col_name and col_name in df.columns:
            # Convert to numeric, coercing errors to NaN
            values = pd.to_numeric(df[col_name], errors='coerce')
            
            # Remove NaN values
            clean_values = values.dropna()
            
            if len(clean_values) > 0:
                mean = clean_values.mean()
                std = clean_values.std()
                stats[var] = {
                    'mean': mean,
                    'std': std,
                    'count': len(clean_values)
                }
            else:
                stats[var] = {
                    'mean': None,
                    'std': None,
                    'count': 0
                }
        else:
            stats[var] = None
    
    return stats


def display_results(results):
    """
    Display admission variable results in a formatted table (like academic papers).
    
    Args:
        results (dict): Dictionary with years as keys, variables as values
    """
    years_display = list(results.keys())
    
    print("\n" + "="*120)
    print(" ADMISSION VARIABLES SUMMARY")
    print("="*120)
    
    # Print header
    header = f"\n{'Variable':<45}"
    for year in years_display:
        n = results[year]['n']
        header += f" {year:>15} (n={n:>3})"
    print(header)
    print("─"*120)
    
    # List of variables to display
    variables = [
        ('Grade Point Average (GPA)', 'GPA'),
        ('Dal-GPA (out of 15)', 'Dal GPA (15)'),
        ('MCAT', 'MCAT'),
        ('DalMCATScore10 (out of 10)', 'Dal MCAT (10)'),
        ('Supplemental Score (out of 20)', 'Supplemental (20)'),
        ('Essay Score (out of 10)', 'Short Answer/Essay (10)'),
        ('Discretionary Score (out of 5)', 'Discretion (5)'),
        ('Total Supp Essay Score (out of 35)', 'Total Supp/SA/Disc (35)'),
        ('Total MMI Score (out of 40)', 'MMI (40)'),
        ('Total Application Score (out of 100)', 'Total Dal Score (100)')
    ]
    
    for display_name, var_key in variables:
        print(f"{display_name:<45}", end="")
        
        for year in years_display:
            var_data = results[year].get(var_key)
            
            if var_data and var_data.get('mean') is not None:
                mean = var_data['mean']
                std = var_data['std']
                formatted = f"m={mean:.4f} (sd={std:.4f})"
                print(f" {formatted:>26}", end="")
            else:
                print(f" {'-':>26}", end="")
        print()
    
    print("\n" + "="*120)


def export_to_csv(results, output_dir=None, year_label=None):
    """
    Export admission variables summary to CSV file in table format.
    
    Args:
        results (dict): Dictionary with years as keys, variables as values
        output_dir (str): Output directory (defaults to Data/Admission folder)
        year_label (str): Year label for filename
        
    Returns:
        str: Path to the created CSV file
    """
    # Determine years
    years_columns = list(results.keys())
    
    # Build rows for CSV
    rows = []
    
    # Header row
    header_row = {'Variable': 'Variable'}
    for year in years_columns:
        n = results[year]['n']
        header_row[year] = f"{year} (n={n})"
    rows.append(header_row)
    
    # Variables to export
    variables = [
        ('Grade Point Average (GPA)', 'GPA'),
        ('Dal-GPA (out of 15)', 'Dal GPA (15)'),
        ('MCAT', 'MCAT'),
        ('DalMCATScore10 (out of 10)', 'Dal MCAT (10)'),
        ('Supplemental Score (out of 20)', 'Supplemental (20)'),
        ('Essay Score (out of 10)', 'Short Answer/Essay (10)'),
        ('Discretionary Score (out of 5)', 'Discretion (5)'),
        ('Total Supp Essay Score (out of 35)', 'Total Supp/SA/Disc (35)'),
        ('Total MMI Score (out of 40)', 'MMI (40)'),
        ('Total Application Score (out of 100)', 'Total Dal Score (100)')
    ]
    
    for display_name, var_key in variables:
        row = {'Variable': display_name}
        
        for year in years_columns:
            var_data = results[year].get(var_key)
            
            if var_data and var_data.get('mean') is not None:
                mean = var_data['mean']
                std = var_data['std']
                row[year] = f"m={mean:.4f} (sd={std:.4f})"
            else:
                row[year] = '-'
        
        rows.append(row)
    
    # Create DataFrame
    df = pd.DataFrame(rows)
    
    # Determine output path - default to Data/Admission folder
    if output_dir is None:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(script_dir, "Data", "Admission")
    
    # Create directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Get year for filename
    if year_label:
        filename = f"{year_label}_admission_variables.csv"
    else:
        # If no specific year, use timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_admission_variables.csv"
    
    filepath = os.path.join(output_dir, filename)
    
    df.to_csv(filepath, index=False)
    print(f"\n✓ Results exported to: {filepath}")
    
    return filepath


def main():
    """
    Main function to orchestrate the admission variables analysis workflow.
    """
    print("\n" + "="*120)
    print("  ADMISSION VARIABLES ANALYSIS TOOL")
    print("  Automated Year-by-Year Processing (Mean & Standard Deviation)")
    print("="*120)

    try:
        # Get all class files
        print("\n📂 Scanning Main Data folder for Class files...")
        class_files = get_class_files()
        
        if not class_files:
            print("\n✗ No 'Class of ____' files found in Data/Admission/Main Data/")
            return
        
        print(f"\n✓ Found {len(class_files)} class files to process:")
        for file_path, year in class_files:
            print(f"  - {os.path.basename(file_path)} → Year: {year}")
        
        # Prepare output directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(script_dir, "Data", "Admission")
        os.makedirs(output_dir, exist_ok=True)
        
        # Process each file
        print("\n" + "="*120)
        for file_path, year in class_files:
            print(f"\n📊 Processing: Class of {year}")
            print("─" * 120)
            
            # Load data
            df = load_data(file_path)

            # Map columns
            column_mapping = map_admission_columns(df)

            # Detect year column
            year_col = detect_year_column(df)

            # Calculate variables with column mapping
            results = calculate_variables_by_year(df, year_col, column_mapping)

            # Display results
            display_results(results)

            # Export to CSV
            output_path = export_to_csv(results, output_dir, year)
            print(f"\n✓ Exported: {os.path.basename(output_path)}")
        
        print("\n" + "="*120)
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
