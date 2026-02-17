"""
Demographic Analysis Script for Admissions Data
Analyzes student admissions data and generates demographic summaries by year.
"""

import pandas as pd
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


def map_columns(df):
    """
    Map expected column names to actual column names in the dataset.
    Uses fuzzy matching and prompts user if unable to auto-detect.
    
    Args:
        df (pd.DataFrame): Input dataframe
        
    Returns:
        dict: Mapping of expected column names to actual column names
    """
    # Expected columns and their possible alternatives
    expected_columns = {
        'Sex': ['Sex', 'Gender', 'sex', 'gender', 'GENDER', 'SEX'],
        'Campus': ['Campus', 'campus', 'CAMPUS', 'Location', 'Site'],
        'Date Of Birth': ['Date Of Birth', 'DOB', 'dob', 'Birth Date', 'Birthdate', 'Date_Of_Birth', 'DateOfBirth'],
        'Province': ['High School Province', 'Province', 'province', 'PROVINCE', 'State', 'Region', 'HS Province'],
        'Education Equity': ['Education Equity', 'Equity', 'equity', 'Education_Equity', 'EducationEquity', 'Diversity']
    }
    
    column_mapping = {}
    missing_columns = []
    
    print("\n🔍 COLUMN MAPPING")  
    print("─" * 70)
    print("Detecting demographic columns in your dataset...")
    
    # Try to auto-detect columns
    for expected, alternatives in expected_columns.items():
        found = False
        for alt in alternatives:
            if alt in df.columns:
                column_mapping[expected] = alt
                print(f"  ✓ {expected:<20} → '{alt}'")
                found = True
                break
        
        if not found:
            missing_columns.append(expected)
            # Try case-insensitive partial match
            for col in df.columns:
                if any(alt.lower() in col.lower() for alt in alternatives):
                    column_mapping[expected] = col
                    print(f"  ✓ {expected:<20} → '{col}' (fuzzy match)")
                    found = True
                    break
        
        if not found:
            column_mapping[expected] = None
    
    # If any columns are missing, show options
    if missing_columns:
        print(f"\n⚠ Could not auto-detect: {', '.join(missing_columns)}")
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


def calculate_mature_students(df, dob_col='Date Of Birth'):
    """
    Calculate if a student is mature (21+ years old at time of application).
    Assumes current year for age calculation.

    Args:
        df (pd.DataFrame): Input dataframe with date of birth column
        dob_col (str): Name of the date of birth column

    Returns:
        pd.Series: Boolean series indicating mature student status
    """
    if dob_col not in df.columns or dob_col is None:
        return pd.Series([False] * len(df), index=df.index)

    try:
        # Parse dates and calculate age
        dob = pd.to_datetime(df[dob_col], errors='coerce')
        current_year = datetime.now().year
        age = current_year - dob.dt.year
        return age >= 21
    except Exception:
        return pd.Series([False] * len(df), index=df.index)


def calculate_demographics_by_year(df, year_col=None, column_mapping=None):
    """
    Calculate demographic summaries, optionally grouped by year.

    Args:
        df (pd.DataFrame): Input dataframe
        year_col (str): Name of year column, or None for overall analysis
        column_mapping (dict): Mapping of expected to actual column names

    Returns:
        dict: Dictionary with years as keys, demographic data as values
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
            
            results[year_key] = calculate_year_demographics(year_df, column_mapping)

    return results


def calculate_year_demographics(df, column_mapping=None):
    """
    Calculate demographic statistics for a single year/group.

    Args:
        df (pd.DataFrame): Input dataframe
        column_mapping (dict): Mapping of expected to actual column names

    Returns:
        dict: Demographic statistics
    """
    if column_mapping is None:
        column_mapping = {}
    
    stats = {}
    total = len(df)
    stats['n'] = total

    # Sex distribution
    sex_col = column_mapping.get('Sex')
    if sex_col and sex_col in df.columns:
        sex_counts = df[sex_col].value_counts()
        stats['Sex'] = {}
        for sex, count in sex_counts.items():
            pct = round(count / total * 100, 0) if total > 0 else 0
            stats['Sex'][sex] = f"{sex}:{count}({int(pct)}%)"

    # Campus distribution
    campus_col = column_mapping.get('Campus')
    if campus_col and campus_col in df.columns:
        campus_counts = df[campus_col].fillna('Unknown').value_counts()
        stats['Campus'] = {}
        for campus, count in campus_counts.items():
            if pd.notna(campus) and campus != '':
                pct = round(count / total * 100, 0) if total > 0 else 0
                # Keep campus names exactly as they appear in the file
                campus_str = str(campus)
                stats['Campus'][campus] = f"{campus_str}:{count}({int(pct)}%)"

    # Mature students
    dob_col = column_mapping.get('Date Of Birth')
    mature_status = calculate_mature_students(df, dob_col) # type: ignore
    mature_count = mature_status.sum()
    mature_pct = round(mature_count / total * 100, 0) if total > 0 else 0
    stats['No. of Mature Students'] = f"{mature_count}({int(mature_pct)}%)" if mature_count > 0 else "-"

    # Province distribution - Group as NS, NB, PEI, CAN (other provinces), OTHERS (blank)
    province_col = column_mapping.get('Province')
    if province_col and province_col in df.columns:
        # Create grouped province categories
        def group_province(prov):
            if pd.isna(prov) or prov == '' or str(prov).strip() == '':
                return 'OTHERS'
            prov_str = str(prov).strip().upper()
            # Check for NS, NB, PEI (various formats)
            if prov_str in ['NS', 'NOVA SCOTIA', 'N.S.', 'NOVASCOTIA']:
                return 'NS'
            elif prov_str in ['NB', 'NEW BRUNSWICK', 'N.B.', 'NEWBRUNSWICK']:
                return 'NB'
            elif prov_str in ['PEI', 'PE', 'P.E.I.', 'PRINCE EDWARD ISLAND', 'PRINCEEDWARDISLAND']:
                return 'PEI'
            else:
                # Any other named province goes to CAN
                return 'CAN'
        
        df_province = df.copy()
        df_province['_grouped_province'] = df_province[province_col].apply(group_province)
        province_counts = df_province['_grouped_province'].value_counts()
        
        stats['Province'] = {}
        # Ensure consistent ordering: NS, NB, PEI, CAN, OTHERS
        for province_name in ['NS', 'NB', 'PEI', 'CAN', 'OTHERS']:
            if province_name in province_counts:
                count = province_counts[province_name]
                pct = round(count / total * 100, 0) if total > 0 else 0
                stats['Province'][province_name] = f"{province_name}:{count}({int(pct)}%)"

    # Education Equity
    equity_col = column_mapping.get('Education Equity')
    if equity_col and equity_col in df.columns:
        equity_counts = df[equity_col].replace(
            '', pd.NA).fillna('Not Specified').value_counts()
        stats['Education Equity'] = {}
        for equity, count in equity_counts.items():
            pct = round(count / total * 100, 0) if total > 0 else 0
            # Show full category names
            if equity == 'Not Specified':
                stats['Education Equity'][equity] = f"None:{count}({int(pct)}%)"
            else:
                equity_str = str(equity)
                stats['Education Equity'][equity] = f"{equity_str}:{count}({int(pct)}%)"

    return stats


def display_results(results):
    """
    Display demographic results in a formatted table (like academic papers).

    Args:
        results (dict): Dictionary with years as keys, demographics as values
    """
    years_display = list(results.keys())

    print("\n" + "="*100)
    print(" DEMOGRAPHIC VARIABLES SUMMARY")
    print("="*100)

    # Print header
    header = f"\n{'Variable':<30}"
    for year in years_display:
        n = results[year]['n']
        header += f" {year} (n={n})"
    print(header)
    print("─"*100)

    # Sex
    if 'Sex' in results[list(results.keys())[0]]:
        sex_values = set()
        for year_data in results.values():
            if 'Sex' in year_data:
                sex_values.update(year_data['Sex'].keys())

        print(f"{'Sex':<30}", end="")
        for year in years_display:
            if 'Sex' in results[year]:
                values = [results[year]['Sex'].get(
                    sex, '') for sex in sorted(sex_values)]
                print(f" {', '.join(v for v in values if v):<20}", end="")
            else:
                print(f" {'-':<20}", end="")
        print()

    # Campus
    if 'Campus' in results[list(results.keys())[0]]:
        print(f"{'Campus':<30}", end="")
        for year in years_display:
            if 'Campus' in results[year]:
                values = ', '.join(results[year]['Campus'].values())
                print(f" {values:<20}", end="")
            else:
                print(f" {'-':<20}", end="")
        print()

    # Mature Students
    print(f"{'No. of Mature Students':<30}", end="")
    for year in years_display:
        value = results[year].get('No. of Mature Students', '-')
        print(f" {value:<20}", end="")
    print()

    # Province
    if 'Province' in results[list(results.keys())[0]]:
        provinces_all = set()
        for year_data in results.values():
            if 'Province' in year_data:
                provinces_all.update(year_data['Province'].keys())

        print(f"{'Province':<30}", end="")
        for year in years_display:
            if 'Province' in results[year]:
                values = ', '.join(results[year]['Province'].values())
                print(f" {values:<20}", end="")
            else:
                print(f" {'-':<20}", end="")
        print()

    # Education Equity
    if 'Education Equity' in results[list(results.keys())[0]]:
        equity_all = set()
        for year_data in results.values():
            if 'Education Equity' in year_data:
                equity_all.update(year_data['Education Equity'].keys())

        print(f"{'Education Equity':<30}", end="")
        for year in years_display:
            if 'Education Equity' in results[year]:
                # Show top 3 categories
                values = list(results[year]['Education Equity'].values())[:3]
                print(f" {', '.join(values):<20}", end="")
            else:
                print(f" {'-':<20}", end="")
        print()

    print("\n" + "="*100)


def export_to_csv(results, output_dir=None, year_label=None):
    """
    Export demographic summary to CSV file in table format.

    Args:
        results (dict): Dictionary with years as keys, demographics as values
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

    # Sex row
    if 'Sex' in results[list(results.keys())[0]]:
        sex_row = {'Variable': 'Sex'}
        for year in years_columns:
            if 'Sex' in results[year]:
                values = ', '.join(results[year]['Sex'].values())
                sex_row[year] = values
            else:
                sex_row[year] = '-'
        rows.append(sex_row)

    # Campus row
    if 'Campus' in results[list(results.keys())[0]]:
        campus_row = {'Variable': 'Campus'}
        for year in years_columns:
            if 'Campus' in results[year]:
                values = ', '.join(results[year]['Campus'].values())
                campus_row[year] = values
            else:
                campus_row[year] = '-'
        rows.append(campus_row)

    # Mature Students row
    mature_row = {'Variable': 'No. of Mature Students'}
    for year in years_columns:
        mature_row[year] = results[year].get('No. of Mature Students', '-')
    rows.append(mature_row)

    # Province row
    if 'Province' in results[list(results.keys())[0]]:
        province_row = {'Variable': 'Province'}
        for year in years_columns:
            if 'Province' in results[year]:
                values = ', '.join(results[year]['Province'].values())
                province_row[year] = values
            else:
                province_row[year] = '-'
        rows.append(province_row)

    # Education Equity row
    if 'Education Equity' in results[list(results.keys())[0]]:
        equity_row = {'Variable': 'Education Equity'}
        for year in years_columns:
            if 'Education Equity' in results[year]:
                values = ', '.join(results[year]['Education Equity'].values())
                equity_row[year] = values
            else:
                equity_row[year] = '-'
        rows.append(equity_row)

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
        filename = f"{year_label}_demographic_summary.csv"
    else:
        # If no specific year, use timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_demographic_summary.csv"

    filepath = os.path.join(output_dir, filename)

    df.to_csv(filepath, index=False)
    print(f"\n✓ Results exported to: {filepath}")

    return filepath


def main():
    """
    Main function to orchestrate the demographic analysis workflow.
    Automatically processes all 'Class of ____' files from Main Data folder.
    """
    print("\n" + "="*100)
    print("  ADMISSIONS DEMOGRAPHIC ANALYSIS TOOL")
    print("  Automated Year-by-Year Processing")
    print("="*100)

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
        print("\n" + "="*100)
        for file_path, year in class_files:
            print(f"\n📊 Processing: Class of {year}")
            print("─" * 100)
            
            # Load data
            df = load_data(file_path)

            # Map columns
            column_mapping = map_columns(df)

            # Detect year column
            year_col = detect_year_column(df)

            # Calculate demographics with column mapping
            results = calculate_demographics_by_year(df, year_col, column_mapping)

            # Display results
            display_results(results)

            # Export to CSV
            output_path = export_to_csv(results, output_dir, year)
            print(f"\n✓ Exported: {os.path.basename(output_path)}")
        
        print("\n" + "="*100)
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
