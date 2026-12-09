"""
Step 1 - Generate a realistic (synthetic) hospital admissions dataset.

Why synthetic? It contains NO real patient information (privacy-safe) and I
deliberately inject common data-quality problems (missing values, duplicates,
inconsistent text, impossible values) so the cleaning step is meaningful.

You can replace data/raw/healthcare_raw.csv with any real public dataset
(e.g. Kaggle "Healthcare Dataset") that has similar columns.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 5000

conditions = ["Diabetes", "Hypertension", "Asthma", "Cancer", "Arthritis",
              "Obesity", "Heart Disease", "Infection"]
cond_p = [0.18, 0.20, 0.12, 0.07, 0.10, 0.13, 0.10, 0.10]
cond_cost = {"Diabetes": 18000, "Hypertension": 14000, "Asthma": 11000,
             "Cancer": 65000, "Arthritis": 15000, "Obesity": 13000,
             "Heart Disease": 48000, "Infection": 9000}
cond_stay = {"Diabetes": 5, "Hypertension": 4, "Asthma": 3, "Cancer": 9,
             "Arthritis": 4, "Obesity": 4, "Heart Disease": 8, "Infection": 3}

hospitals = ["Apollo Care", "City General", "Sunrise Medical", "Green Valley Hospital", "Lotus Clinic"]
doctors = [f"Dr. {n}" for n in ["Rao", "Sharma", "Reddy", "Iyer", "Khan", "Patel", "Nair", "Das", "Mehta", "Singh"]]
insurers = ["Star Health", "HDFC Ergo", "ICICI Lombard", "Niva Bupa", "Government Scheme", "Self Pay"]
admission_types = ["Emergency", "Elective", "Urgent"]
outcomes = ["Improved", "Stable", "Referred", "Deceased"]

age = np.clip(rng.normal(48, 18, N), 1, 95).astype(int)
condition = rng.choice(conditions, N, p=cond_p)
adm_type = rng.choice(admission_types, N, p=[0.45, 0.35, 0.20])

admit = pd.to_datetime("2023-01-01") + pd.to_timedelta(rng.integers(0, 730, N), unit="D")
base_stay = np.array([cond_stay[c] for c in condition])
stay = np.maximum(1, rng.poisson(base_stay + (age > 60) * 2 + (adm_type == "Emergency") * 1))
discharge = admit + pd.to_timedelta(stay, unit="D")

base_cost = np.array([cond_cost[c] for c in condition])
bill = (base_cost * rng.lognormal(0, 0.25, N) + stay * 2500 + (age > 60) * 3000).round(2)

# Readmission more likely for older, longer-stay, serious conditions
risk = 0.05 + 0.10 * (age > 60) + 0.08 * (stay > 7) + 0.07 * np.isin(condition, ["Heart Disease", "Cancer"])
readmitted = np.where(rng.random(N) < risk, "Yes", "No")

# Outcome
p_dead = 0.01 + 0.03 * np.isin(condition, ["Cancer", "Heart Disease"]) + 0.02 * (age > 70)
outcome = np.where(rng.random(N) < p_dead, "Deceased",
                   rng.choice(["Improved", "Stable", "Referred"], N, p=[0.62, 0.28, 0.10]))

df = pd.DataFrame({
    "patient_id": [f"P{100000 + i}" for i in range(N)],
    "patient_name": [f"Patient_{i}" for i in range(N)],   # anonymised
    "age": age,
    "gender": rng.choice(["Male", "Female"], N, p=[0.49, 0.51]),
    "blood_type": rng.choice(["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], N,
                             p=[0.22, 0.04, 0.30, 0.04, 0.08, 0.02, 0.27, 0.03]),
    "medical_condition": condition,
    "admission_date": admit.strftime("%Y-%m-%d"),
    "discharge_date": discharge.strftime("%Y-%m-%d"),
    "admission_type": adm_type,
    "hospital": rng.choice(hospitals, N),
    "doctor": rng.choice(doctors, N),
    "insurance_provider": rng.choice(insurers, N, p=[0.2, 0.18, 0.17, 0.12, 0.18, 0.15]),
    "billing_amount": bill,
    "readmitted_30d": readmitted,
    "outcome": outcome,
})

# ---- Inject realistic data-quality problems ----
def pick(frac):
    return rng.choice(N, int(N * frac), replace=False)

df.loc[pick(0.03), "age"] = np.nan
df.loc[pick(0.02), "billing_amount"] = np.nan
df.loc[pick(0.015), "insurance_provider"] = np.nan
df.loc[pick(0.01), "age"] = -1                 # impossible value
df.loc[pick(0.005), "age"] = 250               # impossible value
df.loc[pick(0.01), "billing_amount"] = -500    # impossible value
# inconsistent text (case / spaces)
idx = pick(0.04)
df.loc[idx, "gender"] = df.loc[idx, "gender"].str.lower()
idx = pick(0.04)
df.loc[idx, "medical_condition"] = df.loc[idx, "medical_condition"].str.upper() + " "
idx = pick(0.03)
df.loc[idx, "hospital"] = " " + df.loc[idx, "hospital"].str.lower()
# discharge before admission (bad dates)
idx = pick(0.005)
df.loc[idx, "discharge_date"] = df.loc[idx, "admission_date"]
df.loc[idx[: len(idx) // 2], "discharge_date"] = (
    pd.to_datetime(df.loc[idx[: len(idx) // 2], "admission_date"]) - pd.Timedelta(days=3)
).dt.strftime("%Y-%m-%d")
# duplicate rows
df = pd.concat([df, df.sample(60, random_state=1)], ignore_index=True)
df = df.sample(frac=1, random_state=7).reset_index(drop=True)

df.to_csv("data/raw/healthcare_raw.csv", index=False)
print(f"Raw dataset saved: {df.shape[0]} rows x {df.shape[1]} columns")
