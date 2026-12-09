-- =====================================================
-- Healthcare Data Analysis | MySQL 8.x
-- Step 2: Business questions answered with SQL
-- =====================================================
USE healthcare_db;

-- Q1. Headline KPIs
SELECT COUNT(*)                          AS total_admissions,
       ROUND(AVG(age), 1)                AS avg_age,
       ROUND(AVG(length_of_stay), 2)     AS avg_stay_days,
       ROUND(SUM(billing_amount), 0)     AS total_revenue,
       ROUND(AVG(billing_amount), 0)     AS avg_bill,
       ROUND(100 * AVG(is_readmitted), 2) AS readmission_rate_pct
FROM admissions;

-- Q2. Which conditions drive volume, cost and stay?
SELECT medical_condition,
       COUNT(*)                       AS patients,
       ROUND(AVG(billing_amount), 0)  AS avg_bill,
       ROUND(SUM(billing_amount), 0)  AS total_billed,
       ROUND(AVG(length_of_stay), 1)  AS avg_stay
FROM admissions
GROUP BY medical_condition
ORDER BY total_billed DESC;

-- Q3. Readmission rate by condition (higher = quality-of-care concern)
SELECT medical_condition,
       COUNT(*) AS patients,
       SUM(is_readmitted) AS readmitted,
       ROUND(100 * AVG(is_readmitted), 2) AS readmission_rate_pct
FROM admissions
GROUP BY medical_condition
ORDER BY readmission_rate_pct DESC;

-- Q4. Age-group profile
SELECT age_group,
       COUNT(*) AS patients,
       ROUND(AVG(billing_amount), 0) AS avg_bill,
       ROUND(AVG(length_of_stay), 1) AS avg_stay,
       ROUND(100 * AVG(is_readmitted), 2) AS readmission_rate_pct
FROM admissions
GROUP BY age_group
ORDER BY FIELD(age_group, '0-17', '18-35', '36-50', '51-65', '65+');

-- Q5. Hospital performance scorecard
SELECT hospital,
       COUNT(*) AS admissions,
       ROUND(AVG(length_of_stay), 2) AS avg_stay,
       ROUND(AVG(billing_amount), 0) AS avg_bill,
       ROUND(100 * AVG(is_readmitted), 2) AS readmission_rate_pct,
       ROUND(100 * SUM(outcome = 'Deceased') / COUNT(*), 2) AS mortality_rate_pct
FROM admissions
GROUP BY hospital
ORDER BY admissions DESC;

-- Q6. Monthly admissions and revenue trend
SELECT admission_month,
       COUNT(*) AS admissions,
       ROUND(SUM(billing_amount), 0) AS revenue
FROM admissions
GROUP BY admission_month
ORDER BY admission_month;

-- Q7. Month-over-month growth using a window function
WITH monthly AS (
    SELECT admission_month, COUNT(*) AS admissions
    FROM admissions
    GROUP BY admission_month
)
SELECT admission_month,
       admissions,
       LAG(admissions) OVER (ORDER BY admission_month) AS prev_month,
       ROUND(100 * (admissions - LAG(admissions) OVER (ORDER BY admission_month))
             / LAG(admissions) OVER (ORDER BY admission_month), 2) AS mom_growth_pct
FROM monthly
ORDER BY admission_month;

-- Q8. Top 3 most expensive conditions inside each hospital (RANK + CTE)
WITH ranked AS (
    SELECT hospital, medical_condition,
           ROUND(SUM(billing_amount), 0) AS total_billed,
           RANK() OVER (PARTITION BY hospital ORDER BY SUM(billing_amount) DESC) AS rnk
    FROM admissions
    GROUP BY hospital, medical_condition
)
SELECT * FROM ranked WHERE rnk <= 3 ORDER BY hospital, rnk;

-- Q9. Insurance provider mix and average claim
SELECT insurance_provider,
       COUNT(*) AS patients,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct,
       ROUND(AVG(billing_amount), 0) AS avg_bill
FROM admissions
GROUP BY insurance_provider
ORDER BY patients DESC;

-- Q10. High-risk patient segment: 65+, stay > 7 days, serious condition
SELECT medical_condition,
       COUNT(*) AS high_risk_patients,
       ROUND(100 * AVG(is_readmitted), 2) AS readmission_rate_pct
FROM admissions
WHERE age >= 65
  AND length_of_stay > 7
  AND medical_condition IN ('Heart Disease', 'Cancer')
GROUP BY medical_condition;

-- Q11. Doctors handling above-average patient load
SELECT doctor, COUNT(*) AS patients
FROM admissions
GROUP BY doctor
HAVING COUNT(*) > (SELECT COUNT(*) / COUNT(DISTINCT doctor) FROM admissions)
ORDER BY patients DESC;

-- Q12. Emergency vs elective: cost and stay comparison
SELECT admission_type,
       COUNT(*) AS patients,
       ROUND(AVG(billing_amount), 0) AS avg_bill,
       ROUND(AVG(length_of_stay), 1) AS avg_stay
FROM admissions
GROUP BY admission_type;

-- Q13. A reusable VIEW for Power BI to connect to
CREATE OR REPLACE VIEW vw_admissions_summary AS
SELECT medical_condition, hospital, age_group, gender, admission_type,
       insurance_provider, admission_month,
       COUNT(*) AS patients,
       SUM(billing_amount) AS revenue,
       AVG(length_of_stay) AS avg_stay,
       SUM(is_readmitted) AS readmissions
FROM admissions
GROUP BY medical_condition, hospital, age_group, gender, admission_type,
         insurance_provider, admission_month;
