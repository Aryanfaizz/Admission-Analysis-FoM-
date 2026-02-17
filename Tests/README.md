# Test Suite for Medical School Admission Analysis System

This folder contains comprehensive tests for all analysis scripts to ensure data integrity and calculation accuracy.

---

## 📋 Test Overview

The test suite validates:
- ✅ **File Existence**: All output files are generated correctly
- ✅ **Data Loading**: CSV files can be read without errors
- ✅ **Column Structure**: Required columns are present
- ✅ **Statistical Calculations**: Mean and standard deviation are calculated correctly
- ✅ **Data Format**: Output follows expected format (m=XX.XXXX (sd=XX.XXXX))
- ✅ **Data Integrity**: Student counts are consistent across outputs
- ✅ **Coverage**: All expected courses/variables are analyzed
- ✅ **Accuracy**: Manual verification of calculations against source data

---

## 🚀 How to Run Tests

### Run Complete Test Suite

```bash
cd Tests
python test_all_scripts.py
```

This will:
1. Test all 5 analysis scripts (demographics, admission variables, Med 1, Med 2, OSCE 3-4)
2. Test all 10 years (2020-2029)
3. Validate ~200+ individual test cases
4. Generate a comprehensive test report

---

## 📊 Test Coverage

### 1. Demographics Analysis Tests
**Tests per year (5)**:
- ✓ Output file exists
- ✓ CSV is readable
- ✓ Column structure is valid
- ✓ Required variables present (Sex, Campus, Mature Students, Province, Education Equity)
- ✓ Student count matches source data

**Total**: 50 tests (5 tests × 10 years)

---

### 2. Admission Variables Tests
**Tests per year (4)**:
- ✓ Output file exists
- ✓ CSV is readable
- ✓ Statistical format valid (m=X.XXXX (sd=X.XXXX))
- ✓ GPA calculation accuracy verified against source data

**Total**: 40 tests (4 tests × 10 years)

---

### 3. Med 1 Courses Tests
**Tests per year (5)**:
- ✓ Output file exists
- ✓ CSV is readable
- ✓ Course coverage adequate (≥5 courses)
- ✓ Statistical format valid
- ✓ Foundations calculation accuracy verified

**Total**: 50 tests (5 tests × 10 years)

---

### 4. Med 2 Courses Tests
**Tests per year (4)**:
- ✓ Output file exists
- ✓ CSV is readable
- ✓ Course coverage adequate (≥5 courses)
- ✓ Statistical format valid

**Total**: 40 tests (4 tests × 10 years)

---

### 5. OSCE 3-4 Tests
**Tests per year (3-4)**:
- ✓ Output file exists
- ✓ CSV is readable
- ✓ Data existence check (warns if empty for recent years)
- ✓ Statistical format valid (if data present)

**Total**: ~35 tests (3-4 tests × 10 years)

---

### 6. Data Integrity Tests
**Global tests (13)**:
- ✓ All main data files present (1 test)
- ✓ All output directories exist (1 test)
- ✓ Student count consistency per year (10 tests, one per year)
- ✓ Cross-file validation

**Total**: 13 tests

---

## 📈 Test Statistics

- **Total Test Cases**: ~228 tests
- **Years Covered**: 10 (2020-2029)
- **Scripts Tested**: 5 (demographics, admission variables, Med 1, Med 2, OSCE 3-4)
- **Test Execution Time**: ~10-15 seconds

---

## 📝 Test Output Format

### During Test Execution

```
================================================================================
TESTING: Demographic Analysis
================================================================================

--- Testing Year 2020 ---
  ✓ PASS: Demographics 2020: File exists
  ✓ PASS: Demographics 2020: CSV readable
  ✓ PASS: Demographics 2020: Column structure
  ✓ PASS: Demographics 2020: Required variables present
  ✓ PASS: Demographics 2020: Student count matches
  Demographics 2020: 5 tests completed

--- Testing Year 2021 ---
  ✓ PASS: Demographics 2021: File exists
  ...
```

### Test Summary

```
================================================================================
TEST SUMMARY
================================================================================
Total Tests: 228
Passed: 225 (98.7%)
Failed: 3 (1.3%)
Warnings: 5

================================================================================
FAILED TESTS:
================================================================================

✗ Med2 2027: Neuroscience calculation accurate
  Reason: Expected 79.9596, got 79.9595

================================================================================
WARNINGS:
================================================================================
⚠ OSCE3-4 2028: No data (students may not have reached Phase 3/4 yet)
⚠ OSCE3-4 2029: No data (students may not have reached Phase 3/4 yet)

================================================================================
```

---

## 🔍 What Each Test Validates

### File Existence Tests
Ensures all output CSV files are created successfully.

### CSV Readable Tests
Validates that CSV files can be loaded without errors (no corruption, proper encoding).

### Column Structure Tests
Checks that output files have the required columns:
- Demographics: Variable + Year column
- Admission Variables: Variable + Year column
- Courses: Course + Statistics column

### Statistical Format Tests
Validates the format of statistical output:
- Format: `m=XX.XXXX (sd=XX.XXXX)`
- 4 decimal places
- Proper parentheses and spacing

### Calculation Accuracy Tests
**Most Important Tests** - Manually recalculates statistics from source data:

1. **GPA Test**: 
   - Loads original CSV
   - Extracts GPA column
   - Calculates mean and SD using pandas
   - Compares with output (tolerance: 0.0001)

2. **Foundations Test**:
   - Loads original CSV
   - Extracts "Foundations Average" column
   - Calculates mean and SD
   - Compares with output

### Student Count Tests
Validates consistency:
- Counts students in main data file
- Extracts reported count from output headers
- Ensures they match exactly

### Coverage Tests
Checks that expected courses/variables are analyzed:
- Demographics: Sex, Campus, Province, Mature Students, Education Equity
- Med 1: 7 courses (Foundations, Host Defence, Metabolism 1, Human Development, Pro Comp 1, OSCE 1, Med 1 Average)
- Med 2: 6-7 courses (Neuroscience, Metabolism 2, MSK/Derm, Integration, Pro Comp 2, OSCE 2, Med 2 Average)
- OSCE 3-4: 2 courses (Phase 3, Phase 4)

---

## 🐛 Interpreting Test Results

### ✓ PASS
Test completed successfully. No issues detected.

### ✗ FAIL
Critical issue detected. The test found:
- Missing files
- Corrupted data
- Incorrect calculations
- Format errors

**Action Required**: Review the failed test and investigate the cause.

### ⚠ WARNING
Non-critical issue detected:
- Missing optional data (e.g., OSCE 3-4 for recent years)
- Missing optional courses (e.g., Integration in some years)
- Minor formatting inconsistencies

**Action**: Review but may be expected behavior.

---

## 🔧 Testing Methodology

### Statistical Validation
Tests use pandas with the same calculation method as the scripts:

```python
# Source Data
values = pd.to_numeric(df[column], errors='coerce').dropna()

# Expected Results
expected_mean = values.mean()
expected_std = values.std()  # Sample SD (N-1), same as scripts

# Tolerance
# Allow 0.0001 difference for floating-point precision
assert abs(reported_mean - expected_mean) < 0.0001
assert abs(reported_std - expected_std) < 0.0001
```

### Format Validation
Regex patterns and string parsing:

```python
# Valid format: m=79.1234 (sd=7.5678)
pattern = r'm=\d+\.\d{4} \(sd=\d+\.\d{4}\)'
```

---

## 📂 Test Files

```
Tests/
├── README.md                  # This file
└── test_all_scripts.py       # Comprehensive test suite
```

---

## 🚨 Common Test Failures

### 1. "Output file not found"
**Cause**: Script hasn't been run yet
**Solution**: Run the analysis script first
```bash
python demographic_analysis.py
```

### 2. "Calculation mismatch"
**Cause**: 
- Data file changed
- Script logic changed
- Floating-point precision issue

**Solution**: 
- Verify source data hasn't changed
- Re-run the analysis script
- Check for tolerance in assertion (currently 0.0001)

### 3. "Student count mismatch"
**Cause**: 
- Incorrect year column detection
- Data filtering issue
- File mismatch

**Solution**: 
- Verify "Class" column in source data
- Check year extraction logic
- Ensure using correct data files

---

## 🔄 Continuous Testing

### When to Run Tests

Run tests after:
1. ✅ **Modifying any analysis script**
2. ✅ **Adding new data files**
3. ✅ **Changing calculation logic**
4. ✅ **Before deploying to production**
5. ✅ **After updating pandas/numpy versions**

### Expected Test Duration
- **Full test suite**: ~10-15 seconds
- **Per-script tests**: ~2-3 seconds

---

## 📊 Test Exit Codes

The test suite returns standard exit codes:
- **0**: All tests passed
- **1**: One or more tests failed

This allows integration with CI/CD pipelines:
```bash
python test_all_scripts.py
if [ $? -ne 0 ]; then
    echo "Tests failed!"
    exit 1
fi
```

---

## 💡 Future Enhancements

Potential additional tests:
- [ ] Test province grouping logic (NS, NB, PEI, CAN, OTHERS)
- [ ] Test mature student age calculation (21+ logic)
- [ ] Test deferred exam fallback logic
- [ ] Test fuzzy column matching
- [ ] Performance benchmarks
- [ ] Memory usage tests
- [ ] Parallel processing tests
- [ ] Edge case testing (empty columns, all blanks, duplicates)

---

## 📞 Support

If tests fail unexpectedly:
1. Review the test output for specific failure reasons
2. Check the [main README](../README.md) for script requirements
3. Verify data files are in correct format
4. Ensure all required Python packages are installed

---

*Last Updated: February 14, 2026*
