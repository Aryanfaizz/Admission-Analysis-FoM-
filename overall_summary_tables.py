"""
Overall Summary Tables Generator
Generates comprehensive summary tables combining all years' data with Overall statistics
Reads from existing year-by-year summary CSVs and combines them into comprehensive tables
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

def get_available_years():
    """Get list of years that have data files"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    main_data_dir = os.path.join(scriptdir, "Data", "Main Data")
    
    years = []
    for filename in os.listdir(main_data_dir):
        if filename.startswith("Class of ") and filename.endswith(".csv"):
            try:
                year = int(filename.split("Class of ")[1].split("_")[0])
                years.append(year)
            except:
                pass
    
    return sorted(years)

def parse_stat_string(stat_str):
    """
    Parse a stat string like 'm=80.0010 (sd=8.0004)' into mean and sd
    Returns (mean, sd) or (None, None) if parsing fails
    """
    try:
        if 'N/A' in str(stat_str) or pd.isna(stat_str):
            return None, None
        
        # Extract mean
        mean_part = stat_str.split('=')[1].split('(')[0].strip()
        mean = float(mean_part)
        
        # Extract sd
        sd_part = stat_str.split('sd=')[1].rstrip(')')
        sd = float(sd_part)
        
        return mean, sd
    except:
        return None, None

def format_stat(mean, sd):
    """Format mean and sd into the standard string format"""
    if mean is None or sd is None or pd.isna(mean) or pd.isna(sd):
        return "N/A"
    return f"m={mean:.4f} (sd={sd:.4f})"

def load_demographics_from_csvs(years):
    """Load demographics data from existing year summary CSV files"""
    print("\n=== Loading Demographics Data ===")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    demo_dir = os.path.join(script_dir, "Data", "Admission", "Demographic Summary")
    
    results = {}
    
    for year in years:
        csv_file = os.path.join(demo_dir, f"{year}_demographic_summary.csv")
        
        if not os.path.exists(csv_file):
            print(f"  ⚠ {year}: File not found")
            continue
        
        try:
            df = pd.read_csv(csv_file)
            
            # Extract the year column (should be like "2020 (n=121)")
            year_col = str(year)
            for col in df.columns:
                if str(year) in col:
                    year_col = col
                    break
            
            # Extract sample size from column name
            n = 0
            if '(n=' in year_col:
                n_str = year_col.split('(n=')[1].split(')')[0]
                n = int(n_str)
            
            results[year] = {'n': n}
            
            # Extract data for each variable
            for idx, row in df.iterrows():
                var_name = row['Variable']
                value = row[year_col]
                
                if var_name != 'Variable':
                    results[year][var_name] = value
            
            print(f"  ✓ {year}: Loaded (n={n})")
            
        except Exception as e:
            print(f"  ⚠ {year}: Error - {str(e)}")
    
    return results

def calculate_admission_variables_table(df, years, year_col):
    """Generate Table 1.2: Admissions Variables"""
    print("\n=== Generating Admission Variables Table ===")
    
    # Define all admission variables
    variables = {
        'Grade Point Average (GPA)': 'GPA',
        'Dal-GPA (out of 15)': 'Dal GPA',
        'MCAT': 'MCAT Total',
        'DalMCATScore10 (out of 10)': 'Dal MCAT score (out of 10)',
        'Supplemental Score (out of 20)': 'Supplemental Score (out of 20)',
        'Essay Score (out of 10)': 'Essay Score (out of 10)',
        'Discretionary Score (out of 5)': 'Discretionary Score (out of 5)',
        'Total Supp Essay Score (out of 35)': 'Total Supp (Essay Score) (out of 35)',
        'Total MMI Score (out of 40)': 'Total MMI Score (out of 40)',
        'Total Application Score (out of 100)': 'Total Application Score (out of 100)'
    }
    
    results = {}
    all_data = []
    
    for year in years:
        year_data = df[df[year_col] == year].copy()
        n = len(year_data)
        
        if n == 0:
            results[year] = {'n': 0}
            continue
        
        all_data.append(year_data)
        results[year] = {'n': n}
        
        for var_name, col_name in variables.items():
            if col_name in year_data.columns:
                data = year_data[col_name].dropna()
                if len(data) > 0:
                    mean_val = data.mean()
                    std_val = data.std(ddof=1)
                    results[year][var_name] = f"m={mean_val:.4f} (sd={std_val:.4f})"
                else:
                    results[year][var_name] = "N/A"
            else:
                results[year][var_name] = "N/A"
    
    # Calculate Overall
    if all_data:
        overall_df = pd.concat(all_data, ignore_index=True)
        n = len(overall_df)
        results['Overall'] = {'n': n}
        
        for var_name, col_name in variables.items():
            if col_name in overall_df.columns:
                data = overall_df[col_name].dropna()
                if len(data) > 0:
                    mean_val = data.mean()
                    std_val = data.std(ddof=1)
                    results['Overall'][var_name] = f"m={mean_val:.4f} (sd={std_val:.4f})"
                else:
                    results['Overall'][var_name] = "N/A"
            else:
                results['Overall'][var_name] = "N/A"
    
    return results

def calculate_med1_table(df, years, year_col):
    """Generate Table 1.3: Med 1 Courses"""
    print("\n=== Generating Med 1 Courses Table ===")
    
    courses = {
        'Foundations': 'Foundations Average',
        'Host Defence': 'Host Defence Average',
        'Metabolism 1': 'Metabolism 1 Average',
        'Human Development': 'Human Development Average',
        'Pro Comp 1': 'Pro Comp 1 Exam',
        'OSCE 1': 'OSCE 1 (Skilled Clinician 1)'
    }
    
    results = {}
    all_data = []
    
    for year in years:
        year_data = df[df[year_col] == year].copy()
        n = len(year_data)
        
        if n == 0:
            results[year] = {'n': 0}
            continue
        
        all_data.append(year_data)
        results[year] = {'n': n}
        
        for course_name, col_name in courses.items():
            if col_name in year_data.columns:
                data = year_data[col_name].dropna()
                if len(data) > 0:
                    mean_val = data.mean()
                    std_val = data.std(ddof=1)
                    results[year][course_name] = f"m={mean_val:.4f} (sd={std_val:.4f})"
                else:
                    results[year][course_name] = "N/A"
            else:
                results[year][course_name] = "N/A"
    
    # Calculate Overall
    if all_data:
        overall_df = pd.concat(all_data, ignore_index=True)
        n = len(overall_df)
        results['Overall'] = {'n': n}
        
        for course_name, col_name in courses.items():
            if col_name in overall_df.columns:
                data = overall_df[col_name].dropna()
                if len(data) > 0:
                    mean_val = data.mean()
                    std_val = data.std(ddof=1)
                    results['Overall'][course_name] = f"m={mean_val:.4f} (sd={std_val:.4f})"
                else:
                    results['Overall'][course_name] = "N/A"
            else:
                results['Overall'][course_name] = "N/A"
    
    return results

def calculate_med2_table(df, years, year_col):
    """Generate Table 1.4: Med 2 Courses"""
    print("\n=== Generating Med 2 Courses Table ===")
    
    courses = {
        'Neuroscience': 'Neuroscience Average',
        'Metabolism 2': 'Metabolism 2 Average',
        'MSK/Derm': 'MSK/Derm Average',
        'Integration': 'Integration Exam',
        'Pro Comp 2': 'Pro Comp 2 Exam',
        'OSCE 2': 'OSCE 2 (Skilled Clinician 2)',
        'Med 2 Average': 'Med 2 Average'
    }
    
    results = {}
    all_data = []
    
    for year in years:
        year_data = df[df[year_col] == year].copy()
        n = len(year_data)
        
        if n == 0:
            results[year] = {'n': 0}
            continue
        
        all_data.append(year_data)
        results[year] = {'n': n}
        
        for course_name, col_name in courses.items():
            if col_name in year_data.columns:
                data = year_data[col_name].dropna()
                if len(data) > 0:
                    mean_val = data.mean()
                    std_val = data.std(ddof=1)
                    results[year][course_name] = f"m={mean_val:.4f} (sd={std_val:.4f})"
                else:
                    results[year][course_name] = "N/A"
            else:
                results[year][course_name] = "N/A"
    
    # Calculate Overall
    if all_data:
        overall_df = pd.concat(all_data, ignore_index=True)
        n = len(overall_df)
        results['Overall'] = {'n': n}
        
        for course_name, col_name in courses.items():
            if col_name in overall_df.columns:
                data = overall_df[col_name].dropna()
                if len(data) > 0:
                    mean_val = data.mean()
                    std_val = data.std(ddof=1)
                    results['Overall'][course_name] = f"m={mean_val:.4f} (sd={std_val:.4f})"
                else:
                    results['Overall'][course_name] = "N/A"
            else:
                results['Overall'][course_name] = "N/A"
    
    return results

def calculate_osce_table(df, years, year_col):
    """Generate Table 1.5: OSCE Years 3, 4, & Overall OSCE Mean"""
    print("\n=== Generating OSCE 3-4 Table ===")
    
    courses = {
        'OSCE 3': 'Phase 3 OSCE Exam',
        'OSCE 4': 'Phase 4 OSCE Exam'
    }
    
    results = {}
    all_data = []
    
    for year in years:
        year_data = df[df[year_col] == year].copy()
        n = len(year_data)
        
        if n == 0:
            results[year] = {'n': 0}
            continue
        
        all_data.append(year_data)
        results[year] = {'n': n}
        
        for course_name, col_name in courses.items():
            if col_name in year_data.columns:
                data = year_data[col_name].dropna()
                if len(data) > 0:
                    mean_val = data.mean()
                    std_val = data.std(ddof=1)
                    results[year][course_name] = f"m={mean_val:.4f} (sd={std_val:.4f})"
                else:
                    results[year][course_name] = "N/A"
            else:
                results[year][course_name] = "N/A"
        
        # Calculate OSCE Mean for this year (average of OSCE 1, 2, 3, 4)
        osce_columns = ['OSCE 1 (Skilled Clinician 1)', 'OSCE 2 (Skilled Clinician 2)', 
                       'Phase 3 OSCE Exam', 'Phase 4 OSCE Exam']
        osce_data = []
        for col in osce_columns:
            if col in year_data.columns:
                osce_data.append(year_data[col].dropna())
        
        if osce_data:
            combined_osce = pd.concat(osce_data, ignore_index=True)
            if len(combined_osce) > 0:
                mean_val = combined_osce.mean()
                std_val = combined_osce.std(ddof=1)
                results[year]['OSCE Mean'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
            else:
                results[year]['OSCE Mean'] = "N/A"
        else:
            results[year]['OSCE Mean'] = "N/A"
    
    # Calculate Overall
    if all_data:
        overall_df = pd.concat(all_data, ignore_index=True)
        n = len(overall_df)
        results['Overall'] = {'n': n}
        
        for course_name, col_name in courses.items():
            if col_name in overall_df.columns:
                data = overall_df[col_name].dropna()
                if len(data) > 0:
                    mean_val = data.mean()
                    std_val = data.std(ddof=1)
                    results['Overall'][course_name] = f"m={mean_val:.4f} (sd={std_val:.4f})"
                else:
                    results['Overall'][course_name] = "N/A"
            else:
                results['Overall'][course_name] = "N/A"
        
        # Calculate Overall OSCE Mean
        osce_columns = ['OSCE 1 (Skilled Clinician 1)', 'OSCE 2 (Skilled Clinician 2)', 
                       'Phase 3 OSCE Exam', 'Phase 4 OSCE Exam']
        osce_data = []
        for col in osce_columns:
            if col in overall_df.columns:
                osce_data.append(overall_df[col].dropna())
        
        if osce_data:
            combined_osce = pd.concat(osce_data, ignore_index=True)
            if len(combined_osce) > 0:
                mean_val = combined_osce.mean()
                std_val = combined_osce.std(ddof=1)
                results['Overall']['OSCE Mean'] = f"m={mean_val:.4f} (sd={std_val:.4f})"
            else:
                results['Overall']['OSCE Mean'] = "N/A"
        else:
            results['Overall']['OSCE Mean'] = "N/A"
    
    return results

def format_table_to_csv(results, variable_order, table_name):
    """Format results dictionary into a CSV-ready DataFrame"""
    # Get all year columns
    year_columns = [year for year in results.keys() if year != 'Overall']
    year_columns = sorted(year_columns)
    
    # Add Overall at the end
    if 'Overall' in results:
        year_columns.append('Overall')
    
    # Create rows for the table
    rows = []
    
    for var in variable_order:
        row = {'Variable': var}
        for year in year_columns:
            if var == 'Variable':
                # Header row with sample sizes
                row[year] = f"{year} (n={results[year]['n']})"
            else:
                row[year] = results[year].get(var, 'N/A')
        rows.append(row)
    
    # Create DataFrame
    columns = ['Variable'] + year_columns
    df = pd.DataFrame(rows, columns=columns)
    
    return df

def main():
    """Main execution function"""
    print("=" * 80)
    print("OVERALL SUMMARY TABLES GENERATOR")
    print("=" * 80)
    print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Load data
    df = load_data()
    
    # Get year groups
    years, year_col = get_year_groups(df)
    print(f"\nFound {len(years)} years: {years}")
    
    # Create output directory
    output_dir = "Data/Overall Summary"
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate Table 1.1: Demographics
    demo_results = calculate_demographics_table(df, years, year_col)
    demo_vars = ['Variable', 'Sex', 'Campus', 'No. of Mature Students', 
                 'No. of Students Completed on Time', 'Province']
    demo_df = format_table_to_csv(demo_results, demo_vars, 'Demographics')
    demo_file = os.path.join(output_dir, "Table_1.1_Demographic_Variables.csv")
    demo_df.to_csv(demo_file, index=False)
    print(f"\n✓ Saved: {demo_file}")
    
    # Generate Table 1.2: Admission Variables
    admission_results = calculate_admission_variables_table(df, years, year_col)
    admission_vars = ['Variable', 'Grade Point Average (GPA)', 'Dal-GPA (out of 15)', 
                     'MCAT', 'DalMCATScore10 (out of 10)', 'Supplemental Score (out of 20)',
                     'Essay Score (out of 10)', 'Discretionary Score (out of 5)',
                     'Total Supp Essay Score (out of 35)', 'Total MMI Score (out of 40)',
                     'Total Application Score (out of 100)']
    admission_df = format_table_to_csv(admission_results, admission_vars, 'Admission Variables')
    admission_file = os.path.join(output_dir, "Table_1.2_Admissions_Variables.csv")
    admission_df.to_csv(admission_file, index=False)
    print(f"✓ Saved: {admission_file}")
    
    # Generate Table 1.3: Med 1 Courses
    med1_results = calculate_med1_table(df, years, year_col)
    med1_vars = ['Variable', 'Foundations', 'Host Defence', 'Metabolism 1', 
                 'Human Development', 'Pro Comp 1', 'OSCE 1']
    med1_df = format_table_to_csv(med1_results, med1_vars, 'Med 1 Courses')
    med1_file = os.path.join(output_dir, "Table_1.3_Med_1_Courses.csv")
    med1_df.to_csv(med1_file, index=False)
    print(f"✓ Saved: {med1_file}")
    
    # Generate Table 1.4: Med 2 Courses
    med2_results = calculate_med2_table(df, years, year_col)
    med2_vars = ['Variable', 'Neuroscience', 'Metabolism 2', 'MSK/Derm', 
                 'Integration', 'Pro Comp 2', 'OSCE 2', 'Med 2 Average']
    med2_df = format_table_to_csv(med2_results, med2_vars, 'Med 2 Courses')
    med2_file = os.path.join(output_dir, "Table_1.4_Med_2_Courses.csv")
    med2_df.to_csv(med2_file, index=False)
    print(f"✓ Saved: {med2_file}")
    
    # Generate Table 1.5: OSCE 3-4
    osce_results = calculate_osce_table(df, years, year_col)
    osce_vars = ['Variable', 'OSCE 3', 'OSCE 4', 'OSCE Mean']
    osce_df = format_table_to_csv(osce_results, osce_vars, 'OSCE 3-4')
    osce_file = os.path.join(output_dir, "Table_1.5_OSCE_Years_3_4_Overall.csv")
    osce_df.to_csv(osce_file, index=False)
    print(f"✓ Saved: {osce_file}")
    
    print("\n" + "=" * 80)
    print("ALL TABLES GENERATED SUCCESSFULLY!")
    print("=" * 80)
    print(f"\nOutput location: {output_dir}")
    print("\nTables generated:")
    print("  1. Table_1.1_Demographic_Variables.csv")
    print("  2. Table_1.2_Admissions_Variables.csv")
    print("  3. Table_1.3_Med_1_Courses.csv")
    print("  4. Table_1.4_Med_2_Courses.csv")
    print("  5. Table_1.5_OSCE_Years_3_4_Overall.csv")
    print()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
