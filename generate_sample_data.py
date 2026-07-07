"""
Utility script to generate a realistic sample patient dataset.
Run this once to create sample_data/patients.csv for demo/testing purposes.
"""
import numpy as np
import pandas as pd

np.random.seed(42)

N = 500

genders = np.random.choice(["Male", "Female"], size=N, p=[0.49, 0.51])
ages = np.random.normal(45, 18, N).clip(1, 95).astype(int)

diseases = np.random.choice(
    ["Hypertension", "Diabetes", "Heart Disease", "Asthma",
     "Obesity", "Arthritis", "None", "Thyroid Disorder"],
    size=N,
    p=[0.18, 0.15, 0.10, 0.08, 0.12, 0.09, 0.20, 0.08]
)

# BMI correlated loosely with age/disease
base_bmi = np.random.normal(26, 5, N)
bmi = base_bmi.clip(14, 55).round(1)

# Blood pressure: systolic/diastolic, correlated with age
systolic = (100 + ages * 0.35 + np.random.normal(0, 10, N)).clip(85, 200).round().astype(int)
diastolic = (60 + ages * 0.15 + np.random.normal(0, 8, N)).clip(50, 130).round().astype(int)

cholesterol = np.random.normal(190, 35, N).clip(120, 320).round().astype(int)
heart_rate = np.random.normal(75, 12, N).clip(45, 130).round().astype(int)
glucose = np.random.normal(100, 25, N).clip(60, 300).round().astype(int)

smoker = np.random.choice(["Yes", "No"], size=N, p=[0.22, 0.78])

df = pd.DataFrame({
    "PatientID": [f"P{str(i).zfill(4)}" for i in range(1, N + 1)],
    "Age": ages,
    "Gender": genders,
    "Disease": diseases,
    "BMI": bmi,
    "Systolic_BP": systolic,
    "Diastolic_BP": diastolic,
    "Cholesterol": cholesterol,
    "Heart_Rate": heart_rate,
    "Glucose": glucose,
    "Smoker": smoker,
})

df.to_csv("sample_data/patients.csv", index=False)
print("Sample dataset created at sample_data/patients.csv")
print(df.head())
