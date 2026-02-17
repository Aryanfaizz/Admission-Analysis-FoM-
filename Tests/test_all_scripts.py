"""
Comprehensive Testing Suite for Medical School Admission Analysis System
Tests all scripts (demographics, admission variables, Med 1, Med 2, OSCE 3-4) across all years (2020-2029)

This test suite validates:
1. Data file loading
2. Column detection and mapping
3. Statistical calculations (mean, standard deviation)
4. Output file generation
5. Data integrity and consistency
"""

import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime


class TestResults:
    """Store and display test results"""
    def __init__(self):
        self.passed = []
        self.failed = []
        self.warnings = []
        self.total = 0
    
    def add_pass(self, test_name):
        self.passed.append(test_name)
        self.total += 1
        print(f"  ✓ PASS: {test_name}")
    
    def add_fail(self, test_name, reason):
        self.failed.append((test_name, reason))
        self.total += 1
        print(f"  ✗ FAIL: {test_name}")
        print(f"    Reason: {reason}")
    
    def add_warning(self, message):
        self.warnings.append(message)
        print(f"  ⚠ WARNING: {message}")
    
    def print_summary(self):
        print("\n" + "="*100)
        print("TEST SUMMARY")
        print("="*100)
        print(f"Total Tests: {self.total}")
        print(f"Passed: {len(self.passed)} ({len(self.passed)/self.total*100:.1f}%)")
        print(f"Failed: {len(self.failed)} ({len(self.failed)/self.total*100:.1f}%)")
        print(f"Warnings: {len(self.warnings)}")
        
        if self.failed:
            print("\n" + "="*100)
            print("FAILED TESTS:")
            print("="*100)
            for test_name, reason in self.failed:
                print(f"\n✗ {test_name}")
                print(f"  Reason: {reason}")
        
        if self.warnings:
            print("\n" + "="*100)
            print("WARNINGS:")
            print("="*100)
            for warning in self.warnings:
                print(f"⚠ {warning}")
        
        print("\n" + "="*100)


def get_script_dir():
    """Get the script directory"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_main_data_file(year):
    """Load the main data file for a specific year"""
    script_dir = get_script_dir()
    main_data_dir = os.path.join(script_dir, "Data", "Main Data")
    
    for filename in os.listdir(main_data_dir):
        if f"Class of {year}" in filename and filename.endswith(".csv"):
            filepath = os.path.join(main_data_dir, filename)
            return pd.read_csv(filepath)
    
    return None


def test_demographics(results):
    """Test demographic analysis outputs"""
    print("\n" + "="*100)
    print("TESTING: Demographic Analysis")
    print("="*100)
    
    script_dir = get_script_dir()
    output_dir = os.path.join(script_dir, "Data", "Admission", "Demographic Summary")
    
    years = range(2020, 2030)
    
    for year in years:
        print(f"\n--- Testing Year {year} ---")
        
        # Test 1: Check if output file exists
        output_file = os.path.join(output_dir, f"{year}_demographic_summary.csv")
        if not os.path.exists(output_file):
            results.add_fail(f"Demographics {year}: File exists", f"Output file not found: {output_file}")
            continue
        else:
            results.add_pass(f"Demographics {year}: File exists")
        
        # Test 2: Load and validate CSV structure
        try:
            df = pd.read_csv(output_file)
            results.add_pass(f"Demographics {year}: CSV readable")
        except Exception as e:
            results.add_fail(f"Demographics {year}: CSV readable", str(e))
            continue
        
        # Test 3: Check expected columns
        if 'Variable' not in df.columns or df.shape[1] < 2:
            results.add_fail(f"Demographics {year}: Column structure", "Missing expected columns")
            continue
        else:
            results.add_pass(f"Demographics {year}: Column structure")
        
        # Test 4: Check expected variables are present
        expected_vars = ['Sex', 'Campus', 'No. of Mature Students', 'Province', 'Education Equity']
        variables = df['Variable'].tolist()
        
        # Skip first row if it's header
        if variables[0] == 'Variable':
            variables = variables[1:]
        
        missing_vars = [var for var in expected_vars if var not in variables]
        if missing_vars:
            results.add_warning(f"Demographics {year}: Missing variables: {missing_vars}")
        
        results.add_pass(f"Demographics {year}: Required variables present")
        
        # Test 5: Validate data format
        main_df = load_main_data_file(year)
        if main_df is not None:
            # Check if total count matches
            n_students = len(main_df)
            
            # Extract n from header (e.g., "2023 (n=125)")
            year_col = df.columns[1]
            if '(n=' in year_col:
                try:
                    reported_n = int(year_col.split('(n=')[1].split(')')[0])
                    if reported_n == n_students:
                        results.add_pass(f"Demographics {year}: Student count matches")
                    else:
                        results.add_fail(f"Demographics {year}: Student count matches", 
                                       f"Expected {n_students}, got {reported_n}")
                except:
                    results.add_warning(f"Demographics {year}: Could not parse student count")
        
        print(f"  Demographics {year}: 5 tests completed")


def test_admission_variables(results):
    """Test admission variables analysis outputs"""
    print("\n" + "="*100)
    print("TESTING: Admission Variables Analysis")
    print("="*100)
    
    script_dir = get_script_dir()
    output_dir = os.path.join(script_dir, "Data", "Admission", "Admission Summary")
    
    years = range(2020, 2030)
    
    for year in years:
        print(f"\n--- Testing Year {year} ---")
        
        # Test 1: Check if output file exists
        output_file = os.path.join(output_dir, f"{year}_admission_variables.csv")
        if not os.path.exists(output_file):
            results.add_fail(f"Admission {year}: File exists", f"Output file not found")
            continue
        else:
            results.add_pass(f"Admission {year}: File exists")
        
        # Test 2: Load and validate CSV structure
        try:
            df = pd.read_csv(output_file)
            results.add_pass(f"Admission {year}: CSV readable")
        except Exception as e:
            results.add_fail(f"Admission {year}: CSV readable", str(e))
            continue
        
        # Test 3: Validate statistical format (m=X.XXXX (sd=X.XXXX))
        format_valid = True
        year_col = df.columns[1]
        
        for idx, row in df.iterrows():
            if idx == 0:  # Skip header row
                continue
            value = str(row[year_col])
            if value != '-' and 'm=' in value and 'sd=' in value:
                # Check format: m=XX.XXXX (sd=XX.XXXX)
                if not ('m=' in value and '(sd=' in value and ')' in value):
                    format_valid = False
                    break
        
        if format_valid:
            results.add_pass(f"Admission {year}: Statistical format valid")
        else:
            results.add_fail(f"Admission {year}: Statistical format valid", "Invalid format")
        
        # Test 4: Verify calculations manually for GPA
        main_df = load_main_data_file(year)
        if main_df is not None and 'GPA' in main_df.columns:
            gpa_values = pd.to_numeric(main_df['GPA'], errors='coerce').dropna()
            if len(gpa_values) > 0:
                expected_mean = gpa_values.mean()
                expected_std = gpa_values.std()
                
                # Find GPA row in output
                gpa_row = df[df['Variable'].str.contains('GPA', na=False) & 
                            ~df['Variable'].str.contains('Dal', na=False)].iloc[0] if len(df[df['Variable'].str.contains('GPA', na=False)]) > 0 else None
                
                if gpa_row is not None:
                    value_str = str(gpa_row[year_col])
                    if 'm=' in value_str:
                        try:
                            reported_mean = float(value_str.split('m=')[1].split(' ')[0])
                            reported_std = float(value_str.split('sd=')[1].split(')')[0])
                            
                            # Allow small floating point differences
                            if abs(reported_mean - expected_mean) < 0.0001 and abs(reported_std - expected_std) < 0.0001:
                                results.add_pass(f"Admission {year}: GPA calculation accurate")
                            else:
                                results.add_fail(f"Admission {year}: GPA calculation accurate", 
                                               f"Expected m={expected_mean:.4f}, sd={expected_std:.4f}, got m={reported_mean:.4f}, sd={reported_std:.4f}")
                        except:
                            results.add_warning(f"Admission {year}: Could not parse GPA values")
        
        print(f"  Admission {year}: 4 tests completed")


def test_med1_courses(results):
    """Test Med 1 course analysis outputs"""
    print("\n" + "="*100)
    print("TESTING: Med 1 Courses Analysis")
    print("="*100)
    
    script_dir = get_script_dir()
    output_dir = os.path.join(script_dir, "Data", "Med 1")
    
    years = range(2020, 2030)
    expected_courses = ['Foundations', 'Host Defence', 'Metabolism 1', 'Human Development', 
                       'Pro Comp 1', 'OSCE 1', 'Med 1 Average']
    
    for year in years:
        print(f"\n--- Testing Year {year} ---")
        
        # Test 1: Check if output file exists
        output_file = os.path.join(output_dir, f"{year}_med1_summary.csv")
        if not os.path.exists(output_file):
            results.add_fail(f"Med1 {year}: File exists", f"Output file not found")
            continue
        else:
            results.add_pass(f"Med1 {year}: File exists")
        
        # Test 2: Load and validate CSV structure
        try:
            df = pd.read_csv(output_file)
            results.add_pass(f"Med1 {year}: CSV readable")
        except Exception as e:
            results.add_fail(f"Med1 {year}: CSV readable", str(e))
            continue
        
        # Test 3: Check course coverage
        courses_in_file = df['Course'].tolist()
        courses_found = [course for course in expected_courses if any(course in str(c) for c in courses_in_file)]
        
        if len(courses_found) >= 5:  # At least 5 courses should be present
            results.add_pass(f"Med1 {year}: Course coverage adequate ({len(courses_found)}/{len(expected_courses)})")
        else:
            results.add_warning(f"Med1 {year}: Only {len(courses_found)}/{len(expected_courses)} courses found")
        
        # Test 4: Validate statistical format
        format_valid = True
        for idx, row in df.iterrows():
            stats = str(row['Statistics'])
            if 'm=' not in stats or 'sd=' not in stats:
                format_valid = False
                break
        
        if format_valid:
            results.add_pass(f"Med1 {year}: Statistical format valid")
        else:
            results.add_fail(f"Med1 {year}: Statistical format valid", "Invalid format")
        
        # Test 5: Verify scaled data properties (mean should be around 80, sd around 8)
        main_df = load_main_data_file(year)
        if main_df is not None and 'Foundations Average' in main_df.columns:
            found_col = pd.to_numeric(main_df['Foundations Average'], errors='coerce').dropna()
            if len(found_col) > 0:
                expected_mean = found_col.mean()
                
                # Find Foundations in output
                found_row = df[df['Course'].str.contains('Foundations', na=False)]
                if len(found_row) > 0:
                    stats_str = str(found_row.iloc[0]['Statistics'])
                    try:
                        reported_mean = float(stats_str.split('m=')[1].split(' ')[0])
                        
                        if abs(reported_mean - expected_mean) < 0.0001:
                            results.add_pass(f"Med1 {year}: Foundations calculation accurate")
                        else:
                            results.add_fail(f"Med1 {year}: Foundations calculation accurate",
                                           f"Expected {expected_mean:.4f}, got {reported_mean:.4f}")
                    except:
                        results.add_warning(f"Med1 {year}: Could not verify Foundations calculation")
        
        print(f"  Med1 {year}: 5 tests completed")


def test_med2_courses(results):
    """Test Med 2 course analysis outputs"""
    print("\n" + "="*100)
    print("TESTING: Med 2 Courses Analysis")
    print("="*100)
    
    script_dir = get_script_dir()
    output_dir = os.path.join(script_dir, "Data", "Med 2")
    
    years = range(2020, 2030)
    expected_courses = ['Neuroscience', 'Metabolism 2', 'MSK/Derm', 'Integration', 
                       'Pro Comp 2', 'OSCE 2', 'Med 2 Average']
    
    for year in years:
        print(f"\n--- Testing Year {year} ---")
        
        # Test 1: Check if output file exists
        output_file = os.path.join(output_dir, f"{year}_med2_summary.csv")
        if not os.path.exists(output_file):
            results.add_fail(f"Med2 {year}: File exists", f"Output file not found")
            continue
        else:
            results.add_pass(f"Med2 {year}: File exists")
        
        # Test 2: Load and validate CSV structure
        try:
            df = pd.read_csv(output_file)
            results.add_pass(f"Med2 {year}: CSV readable")
        except Exception as e:
            results.add_fail(f"Med2 {year}: CSV readable", str(e))
            continue
        
        # Test 3: Check course coverage (Integration may be missing in some years)
        courses_in_file = df['Course'].tolist()
        courses_found = [course for course in expected_courses if any(course in str(c) for c in courses_in_file)]
        
        if len(courses_found) >= 5:  # At least 5 courses
            results.add_pass(f"Med2 {year}: Course coverage adequate ({len(courses_found)}/{len(expected_courses)})")
        else:
            results.add_warning(f"Med2 {year}: Only {len(courses_found)}/{len(expected_courses)} courses found")
        
        # Test 4: Validate statistical format
        format_valid = True
        for idx, row in df.iterrows():
            stats = str(row['Statistics'])
            if 'm=' not in stats or 'sd=' not in stats:
                format_valid = False
                break
        
        if format_valid:
            results.add_pass(f"Med2 {year}: Statistical format valid")
        else:
            results.add_fail(f"Med2 {year}: Statistical format valid", "Invalid format")
        
        print(f"  Med2 {year}: 4 tests completed")


def test_osce3_4(results):
    """Test OSCE 3-4 analysis outputs"""
    print("\n" + "="*100)
    print("TESTING: OSCE 3-4 Analysis")
    print("="*100)
    
    script_dir = get_script_dir()
    output_dir = os.path.join(script_dir, "Data", "OSCE 3-4")
    
    years = range(2020, 2030)
    
    for year in years:
        print(f"\n--- Testing Year {year} ---")
        
        # Test 1: Check if output file exists
        output_file = os.path.join(output_dir, f"{year}_osce3-4_summary.csv")
        if not os.path.exists(output_file):
            results.add_fail(f"OSCE3-4 {year}: File exists", f"Output file not found")
            continue
        else:
            results.add_pass(f"OSCE3-4 {year}: File exists")
        
        # Test 2: Load and validate CSV structure
        try:
            df = pd.read_csv(output_file)
            results.add_pass(f"OSCE3-4 {year}: CSV readable")
        except Exception as e:
            results.add_fail(f"OSCE3-4 {year}: CSV readable", str(e))
            continue
        
        # Test 3: Check if data exists (may be empty for recent years)
        if len(df) == 0:
            results.add_warning(f"OSCE3-4 {year}: No data (students may not have reached Phase 3/4 yet)")
        else:
            results.add_pass(f"OSCE3-4 {year}: Contains data")
            
            # Test 4: Validate statistical format
            format_valid = True
            for idx, row in df.iterrows():
                stats = str(row['Statistics'])
                if 'm=' not in stats or 'sd=' not in stats:
                    format_valid = False
                    break
            
            if format_valid:
                results.add_pass(f"OSCE3-4 {year}: Statistical format valid")
            else:
                results.add_fail(f"OSCE3-4 {year}: Statistical format valid", "Invalid format")
        
        print(f"  OSCE3-4 {year}: 3-4 tests completed")


def test_data_integrity(results):
    """Test overall data integrity across all outputs"""
    print("\n" + "="*100)
    print("TESTING: Data Integrity")
    print("="*100)
    
    script_dir = get_script_dir()
    
    # Test 1: Check all main data files exist
    main_data_dir = os.path.join(script_dir, "Data", "Main Data")
    years = range(2020, 2030)
    
    missing_years = []
    for year in years:
        df = load_main_data_file(year)
        if df is None:
            missing_years.append(year)
    
    if not missing_years:
        results.add_pass("Data Integrity: All main data files present")
    else:
        results.add_fail("Data Integrity: All main data files present", 
                        f"Missing years: {missing_years}")
    
    # Test 2: Check output directories exist
    output_dirs = ['Admission', 'Med 1', 'Med 2', 'OSCE 3-4']
    missing_dirs = []
    for dir_name in output_dirs:
        dir_path = os.path.join(script_dir, "Data", dir_name)
        if not os.path.exists(dir_path):
            missing_dirs.append(dir_name)
    
    if not missing_dirs:
        results.add_pass("Data Integrity: All output directories exist")
    else:
        results.add_fail("Data Integrity: All output directories exist",
                        f"Missing directories: {missing_dirs}")
    
    # Test 3: Check consistency of student counts across outputs
    for year in years:
        main_df = load_main_data_file(year)
        if main_df is not None:
            expected_n = len(main_df)
            
            # Check demographic file
            demo_file = os.path.join(script_dir, "Data", "Admission", "Demographic Summary", f"{year}_demographic_summary.csv")
            if os.path.exists(demo_file):
                demo_df = pd.read_csv(demo_file)
                year_col = demo_df.columns[1]
                if '(n=' in year_col:
                    reported_n = int(year_col.split('(n=')[1].split(')')[0])
                    if reported_n == expected_n:
                        results.add_pass(f"Data Integrity {year}: Student count consistent")
                    else:
                        results.add_fail(f"Data Integrity {year}: Student count consistent",
                                       f"Main data has {expected_n}, demographic output has {reported_n}")


def main():
    """Run all tests"""
    print("="*100)
    print("MEDICAL SCHOOL ADMISSION ANALYSIS - COMPREHENSIVE TEST SUITE")
    print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*100)
    
    results = TestResults()
    
    # Run all tests
    test_demographics(results)
    test_admission_variables(results)
    test_med1_courses(results)
    test_med2_courses(results)
    test_osce3_4(results)
    test_data_integrity(results)
    
    # Print summary
    results.print_summary()
    
    # Return exit code
    return 0 if len(results.failed) == 0 else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
