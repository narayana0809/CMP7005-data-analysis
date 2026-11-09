import numpy as np
import pandas as pd

# clinical thresholds
GLUCOSE_PREDIAB = 100.0
GLUCOSE_DIAB    = 126.0
CHOL_BORDERLINE = 200.0
CHOL_HIGH       = 240.0
CREAT_HIGH      = 1.2

BP_LEAKAGE_COLS = ["Systolic_BP_mmHg", "Diastolic_BP_mmHg", "BP_Category"]


def age_group(a):
    if pd.isna(a):
        return "Unknown"
    if a < 35:  return "<35"
    if a < 50:  return "35-49"
    if a < 65:  return "50-64"
    return "65+"


def impute_biomarkers_by_age_group(df):
    out = df.copy()
    out["Age_Group"] = out["Age"].apply(age_group)

    num_cols = ["Creatinine_mg_dL", "Fasting_Glucose_mg_dL",
                "Cholesterol_mg_dL", "BMI",
                "Waist_Circumference_cm", "Sleep_Hours"]
    for col in num_cols:
        out[col + "_imputed"] = out[col].isna().astype(int)
        out[col] = out.groupby("Age_Group")[col].transform(
            lambda s: s.fillna(s.median())
        )

    for c in ["Alcohol_Consumption", "Salt_Intake", "Stress_Level"]:
        if c in out.columns:
            mode_v = out[c].mode(dropna=True).iloc[0]
            out[c + "_imputed"] = out[c].isna().astype(int)
            out[c] = out[c].fillna(mode_v)

    return out


def glucose_category(x, pre=GLUCOSE_PREDIAB, dia=GLUCOSE_DIAB):
    if pd.isna(x):
        return np.nan
    if x < pre: return "Normal"
    if x < dia: return "Pre-diabetic"
    return "Diabetic"


def cholesterol_category(x, border=CHOL_BORDERLINE, high=CHOL_HIGH):
    if pd.isna(x):
        return np.nan
    if x < border: return "Desirable"
    if x < high:   return "Borderline"
    return "High"


def creatinine_flag(x, cutoff=CREAT_HIGH):
    if pd.isna(x):
        return 0
    return int(x > cutoff)


def mean_arterial_pressure(sbp, dbp):
    return (sbp + 2 * dbp) / 3


def pulse_pressure(sbp, dbp):
    return sbp - dbp


def engineer_features(df,
                      glucose_pre=GLUCOSE_PREDIAB,
                      glucose_dia=GLUCOSE_DIAB,
                      chol_border=CHOL_BORDERLINE,
                      chol_high=CHOL_HIGH,
                      creat_cut=CREAT_HIGH):
    out = df.copy()

    out["Glucose_Category"] = out["Fasting_Glucose_mg_dL"].apply(
        lambda x: glucose_category(x, glucose_pre, glucose_dia))
    out["Cholesterol_Category"] = out["Cholesterol_mg_dL"].apply(
        lambda x: cholesterol_category(x, chol_border, chol_high))
    out["Creatinine_Risk_Flag"] = out["Creatinine_mg_dL"].apply(
        lambda x: creatinine_flag(x, creat_cut))

    g_elev = out["Glucose_Category"].isin(["Pre-diabetic", "Diabetic"]).astype(int)
    c_elev = out["Cholesterol_Category"].isin(["Borderline", "High"]).astype(int)
    out["Clinical_Risk_Score"] = g_elev + c_elev + out["Creatinine_Risk_Flag"]

    # BP-derived, descriptive only
    out["MAP"] = mean_arterial_pressure(out["Systolic_BP_mmHg"],
                                         out["Diastolic_BP_mmHg"])
    out["Pulse_Pressure"] = pulse_pressure(out["Systolic_BP_mmHg"],
                                            out["Diastolic_BP_mmHg"])
    return out


ORDINAL_MAPS = {
    "Salt_Intake":          {"Low": 0, "Normal": 1, "High": 2, "Very High": 3},
    "Physical_Activity":    {"Sedentary": 0, "Light": 1, "Moderate": 2, "Active": 3},
    "Stress_Level":         {"Low": 0, "Moderate": 1, "High": 2, "Very High": 3},
    "Alcohol_Consumption":  {"Occasional": 0, "Moderate": 1, "Heavy": 2},
    "Smoking_Status":       {"Never": 0, "Former": 1, "Current": 2},
    "Glucose_Category":     {"Normal": 0, "Pre-diabetic": 1, "Diabetic": 2},
    "Cholesterol_Category": {"Desirable": 0, "Borderline": 1, "High": 2},
}


def encode(df):
    out = df.copy()
    for col, mp in ORDINAL_MAPS.items():
        if col in out.columns:
            out[col + "_ord"] = out[col].map(mp)
    out["Gender_bin"] = (out["Gender"] == "Male").astype(int)
    out["Family_History_HTN_bin"] = (out["Family_History_HTN"] == "Yes").astype(int)
    out["Hypertension_bin"] = (out["Hypertension"] == "Yes").astype(int)
    return out


def preprocess_clinical(df, drop_leakage=True, **thresh):
    out = df.drop_duplicates().reset_index(drop=True)
    out = impute_biomarkers_by_age_group(out)
    out = engineer_features(out, **thresh)
    out = encode(out)
    return out


def predictor_columns():
    return [
        "Age", "BMI", "Waist_Circumference_cm", "Sleep_Hours",
        "Fasting_Glucose_mg_dL", "Cholesterol_mg_dL", "Creatinine_mg_dL",
        "Glucose_Category_ord", "Cholesterol_Category_ord",
        "Creatinine_Risk_Flag", "Clinical_Risk_Score",
        "Salt_Intake_ord", "Physical_Activity_ord", "Stress_Level_ord",
        "Alcohol_Consumption_ord", "Smoking_Status_ord",
        "Gender_bin", "Family_History_HTN_bin",
    ]
