# Power BI Dashboard Guide

Power BI Desktop is Windows-only and can't be generated from code, so this guide gives you everything to build the `.pbix` in about 60-90 minutes. Save it as `powerbi/Healthcare_Dashboard.pbix`, export a PDF and a screenshot to this folder, and commit them.

## 1. Load data
Home → Get Data → Text/CSV → `data/cleaned/healthcare_clean.csv` → Transform Data.
Check types: `admission_date`, `discharge_date` = Date; `age`, `length_of_stay`, `is_readmitted` = Whole number; `billing_amount` = Fixed decimal. Close & Apply.
(Alternative: Get Data → MySQL database → table `admissions`.)

## 2. Date table (Modeling → New table)
```DAX
DateTable =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2023, 1, 1 ), DATE ( 2025, 1, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Month No", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "MMM" ),
    "YearMonth", FORMAT ( [Date], "YYYY-MM" )
)
```
Relate `DateTable[Date]` → `healthcare_clean[admission_date]` (many-to-one). Sort `Month` by `Month No`.

## 3. DAX measures
```DAX
Total Admissions   = COUNTROWS ( healthcare_clean )
Total Revenue      = SUM ( healthcare_clean[billing_amount] )
Avg Bill           = AVERAGE ( healthcare_clean[billing_amount] )
Avg Length of Stay = AVERAGE ( healthcare_clean[length_of_stay] )
Readmission Rate   = DIVIDE ( SUM ( healthcare_clean[is_readmitted] ), [Total Admissions] )
Mortality Rate     =
DIVIDE (
    CALCULATE ( [Total Admissions], healthcare_clean[outcome] = "Deceased" ),
    [Total Admissions]
)
Revenue Share %    =
DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], ALL ( healthcare_clean[medical_condition] ) ) )
Revenue LY         = CALCULATE ( [Total Revenue], SAMEPERIODLASTYEAR ( DateTable[Date] ) )
Revenue YoY %      = DIVIDE ( [Total Revenue] - [Revenue LY], [Revenue LY] )
High Risk Patients =
CALCULATE ( [Total Admissions], healthcare_clean[age] > 60, healthcare_clean[length_of_stay] > 7 )
```

## 4. Page layout (16:9)
**Page 1 - Executive Overview**
- Top row, 5 KPI cards: Total Admissions, Total Revenue, Avg Length of Stay, Readmission Rate, Mortality Rate
- Left: Clustered bar, Revenue by `medical_condition`
- Middle: Line chart, Admissions by `DateTable[YearMonth]`
- Right: Donut, Admissions by `admission_type`
- Slicers (top or left): Year, Hospital, Gender, Age Group

**Page 2 - Patient and Risk Analysis**
- Column chart: Readmission Rate by `age_group`
- Matrix heatmap: `medical_condition` (rows) × `age_group` (columns), value = Readmission Rate, with conditional colour scale
- Scatter: x = Avg Length of Stay, y = Avg Bill, details = condition, size = patients
- Card: High Risk Patients

**Page 3 - Hospital and Insurance**
- Table: Hospital scorecard (Admissions, Avg Stay, Avg Bill, Readmission Rate, Mortality Rate) with data bars
- Bar chart: Avg Bill by `insurance_provider`
- Top N filter: top 5 doctors by patient count

## 5. Design tips
- One accent colour (blue), red only for risk metrics (readmission, mortality).
- Titles should state the insight, e.g. "Cancer and Heart Disease drive 38% of revenue".
- Turn on Sync slicers across pages; add a tooltip page for condition detail.
- Keep to 3 pages, aligned grid, no pie charts with more than 5 slices.

## 6. Publish
File → Export → PDF. Add the PDF and 2-3 screenshots to `powerbi/`, then reference them in the README. Publishing to Power BI Service needs a work/school account; a PDF and screenshots are enough for a portfolio.
