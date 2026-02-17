# Medical School Admission Analysis System

A comprehensive Python-based analysis toolkit for medical school admissions and academic performance data. This system automatically processes multiple years of student data and generates statistical summaries for demographics, admission variables, and course performance.

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Features](#features)
3. [File Structure](#file-structure)
4. [Installation & Requirements](#installation--requirements)
5. [How to Use](#how-to-use)
6. [Analysis Scripts](#analysis-scripts)
7. [Required CSV Columns](#required-csv-columns)
8. [Calculation Methods](#calculation-methods)
9. [Output Format](#output-format)
10. [Troubleshooting](#troubleshooting)

---

## 📊 Project Overview

This system analyzes medical school data across 10 cohorts (Class of 2020-2029) and generates:

- **Demographics Summary**: Sex, campus, province, mature students, education equity
- **Admission Variables**: GPA, MCAT, Dal scores, supplemental scores, MMI, and total application scores
- **Med 1 Courses**: Foundations, Host Defence, Metabolism 1, Human Development, Pro Comp 1, OSCE 1, and Med 1 Average
- **Med 2 Courses**: Neuroscience, Metabolism 2, MSK/Derm, Integration, Pro Comp 2, OSCE 2, and Med 2 Average
- **OSCE 3 & 4**: Phase 3 OSCE and Phase 4 OSCE performance

All analyses automatically process files from the `Data/Main Data/` folder and export year-specific CSV summaries.

---

## ✨ Features

- ✅ **Automated Processing**: Processes all "Class of YYYY" files automatically
- ✅ **Intelligent Column Mapping**: Fuzzy matching handles different column name variations across years
- ✅ **Year Extraction**: Automatically detects year from "Class" column (e.g., "Class of 2027")
- ✅ **Statistical Precision**: Reports means and standard deviations with 4 decimal places
- ✅ **Missing Data Handling**: Only includes non-blank values in calculations
- ✅ **Fallback Logic**: Uses Average columns when available, falls back to Exam columns
- ✅ **Deferred Exam Support**: Handles multiple deferred exam columns for students who retake exams

---

## 📁 File Structure

```
Script/
│
├── README.md                           # This file
│
├── demographic_analysis.py             # Demographics analysis script
├── admission_variables_analysis.py     # Admission variables analysis script
├── med1_analysis.py                   # Med 1 courses analysis script
├── med2_analysis.py                   # Med 2 courses analysis script
├── osce3-4_analysis.py                # OSCE 3 & 4 analysis script
│
├── Tests/                             # Comprehensive test suite
│   ├── README.md                      # Test documentation
│   └── test_all_scripts.py           # Main test runner (~195 tests)
│
└── Data/
    ├── Main Data/
    │   ├── Class of 2020_scaled_ScholarshipsReport_export.csv
    │   ├── Class of 2021_scaled_ScholarshipsReport_export.csv
    │   ├── ...
    │   └── Class of 2029_scaled_ScholarshipsReport_export.csv
    │
    ├── Admission/                     # Output: Demographics & admission variables
    │   ├── 2020_demographic_summary.csv
    │   ├── 2020_admission_variables.csv
    │   ├── ...
    │   └── 2029_admission_variables.csv
    │
    ├── Med 1/                        # Output: Med 1 course statistics
    │   ├── 2020_med1_summary.csv
    │   ├── ...
    │   └── 2029_med1_summary.csv
    │
    ├── Med 2/                        # Output: Med 2 course statistics
    │   ├── 2020_med2_summary.csv
    │   ├── ...
    │   └── 2029_med2_summary.csv
    │
    └── OSCE 3-4/                     # Output: OSCE 3 & 4 statistics
        ├── 2020_osce3-4_summary.csv
        ├── ...
        └── 2029_osce3-4_summary.csv
```

---

## 🔧 Installation & Requirements

### Prerequisites

- Python 3.12 or higher
- Required libraries:
  ```bash
  pip install pandas numpy
  ```

### Setup

1. Ensure all CSV files are in `Data/Main Data/` folder
2. CSV filenames must follow format: `Class of YYYY_*.csv`
3. Run scripts from the main Script directory

---

## 🚀 How to Use

### Running Individual Scripts

```bash
# Analyze demographics
python demographic_analysis.py

# Analyze admission variables
python admission_variables_analysis.py

# Analyze Med 1 courses
python med1_analysis.py

# Analyze Med 2 courses
python med2_analysis.py

# Analyze OSCE 3 & 4
python osce3-4_analysis.py
```

### Running All Scripts

```bash
python demographic_analysis.py ; python admission_variables_analysis.py ; python med1_analysis.py ; python med2_analysis.py ; python osce3-4_analysis.py
```

### Running Tests

To validate all scripts and calculations:

```bash
cd Tests
python test_all_scripts.py
```

This runs ~195 tests across all scripts and years. See [Tests/README.md](Tests/README.md) for details.

**Expected Results**:

- Total Tests: 195
- Passed: 191+ (97.9%+)
- Failed: 4 or fewer (empty files for recent years)
- Warnings: Minor issues (expected)

Each script will:

1. Scan `Data/Main Data/` for all "Class of YYYY" files
2. Process each file automatically
3. Extract year from "Class" column
4. Generate statistics
5. Export results to appropriate output folder

---

## 📄 Analysis Scripts

### 1. `demographic_analysis.py`

**Purpose**: Analyzes categorical demographic variables

**Outputs**:

- File: `YYYY_demographic_summary.csv` in `Data/Admission/`
- Format: Variable name → counts and percentages

**Variables Analyzed**:

- Sex (Female, Male, Undeclared)
- Campus (Halifax, DMNB)
- Mature Students (21+ years old)
- Province Groups (NS, NB, PEI, CAN, OTHERS)
- Education Equity (None, EE)

---

### 2. `admission_variables_analysis.py`

**Purpose**: Analyzes quantitative admission metrics

**Outputs**:

- File: `YYYY_admission_variables.csv` in `Data/Admission/`
- Format: Variable name → m=XX.XXXX (sd=XX.XXXX)

**Variables Analyzed**:

- GPA (4.0 scale)
- Dal GPA (out of 15)
- MCAT (total score)
- Dal MCAT (out of 10)
- Supplemental Score (out of 20)
- Short Answer/Essay Score (out of 10)
- Discretionary Score (out of 5)
- Total Supp/SA/Disc (out of 35)
- MMI Score (out of 40)
- Total Dal Score (out of 100)

---

### 3. `med1_analysis.py`

**Purpose**: Analyzes Med 1 course performance

**Outputs**:

- File: `YYYY_med1_summary.csv` in `Data/Med 1/`
- Format: Course → m=XX.XXXX (sd=XX.XXXX)

**Courses Analyzed** (with priority logic):

1. **Foundations**: Tries "Foundations Average" → falls back to "Foundations Exam"
2. **Host Defence**: Uses "Host Defence Exam" (+ deferred exam for blanks)
3. **Metabolism 1**: Tries "Metabolism 1 Average" → falls back to "Metabolism 1 Exam"
4. **Human Development**: Tries "Human Development Average" → falls back to "Human Development Exam"
5. **Pro Comp 1**: Uses "Pro Comp 1 Exam" (+ up to 3 deferred exam columns for blanks)
6. **OSCE 1**: Uses "Skilled Clinician 1 Exam"
7. **Med 1 Average**: Uses "Med 1 Average"

---

### 4. `med2_analysis.py`

**Purpose**: Analyzes Med 2 course performance

**Outputs**:

- File: `YYYY_med2_summary.csv` in `Data/Med 2/`
- Format: Course → m=XX.XXXX (sd=XX.XXXX)

**Courses Analyzed**:

1. **Neuroscience**: Uses "Neuroscience Average"
2. **Metabolism 2**: Uses "Metabolism 2 Average"
3. **MSK/Derm**: Uses "Musculoskeletal & Dermatology Average"
4. **Integration**: Uses "Integration Exam" (may not exist in all years)
5. **Pro Comp 2**: Uses "Pro Comp 2 Exam" (+ deferred exam for blanks)
6. **OSCE 2**: Uses "Skilled Clinician 2 Exam"
7. **Med 2 Average**: Uses "Med 2 Average"

---

### 5. `osce3-4_analysis.py`

**Purpose**: Analyzes OSCE 3 & 4 performance

**Outputs**:

- File: `YYYY_osce3-4_summary.csv` in `Data/OSCE 3-4/`
- Format: Course → m=XX.XXXX (sd=XX.XXXX)

**OSCEs Analyzed**:

1. **OSCE 3 (Phase 3)**: Uses "Phase 3 OSCE Exam"
2. **OSCE 4 (Phase 4)**: Uses "Phase 4 OSCE Exam"

---

## 📋 Required CSV Columns

### 🔵 Common Columns (All Scripts)

| Purpose                 | Column Names (alternatives)                           |
| ----------------------- | ----------------------------------------------------- |
| **Year Identification** | `Class` (or "Entry Year", "Year", "Graduating Class") |

### 🔵 Demographics Script Columns

| Variable             | Required Column Names (alternatives)                                     |
| -------------------- | ------------------------------------------------------------------------ |
| **Sex**              | `Sex` (or "Gender", "sex", "gender")                                     |
| **Campus**           | `Campus` (or "campus", "Location", "Site")                               |
| **Date of Birth**    | `Date Of Birth` (or "DOB", "Birth Date", "Birthdate")                    |
| **Province**         | `High School Province` (or "Province", "State", "Region", "HS Province") |
| **Education Equity** | `Education Equity` (or "Equity", "Education_Equity", "Diversity")        |

**Special Logic**:

- **Mature Students**: Calculated as students 21+ years old at program entry
- **Province Grouping**:
  - `NS` = Nova Scotia
  - `NB` = New Brunswick
  - `PEI` = Prince Edward Island
  - `CAN` = Other Canadian provinces
  - `OTHERS` = Blank/international

---

### 🔵 Admission Variables Script Columns

| Variable                       | Required Column Names (alternatives)                                                    |
| ------------------------------ | --------------------------------------------------------------------------------------- |
| **GPA**                        | `GPA` (or "Grade Point Average", "grade_point_average")                                 |
| **Dal GPA (15)**               | `Dal GPA (15)` (or "Dal-GPA", "Dal GPA Score (15)", "DalGPA")                           |
| **MCAT**                       | `MCAT` (or "MCAT Score", "MCAT_Score")                                                  |
| **Dal MCAT (10)**              | `Dal MCAT (10)` (or "DalMCATScore10", "Dal MCAT Score (10)")                            |
| **Supplemental (20)**          | `Supplemental (20)` (or "Supplemental Score (20)", "Supp Score")                        |
| **Essay (10)**                 | `Short Answer/Essay (10)` (or "Essay Score (10)", "Essay Score")                        |
| **Discretion (5)**             | `Discretion (5)` (or "Discretionary Score (5)", "Discretionary Score")                  |
| **Total Supp/Essay/Disc (35)** | `Total Supp/SA/Disc (35)` (or "Total Supp Essay Score", "Total Supplemental Score")     |
| **MMI (40)**                   | `MMI (40)` (or "Total MMI Score (40)", "Total MMI Score", "MMI Score")                  |
| **Total Score (100)**          | `Total Dal Score (100)` (or "Total Application Score (100)", "Total Application Score") |

---

### 🔵 Med 1 Courses Script Columns

| Course                | Primary Column              | Fallback Column          | Deferred Columns                                                                       |
| --------------------- | --------------------------- | ------------------------ | -------------------------------------------------------------------------------------- |
| **Foundations**       | `Foundations Average`       | `Foundations Exam`       | N/A                                                                                    |
| **Host Defence**      | `Host Defence Exam`         | N/A                      | `Host Defence Deferred Exam`                                                           |
| **Metabolism 1**      | `Metabolism 1 Average`      | `Metabolism 1 Exam`      | N/A                                                                                    |
| **Human Development** | `Human Development Average` | `Human Development Exam` | N/A                                                                                    |
| **Pro Comp 1**        | `Pro Comp 1 Exam`           | N/A                      | `Pro Comp 1 Deferred Exam`, `Pro Comp 1 Deferred Exam.1`, `Pro Comp 1 Deferred Exam.2` |
| **OSCE 1**            | `Skilled Clinician 1 Exam`  | N/A                      | N/A                                                                                    |
| **Med 1 Average**     | `Med 1 Average`             | N/A                      | N/A                                                                                    |

**Priority Logic**:

1. Try "Average" column first (if exists)
2. Fall back to "Exam" column (if Average is blank/missing)
3. For blank cells in Exam, use "Deferred Exam" columns

---

### 🔵 Med 2 Courses Script Columns

| Course            | Primary Column                          | Fallback Column | Deferred Columns           |
| ----------------- | --------------------------------------- | --------------- | -------------------------- |
| **Neuroscience**  | `Neuroscience Average`                  | N/A             | N/A                        |
| **Metabolism 2**  | `Metabolism 2 Average`                  | N/A             | N/A                        |
| **MSK/Derm**      | `Musculoskeletal & Dermatology Average` | N/A             | N/A                        |
| **Integration**   | `Integration Exam`                      | N/A             | N/A                        |
| **Pro Comp 2**    | `Pro Comp 2 Exam`                       | N/A             | `Pro Comp 2 Deferred Exam` |
| **OSCE 2**        | `Skilled Clinician 2 Exam`              | N/A             | N/A                        |
| **Med 2 Average** | `Med 2 Average`                         | N/A             | N/A                        |

**Note**: Integration Exam may not exist in years 2025-2027 and will be skipped if missing.

---

### 🔵 OSCE 3 & 4 Script Columns

| Course               | Primary Column      | Fallback Column | Deferred Columns |
| -------------------- | ------------------- | --------------- | ---------------- |
| **OSCE 3 (Phase 3)** | `Phase 3 OSCE Exam` | N/A             | N/A              |
| **OSCE 4 (Phase 4)** | `Phase 4 OSCE Exam` | N/A             | N/A              |

**Note**: OSCE 3 & 4 are available for most years. No deferred exams or fallback columns.

---

## 🧮 Calculation Methods

### Statistical Metrics

All quantitative variables use:

- **Mean (m)**: Average of all non-blank values
- **Standard Deviation (sd)**: Sample standard deviation using Bessel's correction (N-1)

```python
mean = values.mean()
std = values.std()  # Uses ddof=1 by default (sample SD)
```

**Excel Equivalent**: Use `=STDEV.S(range)` or `=STDEV(range)` to match results

---

### Demographics Calculations

#### 1. **Sex**

```
Female: count (percentage%)
Male: count (percentage%)
Undeclared: count (percentage%)
```

#### 2. **Campus**

```
Halifax: count (percentage%)
DMNB: count (percentage%)
```

#### 3. **Mature Students**

Calculated as students aged **21 or older** at program entry:

```python
age_at_entry = entry_year - birth_year
mature = age >= 21
```

#### 4. **Province Groups**

Mapping logic:

```python
if province == "Nova Scotia" or province == "NS":
    group = "NS"
elif province == "New Brunswick" or province == "NB":
    group = "NB"
elif province == "Prince Edward Island" or province == "PEI":
    group = "PEI"
elif province in OTHER_CANADIAN_PROVINCES:
    group = "CAN"
else:  # Blank or international
    group = "OTHERS"
```

Output format:

```
NS: count (percentage%)
NB: count (percentage%)
PEI: count (percentage%)
CAN: count (percentage%)
OTHERS: count (percentage%)
```

#### 5. **Education Equity**

```
None: count (percentage%)  # Blank or "None"
(EE): count (percentage%)  # Any value indicating equity status
```

---

### Admission Variables Calculations

For each variable:

1. Convert column to numeric (non-numeric → NaN)
2. Remove blank/NaN values
3. Calculate mean and sample standard deviation
4. Format as: `m=XX.XXXX (sd=XX.XXXX)`

**Example**: GPA calculation

```python
gpa_values = pd.to_numeric(df['GPA'], errors='coerce').dropna()
mean_gpa = gpa_values.mean()
std_gpa = gpa_values.std()  # Sample SD: divides by (n-1)
result = f"m={mean_gpa:.4f} (sd={std_gpa:.4f})"
```

---

### Med 1 & Med 2 Course Calculations

#### Priority Logic (for courses with multiple columns):

**Example: Foundations**

```python
# Step 1: Try "Foundations Average" column
if "Foundations Average" exists and has values:
    use "Foundations Average"
else:
    # Step 2: Fall back to "Foundations Exam"
    use "Foundations Exam"
```

**Example: Pro Comp 1 (with deferred exams)**

```python
# Step 1: Start with regular exam
values = df["Pro Comp 1 Exam"]

# Step 2: Fill blank cells with Deferred Exam
if "Pro Comp 1 Deferred Exam" exists:
    values = values.fillna(df["Pro Comp 1 Deferred Exam"])

# Step 3: Fill remaining blanks with Deferred Exam.1
if "Pro Comp 1 Deferred Exam.1" exists:
    values = values.fillna(df["Pro Comp 1 Deferred Exam.1"])

# Step 4: Fill remaining blanks with Deferred Exam.2
if "Pro Comp 1 Deferred Exam.2" exists:
    values = values.fillna(df["Pro Comp 1 Deferred Exam.2"])

# Step 5: Calculate statistics on combined values
values = values.dropna()  # Remove remaining blanks
mean = values.mean()
std = values.std()
```

#### Statistical Calculation:

```python
# Convert to numeric, remove blanks
values = pd.to_numeric(df[column_name], errors='coerce').dropna()

# Calculate mean and sample standard deviation
mean_val = values.mean()
std_val = values.std()  # Sample SD with N-1

# Format with 4 decimal places
result = f"m={mean_val:.4f} (sd={std_val:.4f})"
```

---

## 📤 Output Format

### Demographics CSV Format

```csv
Variable,2023
Variable,2023 (n=125)
Sex,"Female:62(50%), Male:55(44%), Undeclared:8(6%)"
Campus,"Halifax:98(78%), DMNB:27(22%)"
No. of Mature Students,14(11%)
Province,"NS:60(48%), NB:26(21%), PEI:6(5%), CAN:15(12%), OTHERS:18(14%)"
Education Equity,"None:114(91%), (EE):11(9%)"
```

### Admission Variables CSV Format

```csv
Variable,2023
Variable,2023 (n=125)
Grade Point Average (GPA),m=3.8828 (sd=0.1196)
Dal-GPA (out of 15),m=13.8276 (sd=1.1962)
MCAT,m=510.2586 (sd=4.3840)
DalMCATScore10 (out of 10),m=7.5690 (sd=1.0149)
Supplemental Score (out of 20),m=13.3198 (sd=1.7196)
Essay Score (out of 10),m=6.5977 (sd=0.9917)
Discretionary Score (out of 5),m=2.8130 (sd=0.6745)
Total Supp Essay Score (out of 35),m=21.0939 (sd=6.4467)
Total MMI Score (out of 40),m=29.3207 (sd=2.6976)
Total Application Score (out of 100),m=73.4478 (sd=4.2346)
```

### Med 1/Med 2 CSV Format

```csv
Course,Statistics
Foundations,m=80.0001 (sd=8.0007)
Host Defence,m=79.9998 (sd=8.0004)
Metabolism 1,m=80.0018 (sd=7.1568)
Human Development,m=79.9996 (sd=6.9800)
Pro Comp 1,m=80.0000 (sd=8.0012)
OSCE 1 (Skilled Clinician 1),m=79.2443 (sd=3.8402)
Med 1 Average,m=79.8056 (sd=6.0282)
```

### OSCE 3-4 CSV Format

```csv
Course,Statistics
OSCE 3 (Phase 3),m=79.1553 (sd=6.1288)
OSCE 4 (Phase 4),m=78.4562 (sd=3.9648)
```

---

## 🔍 Data Notes

### Scaled vs. Unscaled Data

The current CSV files are **scaled/normalized** data (indicated by "_scaled_" in filenames). This means:

- Most course averages center around **80.00** (by design)
- Standard deviations are normalized to around **8.00**
- This is intentional normalization for comparing cohorts across years

If you need raw/unscaled scores, ensure your CSV files contain the original data.

### Decimal Precision

All statistics are displayed with **4 decimal places** to show true variation:

- `m=80.0001 (sd=8.0007)` shows the actual values
- Two decimal places would show `m=80.00 (sd=8.00)`, hiding small differences

---

## ❓ Troubleshooting

### Issue: "No 'Class of \_\_\_\_' files found"

**Solution**:

- Check that CSV files are in `Data/Main Data/` folder
- Verify filenames start with "Class of YYYY"

### Issue: "Column not found"

**Solution**:

- Check the [Required CSV Columns](#required-csv-columns) section
- The script uses fuzzy matching for column names
- Manually map columns when prompted

### Issue: "All results show 80.00"

**Solution**:

- Your data is likely scaled/normalized (check for "_scaled_" in filename)
- Use 4 decimal places to see actual variation: run scripts again (already configured)
- Compare with unscaled data if available

### Issue: Missing courses in output

**Solution**:

- Check console output for "⚠ Skipped courses" message
- Some years may not have certain courses (e.g., Integration in Med 2)
- Verify column names in your CSV match expected names

### Issue: Wrong year detected

**Solution**:

- Check the "Class" column in your CSV
- Format should be: "Class of 2027" (exact format)
- Alternative: "Entry Year", "Year", or "Graduating Class" columns

---

## 📞 Support

For questions or issues:

1. **Run the test suite first**: `cd Tests && python test_all_scripts.py`
2. Check [Required CSV Columns](#required-csv-columns) section
3. Review [Calculation Methods](#calculation-methods)
4. Check console output for error messages
5. Verify CSV file format and column names
6. See [Tests/README.md](Tests/README.md) for debugging guidance

---

## 📝 Version History

**Version 1.0** (February 2026)

- Initial release
- Automated processing of all years (2020-2029)
- Five analysis scripts (demographics, admission variables, Med 1, Med 2, OSCE 3-4)
- 4 decimal place precision
- Intelligent column mapping with fuzzy matching
- Deferred exam support
- Province grouping and mature student calculations
- Comprehensive test suite (~195 tests) for validation

---

## 📜 License

Internal use for Dalhousie University Medical School admission analysis.

---

_Last Updated: February 14, 2026_
