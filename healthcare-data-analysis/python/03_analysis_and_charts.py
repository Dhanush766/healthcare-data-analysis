"""
Step 3 - Exploratory analysis with Pandas/NumPy and charts with
Matplotlib/Seaborn. Prints findings to the console and to docs/findings.txt,
and saves PNG charts into charts/.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", context="notebook")
PALETTE = "Blues_d"
df = pd.read_csv("data/cleaned/healthcare_clean.csv", parse_dates=["admission_date", "discharge_date"])
findings = []

def say(msg=""):
    print(msg)
    findings.append(str(msg))

def save(name):
    plt.tight_layout()
    plt.savefig(f"charts/{name}.png", dpi=150)
    plt.close()

# ---------- KPIs ----------
say("=== HEADLINE KPIs ===")
say(f"Total admissions     : {len(df):,}")
say(f"Average age          : {df['age'].mean():.1f}")
say(f"Average stay (days)  : {df['length_of_stay'].mean():.2f}")
say(f"Total billing        : {df['billing_amount'].sum():,.0f}")
say(f"Average bill         : {df['billing_amount'].mean():,.0f}")
say(f"30-day readmission   : {df['is_readmitted'].mean()*100:.2f}%")
say(f"Mortality rate       : {(df['outcome'] == 'Deceased').mean()*100:.2f}%")

# ---------- Condition analysis ----------
cond = (df.groupby("medical_condition")
          .agg(patients=("patient_id", "count"),
               avg_bill=("billing_amount", "mean"),
               total_billed=("billing_amount", "sum"),
               avg_stay=("length_of_stay", "mean"),
               readmit_rate=("is_readmitted", "mean"))
          .sort_values("total_billed", ascending=False))
cond["readmit_rate"] *= 100
say("\n=== BY MEDICAL CONDITION ===")
say(cond.round(1).to_string())

top_rev = cond.index[0]
share = cond["total_billed"].iloc[0] / cond["total_billed"].sum() * 100
say(f"\nInsight: {top_rev} generates {share:.1f}% of total billing "
    f"despite being only {cond['patients'].iloc[0] / len(df) * 100:.1f}% of patients.")

# Chart 1 - patients per condition
plt.figure(figsize=(9, 5))
order = df["medical_condition"].value_counts().index
sns.countplot(data=df, y="medical_condition", order=order, color="#2f6fab")
plt.title("Number of Patients by Medical Condition")
plt.xlabel("Patients"); plt.ylabel("")
save("01_patients_by_condition")

# Chart 2 - average bill per condition
plt.figure(figsize=(9, 5))
ordered = cond.sort_values("avg_bill", ascending=False)
sns.barplot(x=ordered["avg_bill"], y=ordered.index, color="#2f6fab")
plt.title("Average Billing Amount by Condition")
plt.xlabel("Average bill"); plt.ylabel("")
save("02_avg_bill_by_condition")

# ---------- Age ----------
plt.figure(figsize=(9, 5))
sns.histplot(df["age"], bins=25, kde=True, color="#2f6fab")
plt.title("Age Distribution of Patients")
plt.xlabel("Age")
save("03_age_distribution")

age_tbl = (df.groupby("age_group", observed=True)
             .agg(patients=("patient_id", "count"),
                  avg_bill=("billing_amount", "mean"),
                  avg_stay=("length_of_stay", "mean"),
                  readmit=("is_readmitted", "mean")))
age_tbl["readmit"] *= 100
age_tbl = age_tbl.reindex(["0-17", "18-35", "36-50", "51-65", "65+"])
say("\n=== BY AGE GROUP ===")
say(age_tbl.round(1).to_string())

plt.figure(figsize=(8, 5))
sns.barplot(x=age_tbl.index, y=age_tbl["readmit"], color="#c0504d")
plt.title("30-Day Readmission Rate by Age Group")
plt.ylabel("Readmission rate (%)"); plt.xlabel("Age group")
save("04_readmission_by_age_group")

# ---------- Length of stay ----------
plt.figure(figsize=(9, 5))
sns.boxplot(data=df, x="medical_condition", y="length_of_stay", order=cond.index, color="#9ec3e6")
plt.xticks(rotation=35, ha="right")
plt.title("Length of Stay by Condition")
plt.xlabel(""); plt.ylabel("Days")
save("05_stay_by_condition_boxplot")

# ---------- Monthly trend ----------
monthly = (df.groupby("admission_month")
             .agg(admissions=("patient_id", "count"), revenue=("billing_amount", "sum"))
             .reset_index())
plt.figure(figsize=(11, 5))
plt.plot(monthly["admission_month"], monthly["admissions"], marker="o", color="#2f6fab")
plt.xticks(rotation=60, ha="right")
plt.title("Monthly Admissions Trend")
plt.ylabel("Admissions"); plt.xlabel("")
save("06_monthly_admissions_trend")

# ---------- Hospital scorecard ----------
hosp = (df.groupby("hospital")
          .agg(admissions=("patient_id", "count"),
               avg_stay=("length_of_stay", "mean"),
               avg_bill=("billing_amount", "mean"),
               readmit=("is_readmitted", "mean"),
               mortality=("outcome", lambda s: (s == "Deceased").mean())))
hosp[["readmit", "mortality"]] *= 100
say("\n=== HOSPITAL SCORECARD ===")
say(hosp.round(2).to_string())

# ---------- Insurance ----------
plt.figure(figsize=(9, 5))
ins = df.groupby("insurance_provider")["billing_amount"].mean().sort_values()
sns.barplot(x=ins.values, y=ins.index, color="#2f6fab")
plt.title("Average Bill by Insurance Provider")
plt.xlabel("Average bill"); plt.ylabel("")
save("07_avg_bill_by_insurer")

# ---------- Correlation ----------
num = df[["age", "length_of_stay", "billing_amount", "is_readmitted"]]
corr = num.corr()
plt.figure(figsize=(6, 5))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="Blues", vmin=-1, vmax=1)
plt.title("Correlation Matrix")
save("08_correlation_heatmap")
say("\n=== CORRELATIONS ===")
say(corr.round(2).to_string())

# ---------- Readmission risk (NumPy/pandas) ----------
df["high_risk"] = np.where((df["age"] > 60) & (df["length_of_stay"] > 7), 1, 0)
rr = df.groupby("high_risk")["is_readmitted"].mean() * 100
say("\n=== READMISSION: high-risk (age>60 and stay>7d) vs others ===")
say(f"Others   : {rr.get(0, np.nan):.2f}%")
say(f"High risk: {rr.get(1, np.nan):.2f}%  "
    f"({int(df['high_risk'].sum())} patients)")

# ---------- Outliers in billing (IQR) ----------
q1, q3 = df["billing_amount"].quantile([0.25, 0.75])
iqr = q3 - q1
outliers = df[df["billing_amount"] > q3 + 1.5 * iqr]
say(f"\nBilling outliers (IQR rule): {len(outliers)} "
    f"({len(outliers) / len(df) * 100:.1f}% of admissions)")
say(outliers["medical_condition"].value_counts().head(3).to_string())

with open("docs/findings.txt", "w") as f:
    f.write("\n".join(findings))
print("\nCharts saved to charts/")
