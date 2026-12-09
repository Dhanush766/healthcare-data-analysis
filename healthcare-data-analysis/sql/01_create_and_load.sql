-- =====================================================
-- Healthcare Data Analysis | MySQL 8.x
-- Step 1: Create database, table and load cleaned CSV
-- =====================================================
CREATE DATABASE IF NOT EXISTS healthcare_db;
USE healthcare_db;

DROP TABLE IF EXISTS admissions;
CREATE TABLE admissions (
    patient_id          VARCHAR(10) PRIMARY KEY,
    patient_name        VARCHAR(30),
    age                 INT,
    gender              VARCHAR(10),
    blood_type          VARCHAR(3),
    medical_condition   VARCHAR(30),
    admission_date      DATE,
    discharge_date      DATE,
    admission_type      VARCHAR(15),
    hospital            VARCHAR(40),
    doctor              VARCHAR(30),
    insurance_provider  VARCHAR(30),
    billing_amount      DECIMAL(12,2),
    readmitted_30d      VARCHAR(3),
    outcome             VARCHAR(15),
    length_of_stay      INT,
    age_group           VARCHAR(10),
    admission_year      INT,
    admission_month     VARCHAR(7),
    is_readmitted       TINYINT,
    same_day_discharge  TINYINT
);

-- Put healthcare_clean.csv in a folder MySQL can read, then adjust the path.
-- (Or use MySQL Workbench: right-click table > Table Data Import Wizard.)
SET GLOBAL local_infile = 1;
LOAD DATA LOCAL INFILE 'data/cleaned/healthcare_clean.csv'
INTO TABLE admissions
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 LINES;

-- Sanity checks
SELECT COUNT(*) AS total_rows FROM admissions;
SELECT * FROM admissions LIMIT 5;
