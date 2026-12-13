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

### Headline results

<!-- Fill these in with your own output -->
- Median follow-up: `<X>` months
- 12-month survival, arm A vs arm B: `<X>%` vs `<Y>%`
- Hazard ratio (arm B vs arm A): `<HR>` (95% CI `<lo>–<hi>`, p = `<p>`)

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

![dashboard](<img width="1228" height="661" alt="image" src="https://github.com/user-attachments/assets/b3c49cc6-73cc-4a1f-be53-78c76a16af7b" />
)
![research](<img width="1233" height="552" alt="image" src="https://github.com/user-attachments/assets/3136710b-b046-4f38-b3fc-e8632f011465" />
)
<img width="1233" height="552" alt="image" src="https://github.com/user-attachments/assets/3760d7c4-0e67-4f1e-b027-eb81738e6f62" />

---

## Quickstart

Requires **Python 3.10+**.

```bash
# 1. Clone
git clone https://github.com/<your-username>/oncology-monitoring-analytics.git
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

