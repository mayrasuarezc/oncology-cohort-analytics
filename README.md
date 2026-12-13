
# oncology-cohort-analytics

`cureety_demo.duckdb` is **not** committed — it is rebuilt by running `pipeline.py`.

---

## Pipeline

`python pipeline.py` performs:

1. **Load** raw CSVs (patients, treatments, symptom reports, alerts, hospitalizations).
2. **Data-quality checks** — null rates, referential integrity, date sanity, duplicates,
   each reported as `OK` or `WARN`.
3. **Transform** into a clean analytical schema.
4. **Write** KPI tables into a DuckDB database (`cureety_demo.duckdb`).

### Data-quality checks

| Check | Description |
|-------|-------------|
| Missing values | Null rate per key column |
| Referential integrity | Every report/alert links to a valid patient |
| Date logic | No end dates before start dates |
| Duplicates | Duplicate report/alert IDs |
| Out-of-range | Symptom scores and ages within expected bounds |

### KPIs produced

- Active patients (weekly), new enrolments per month, retention %
- Alerts per month by severity, median response time (overall and by hospital)
- Hospitalization rate by treatment, length of stay
- Patients by cancer type, country, age band, and sex

---

## Survival analysis

`python survival_analysis.py` produces:

- **`km_curve.png`** — Kaplan–Meier survival curves by treatment arm.
- **`cox_results.csv`** — Cox proportional-hazards coefficients, hazard ratios,
  confidence intervals, and p-values.

Model: `lifelines` CoxPHFitter on follow-up time with treatment, age, and cancer type
as covariates.
<img width="419" height="340" alt="image" src="https://github.com/user-attachments/assets/cdff9fa5-ce18-45d1-acfd-93fd5692f59f" />

### Headline Results
- **Median follow-up:** ~3.7 months (16.3 weeks).
- **12-month event-free probability:** Chemotherapy (arm A) 9.4% vs Immunotherapy (arm B) 43.3%.
- **Hazard Ratio (Immunotherapy vs Chemotherapy):** 0.56 (95% CI 0.46–0.69, p < 0.005). *(Immunotherapy is associated with a 44% lower risk of a severe alert compared to chemotherapy).*
- **Hazard Ratio (Oral therapy vs Chemotherapy):** 0.48 (95% CI 0.37–0.63, p < 0.005).
- **Hazard Ratio (Targeted therapy vs Chemotherapy):** 0.67 (95% CI 0.54–0.83, p < 0.005).
- **Age:** HR 1.01 per year (p = 0.01).
- **Note:** Sex and cancer type were not statistically significant. The data is synthetic and generated for demonstration purposes.
---

## Dashboard

Run with `python -m streamlit run app.py`. The dashboard has four sections:

**Headline row** — four KPI cards: total patients, symptom reports, alerts, hospitalized patients.

**Hospital view**
- Alert response-time box plot and histogram
- Alerts per month, split by severity
- Hospitalization rate by treatment
- Length-of-stay distribution
- Median response time by hospital

**Product view**
- Active patients by week
- Retention as a % of enrolled patients
- Patients by cancer type, country, age, and sex
- New enrolments per month

**Research view**
- Cancer-type filter
- Share of patients with a severe alert — by treatment and by age group
- Follow-up duration distribution
- Heatmap of mean symptom scores by treatment
- Symptom trajectories over time

<img width="1228" height="661" alt="image" src="https://github.com/user-attachments/assets/b3c49cc6-73cc-4a1f-be53-78c76a16af7b" />
<img width="1233" height="552" alt="image" src="https://github.com/user-attachments/assets/3760d7c4-0e67-4f1e-b027-eb81738e6f62" />

---

## Quickstart

Requires **Python 3.10+**.

```bash
# 1. Clone
git clone git clone https://github.com/mayrasuarezc/oncology-cohort-analytics.git

cd oncology-monitoring-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Build the warehouse
python pipeline.py

# 4. Run survival analysis
python survival_analysis.py

# 5. Launch the dashboard
python -m streamlit run app.py


![Uploading image.png…]()

=======
# Oncology Remote Monitoring Analytics (synthetic data)

End-to-end analytics project: data model, quality checks, KPIs, survival analysis, dashboards.
**All data is synthetic** (1,500 fictional patients); no real patient data is used and results are not clinical findings.

## Run
```
pip install -r requirements.txt
python pipeline.py            # load, quality checks, KPI tables
python survival_analysis.py   # Kaplan-Meier + Cox
streamlit run app.py          # dashboards
```
## Data dictionary
- patients: demographics, cancer type, treatment, hospital, enrolment date
- symptom_reports: weekly scores 0-4 (nausea, fatigue, pain, fever, diarrhea)
- alerts: level (moderate/severe), hours_to_acknowledge
- hospitalizations: admission date, length of stay

## Methodology
- Quality checks: duplicates, out-of-range scores, missing values, dates before enrolment, orphan keys.
- KPIs: alert response (median, % within 24h), hospitalization rate by treatment, weekly engagement.
- Cohort: age >= 40 with follow-up. Event: first severe alert; censored at last report.
- Model: Cox proportional hazards (age, sex, cancer type, treatment).

## Limitations
Synthetic, randomly generated: associations reflect the generator, not biology. Proportional-hazards assumption not tested.
>>>>>>> b6b7933 (Subiendo scripts, datos y dashboard)
