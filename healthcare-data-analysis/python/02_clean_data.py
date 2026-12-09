"""
Step 2 - Clean the raw healthcare data (same logic you would do in Excel,
but reproducible). Every decision is logged to docs/cleaning_log.txt.
"""
import numpy as np
import pandas as pd

raw = pd.read_csv("data/raw/healthcare_raw.csv")
df = raw.copy()
log = []

def note(msg):
    log.append(msg)
    print(msg)

note(f"Raw shape: {df.shape}")

# 1. Remove exact duplicate rows
before = len(df)
df = df.drop_duplicates()
note(f"Removed {before - len(df)} duplicate rows")

# 2. Standardise text columns (trim spaces, consistent case)
for col in ["gender", "medical_condition", "hospital", "doctor",
            "insurance_provider", "admission_type", "outcome"]:
    df[col] = df[col].astype("string").str.strip()
df["gender"] = df["gender"].str.title()
df["medical_condition"] = df["medical_condition"].str.title()
df["hospital"] = df["hospital"].str.title()
note("Standardised text columns (trim + proper case)")

# 3. Fix impossible ages -> missing, then impute with median
bad_age = (~df["age"].between(0, 110)) & df["age"].notna()
note(f"Found {bad_age.sum()} impossible age values -> set to NaN")
df.loc[bad_age, "age"] = np.nan
n_missing_age = df["age"].isna().sum()
df["age"] = df["age"].fillna(df["age"].median()).astype(int)
note(f"Imputed {n_missing_age} missing ages with median")

# 4. Negative billing -> missing; impute with median of the same condition
bad_bill = df["billing_amount"] < 0
note(f"Found {bad_bill.sum()} negative billing amounts -> set to NaN")
df.loc[bad_bill, "billing_amount"] = np.nan
n_missing_bill = df["billing_amount"].isna().sum()
df["billing_amount"] = df["billing_amount"].fillna(
    df.groupby("medical_condition")["billing_amount"].transform("median")
).round(2)
note(f"Imputed {n_missing_bill} missing bills with median per condition")

# 5. Missing insurer -> 'Unknown'
n_ins = df["insurance_provider"].isna().sum()
df["insurance_provider"] = df["insurance_provider"].fillna("Unknown")
note(f"Filled {n_ins} missing insurance providers with 'Unknown'")

# 6. Dates -> datetime, drop rows where discharge < admission, derive stay
df["admission_date"] = pd.to_datetime(df["admission_date"])
df["discharge_date"] = pd.to_datetime(df["discharge_date"])
bad_dates = df["discharge_date"] < df["admission_date"]
note(f"Dropped {bad_dates.sum()} rows with discharge before admission")
df = df[~bad_dates].copy()

# 7. Feature engineering
df["length_of_stay"] = (df["discharge_date"] - df["admission_date"]).dt.days
df["age_group"] = pd.cut(df["age"], bins=[0, 17, 35, 50, 65, 120],
                         labels=["0-17", "18-35", "36-50", "51-65", "65+"])
df["admission_year"] = df["admission_date"].dt.year
df["admission_month"] = df["admission_date"].dt.to_period("M").astype(str)
df["is_readmitted"] = (df["readmitted_30d"] == "Yes").astype(int)

# Same-day discharges (0 days) are valid day-care cases; keep but flag
df["same_day_discharge"] = (df["length_of_stay"] == 0).astype(int)

df = df.reset_index(drop=True)
note(f"Clean shape: {df.shape}")
note(f"Remaining nulls: {int(df.isna().sum().sum())}")

df.to_csv("data/cleaned/healthcare_clean.csv", index=False)
with open("docs/cleaning_log.txt", "w") as f:
    f.write("\n".join(log))
