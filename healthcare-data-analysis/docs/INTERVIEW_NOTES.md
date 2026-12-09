# Interview Preparation: Healthcare Data Analysis Project

## 30-second pitch
"I built an end-to-end healthcare analytics project. I took a messy hospital admissions dataset, cleaned it in Python, answered business questions in MySQL, explored it with Pandas and Seaborn, and built a Power BI dashboard. The key finding was that patients over 60 with stays longer than 7 days are readmitted at about 22%, double the baseline, so I recommended targeted post-discharge follow-up."

## 2-minute walkthrough (STAR style)
- **Situation:** A hospital wants to cut costs and readmissions but data is messy and spread across fields.
- **Task:** Clean it, find the cost and readmission drivers, and present them to non-technical managers.
- **Action:** Removed duplicates, fixed impossible values, imputed missing data with documented rules, engineered features (length of stay, age group), queried in SQL, visualised in Python, built a Power BI dashboard.
- **Result:** Identified the high-risk segment, showed Heart Disease and Cancer drive the most cost, and showed stay length is the main cost lever.

## Questions you will likely get

**Why median imputation instead of mean?**
Billing and age have outliers/skew; the median is robust. For billing I used the median per condition because costs differ hugely between conditions.

**Why did you drop rows with discharge before admission but keep age outliers?**
A reversed date can't be repaired without guessing, and it was only 12 rows. Impossible ages were likely entry errors in a field I could reasonably impute without biasing results.

**What would you do differently with real data?**
Check with the data owner about the impossible values, use patient-level IDs to define true 30-day readmission (my flag is given, not derived), and risk-adjust hospital comparisons for case mix.

**Is the dataset real?**
No, synthetic and privacy-safe, created to mimic hospital data with injected quality issues. The pipeline is the point, and it runs on any dataset with these columns.

**Correlation of 0.75 between stay and billing: causation?**
No. It's expected since billing includes per-day charges, but severity of illness likely drives both. It shows where to look, not what causes what.

**Explain a window function you used.**
`LAG(admissions) OVER (ORDER BY admission_month)` fetches the previous month's value so I can compute month-over-month growth in one pass without a self-join. `RANK() OVER (PARTITION BY hospital ...)` ranks conditions within each hospital.

**WHERE vs HAVING?**
WHERE filters rows before grouping; HAVING filters groups after aggregation. I used HAVING to find doctors with above-average patient loads.

**What DAX measure are you proudest of?**
`Readmission Rate = DIVIDE(SUM(is_readmitted), [Total Admissions])`: it responds correctly to every slicer, and DIVIDE handles zero denominators safely. Also `Revenue YoY %` with `SAMEPERIODLASTYEAR`.

**How did you validate your work?**
Cross-checked SQL results against Pandas results, checked row counts before and after each cleaning step (logged in `docs/cleaning_log.txt`), and confirmed zero nulls at the end.

**What are the limitations?**
Synthetic data, no risk adjustment, simple imputation, no statistical significance tests on hospital differences.

## Numbers to remember
5,060 raw rows → 4,988 clean · readmission 11.0% · high-risk segment 21.9% vs 10.0% · avg stay 5.65 days · stay-vs-bill correlation 0.75 · Cancer avg stay 10.2 days
