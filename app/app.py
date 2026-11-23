import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px

from preprocessing import (preprocess_clinical, GLUCOSE_PREDIAB, GLUCOSE_DIAB,
                            CHOL_BORDERLINE, CHOL_HIGH, CREAT_HIGH)

st.set_page_config(
    page_title="Clinical Risk Explorer - Hypertension Biomarkers",
    page_icon="🩺",
    layout="wide",
)


@st.cache_data
def load_data():
    # Try common locations: same folder (local), ../data/ (GitHub structure)
    import os
    from pathlib import Path
    here = Path(__file__).resolve().parent
    candidates = [
        here / "hypertension_dataset_5000.csv",
        here.parent / "data" / "hypertension_dataset_5000.csv",
        Path("hypertension_dataset_5000.csv"),
        Path("data") / "hypertension_dataset_5000.csv",
    ]
    for p in candidates:
        if p.exists():
            return pd.read_csv(p)
    raise FileNotFoundError("hypertension_dataset_5000.csv not found. "
                            "Put it in app/ or data/ folder.")


@st.cache_data
def run_pipeline(df_raw, g_pre, g_dia, c_border, c_high, cr_cut):
    return preprocess_clinical(df_raw,
                                glucose_pre=g_pre, glucose_dia=g_dia,
                                chol_border=c_border, chol_high=c_high,
                                creat_cut=cr_cut)


def disclaimer():
    st.info(
        "**Clinical-use disclaimer.** This application is a module "
        "assessment exhibit for CMP7005 and is **not** a licensed medical "
        "device. Findings are observational, derived from a single "
        "cross-sectional cohort, and must not be used to screen, diagnose "
        "or treat individual patients.",
        icon="ℹ️",
    )


st.sidebar.title("Clinical Risk Explorer")
st.sidebar.caption("CMP7005 • Hypertension Biomarker Analytics")

section = st.sidebar.radio(
    "Section",
    ["1 • Population & Biomarker Overview", "2 • Clinical Risk Explorer"],
)

st.sidebar.markdown("### Biomarker thresholds")
g_pre     = st.sidebar.slider("Glucose - pre-diabetic (mg/dL)",
                               80.0, 115.0, float(GLUCOSE_PREDIAB), 1.0)
g_dia     = st.sidebar.slider("Glucose - diabetic (mg/dL)",
                               115.0, 140.0, float(GLUCOSE_DIAB), 1.0)
c_border  = st.sidebar.slider("Cholesterol - borderline (mg/dL)",
                               170.0, 220.0, float(CHOL_BORDERLINE), 1.0)
c_high    = st.sidebar.slider("Cholesterol - high (mg/dL)",
                               220.0, 260.0, float(CHOL_HIGH), 1.0)
cr_cut    = st.sidebar.slider("Creatinine - elevated (mg/dL)",
                               0.9, 1.5, float(CREAT_HIGH), 0.05)


df_raw = load_data()
df = run_pipeline(df_raw, g_pre, g_dia, c_border, c_high, cr_cut)
df["Hypertension_bin"] = (df["Hypertension"] == "Yes").astype(int)


if section.startswith("1"):
    st.title("Patient Population and Biomarker Status Overview")
    disclaimer()

    n       = len(df)
    htn     = df["Hypertension_bin"].mean()
    elev_g  = (df["Glucose_Category"] != "Normal").mean()
    elev_c  = (df["Cholesterol_Category"] != "Desirable").mean()
    elev_cr = (df["Creatinine_Risk_Flag"] == 1).mean()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Patients", f"{n:,}")
    c2.metric("HTN prevalence", f"{htn:.1%}")
    c3.metric("Elevated glucose", f"{elev_g:.1%}")
    c4.metric("Elevated cholesterol", f"{elev_c:.1%}")
    c5.metric("Elevated creatinine", f"{elev_cr:.1%}")

    st.markdown("### Biomarker distributions with active thresholds")

    col1, col2, col3 = st.columns(3)
    panels = [
        (col1, "Fasting_Glucose_mg_dL", 60, 180, [g_pre, g_dia], "Fasting glucose"),
        (col2, "Cholesterol_mg_dL",     100, 300, [c_border, c_high], "Cholesterol"),
        (col3, "Creatinine_mg_dL",      0.3, 2.0, [cr_cut], "Creatinine"),
    ]
    for col, var, lo, hi, cuts, title in panels:
        fig = px.histogram(df, x=var, nbins=40, title=title,
                           color_discrete_sequence=["#0F4C81"])
        for ct in cuts:
            fig.add_vline(x=ct, line_width=1.5, line_dash="dash",
                          line_color="#B33951",
                          annotation_text=f"≥ {ct:g}",
                          annotation_position="top")
        fig.update_layout(height=320, margin=dict(l=10, r=10, t=40, b=10),
                          xaxis_range=[lo, hi], showlegend=False)
        col.plotly_chart(fig, use_container_width=True)

    st.markdown("### Hypertension prevalence by biomarker category")
    left, mid, right = st.columns(3)
    rows = [
        (left,  "Glucose_Category",     ["Normal", "Pre-diabetic", "Diabetic"], "Glucose"),
        (mid,   "Cholesterol_Category", ["Desirable", "Borderline", "High"],    "Cholesterol"),
        (right, "Creatinine_Risk_Flag", [0, 1],                                 "Creatinine flag"),
    ]
    for col, gcol, levels, title in rows:
        tab = df.groupby(gcol)["Hypertension_bin"].mean().reindex(levels)
        bar = px.bar(x=[str(l) for l in levels], y=tab.values,
                     labels={"x": gcol, "y": "HTN prevalence"},
                     title=title, color_discrete_sequence=["#2A9D8F"])
        bar.update_traces(text=[f"{v:.1%}" for v in tab.values],
                          textposition="outside")
        bar.update_layout(height=320, yaxis_tickformat=".0%",
                          margin=dict(l=10, r=10, t=40, b=10),
                          yaxis_range=[0, 1])
        col.plotly_chart(bar, use_container_width=True)


else:
    st.title("Clinical Risk Explorer")
    disclaimer()

    st.markdown(
        "Adjust the sidebar thresholds to see how the composite Clinical "
        "Risk Score and its hypertension stratification respond. The "
        "**hidden-risk** table below surfaces patients whose individual "
        "biomarkers are each within normal range yet who sit in the "
        "upper-normal band on all three simultaneously."
    )

    crs_tab = (df.groupby("Clinical_Risk_Score")["Hypertension_bin"]
                 .agg(["count", "mean"]).reset_index())
    crs_tab.columns = ["Clinical_Risk_Score", "Patients", "HTN_Prevalence"]

    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown("#### HTN prevalence by Clinical Risk Score (live)")
        fig = px.bar(
            crs_tab, x="Clinical_Risk_Score", y="HTN_Prevalence",
            color_discrete_sequence=["#0F4C81"],
            text=[f"{v:.1%}<br>n={n}" for v, n in
                  zip(crs_tab["HTN_Prevalence"], crs_tab["Patients"])],
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(height=380, yaxis_tickformat=".0%",
                          yaxis_range=[0, 1],
                          margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown("#### Stratification table")
        display_tab = crs_tab.copy()
        display_tab["HTN_Prevalence"] = (display_tab["HTN_Prevalence"]
                                        * 100).round(1).astype(str) + "%"
        st.dataframe(display_tab, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### Hidden-risk subgroup - upper-normal trio, no threshold crossed")

    g_band  = st.slider("Glucose upper-normal window (mg/dL below cut)",
                        5.0, 25.0, 10.0, 1.0)
    c_band  = st.slider("Cholesterol upper-normal window (mg/dL below cut)",
                        10.0, 40.0, 20.0, 1.0)
    cr_band = st.slider("Creatinine upper-normal window (mg/dL below cut)",
                        0.05, 0.40, 0.20, 0.05)

    mask_normal = ((df["Glucose_Category"] == "Normal")
                   & (df["Cholesterol_Category"] == "Desirable")
                   & (df["Creatinine_Risk_Flag"] == 0))
    mask_upper = ((df["Fasting_Glucose_mg_dL"] >= g_pre - g_band)
                  & (df["Fasting_Glucose_mg_dL"] < g_pre)
                  & (df["Cholesterol_mg_dL"] >= c_border - c_band)
                  & (df["Cholesterol_mg_dL"] < c_border)
                  & (df["Creatinine_mg_dL"] >= cr_cut - cr_band)
                  & (df["Creatinine_mg_dL"] <= cr_cut))
    hidden     = df[mask_normal & mask_upper]
    all_normal = df[mask_normal]

    m1, m2, m3 = st.columns(3)
    m1.metric("All-biomarker-normal", f"n = {len(all_normal):,}",
              f"HTN {all_normal['Hypertension_bin'].mean():.1%}")
    if len(hidden):
        m2.metric("Hidden-risk subgroup", f"n = {len(hidden):,}",
                  f"HTN {hidden['Hypertension_bin'].mean():.1%}")
        lift = (hidden['Hypertension_bin'].mean()
                / all_normal['Hypertension_bin'].mean())
        m3.metric("Prevalence lift", f"{lift:.2f}×")
    else:
        m2.metric("Hidden-risk subgroup", "n = 0", "n/a")
        m3.metric("Prevalence lift", "n/a")

    st.markdown("#### Patient profiles in the hidden-risk subgroup")
    show_cols = ["Age", "Gender", "BMI", "Waist_Circumference_cm",
                 "Fasting_Glucose_mg_dL", "Cholesterol_mg_dL",
                 "Creatinine_mg_dL", "Family_History_HTN", "Hypertension"]
    st.dataframe(hidden[show_cols].reset_index(drop=True),
                 use_container_width=True, height=340)


st.sidebar.markdown("---")
st.sidebar.caption(
    "Data: hypertension_dataset_5000.csv (5,000 patients). "
    "Not for clinical use."
)
