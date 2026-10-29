# CMP7005 - Hypertension Risk Analytics and Decision-Support Application

**Module:** CMP7005 Programming for Data Analysis (Semester 1, 2026/27)
**Institution:** Cardiff Metropolitan University - School of Technologies
**Author:** Narayana - St20336650
**Assessment:** PRAC1 (70%) + PRES1 (30%)

A biomarker-centred analysis of a 5,000-patient primary-care hypertension cohort,
with an accompanying Streamlit **Clinical Risk Explorer** that exposes the
Fasting Glucose, Cholesterol and Creatinine thresholds as user-adjustable
sliders and surfaces a hidden-risk subgroup identified jointly from the three
markers.

---

## Repository Structure

```
CMP7005-data-analysis/
├── README.md                                     ← you are here
├── requirements.txt                              ← Python dependencies
├── .gitignore
│
├── data/
│   └── hypertension_dataset_5000.csv             ← raw cohort (5,000 patients)
│
├── notebooks/
│   └── CMP7005_PRAC1_St20336650_Narayana.ipynb   ← executed analysis notebook
│
├── app/
│   ├── app.py                                    ← Streamlit Clinical Risk Explorer
│   └── preprocessing.py                          ← reusable pipeline
│
└── docs/
    └── (project documentation)
```

---

## How to Run

### 1. Install dependencies
```
pip install -r requirements.txt
```

### 2. Run the Jupyter notebook
```
jupyter notebook notebooks/CMP7005_PRAC1_St20336650_Narayana.ipynb
```
Or open it directly in Google Colab.

### 3. Run the Streamlit app
From the **repository root**:
```
streamlit run app/app.py
```

If `streamlit` is not recognised on Windows:
```
python -m streamlit run app/app.py
```

The app opens automatically at `http://localhost:8501`.

---

## Key Findings

| Finding | Evidence |
|---|---|
| **Fasting glucose is the strongest single biomarker** | χ² = 179.0, p = 1.3 × 10⁻³⁹ |
| **Pre-diabetic threshold is a usable hypertension-screening boundary** | +19.5 pp HTN prevalence lift at ≥100 mg/dL |
| **Composite Clinical Risk Score beats single markers** | χ² = 309.9; HTN prevalence 25.1% → 75.0% across score 0-3 |
| **Hidden-risk subgroup identified** | n = 114 patients with upper-normal biomarker trio carry 43.9% HTN vs 25.0% baseline - a 1.75× lift |
| **Dose-response pattern in CRS** | Step increments 14.0 → 18.1 → 17.7 pp; the 1→2 jump is the clinically important inflection |

---

## Streamlit App - Clinical Risk Explorer

**Section 1 - Patient Population and Biomarker Status Overview**
Five metric cards at the top, three live biomarker histograms with clinical
threshold lines, and three HTN prevalence bar charts grouped by category.

**Section 2 - Clinical Risk Explorer (Interactive)**
Five sidebar sliders expose the glucose, cholesterol and creatinine
thresholds. The Clinical Risk Score stratification chart updates live. A
hidden-risk subgroup table surfaces patients who would otherwise be missed
by single-marker screening.

**Clinical-use disclaimer** sits at the top of both sections. This is a
module assessment exhibit, not a licensed medical device.

---

## Dataset

5,000 anonymised patient records. 18 variables: demographics (Age, Gender),
anthropometrics (BMI, Waist_Circumference), lifestyle factors, family
history, three clinical biomarkers (Creatinine, Fasting Glucose,
Cholesterol), two BP readings, a derived BP_Category, and the binary
Hypertension target.

**Data-handling notes:**
- 2,308 missing cells (2.56%), handled with within-age-group median imputation
- 0 duplicate rows
- `BP_Category`, `Systolic_BP_mmHg`, `Diastolic_BP_mmHg` excluded from
  predictive features (target leakage - `BP_Category` is a deterministic
  function of the BP readings)

---

## AI Acknowledgement

In accordance with Cardiff Metropolitan University guidance (AI ACKNOWLEDGED
level), generative AI tools were used only in a limited capacity to support
spelling, grammar, and referencing formatting checks. The research questions,
analytical framework, preprocessing decisions, interpretation of results, and
final conclusions were authored and verified independently. All reported
numerical values are reproducible from the notebook code cells. Full
statement in notebook Section 10.

---

## References

Harvard-format references listed in Section 9 of the notebook. Key sources
include ADA (2024), NCEP ATP III, NICE (2023), Khera et al. (2024), Williams
et al. (2022), Tsigos et al. (2023), and ESC/ESH guidelines.
