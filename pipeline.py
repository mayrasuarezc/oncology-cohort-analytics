"""Load CSVs into DuckDB, run data-quality checks, build KPI tables."""
import duckdb, sys
con = duckdb.connect("cureety_demo.duckdb")
for t in ["patients", "symptom_reports", "alerts", "hospitalizations"]:
    con.execute(f"CREATE OR REPLACE TABLE {t} AS SELECT * FROM read_csv_auto('data/{t}.csv')")

checks = {
 "duplicate patient-week reports": "SELECT COUNT(*) FROM (SELECT patient_id, week FROM symptom_reports GROUP BY 1,2 HAVING COUNT(*)>1)",
 "scores outside 0-4": "SELECT COUNT(*) FROM symptom_reports WHERE nausea NOT BETWEEN 0 AND 4 OR fatigue NOT BETWEEN 0 AND 4 OR pain NOT BETWEEN 0 AND 4 OR fever NOT BETWEEN 0 AND 4 OR diarrhea NOT BETWEEN 0 AND 4",
 "missing pain scores": "SELECT COUNT(*) FROM symptom_reports WHERE pain IS NULL",
 "reports before enrolment": "SELECT COUNT(*) FROM symptom_reports r JOIN patients p USING(patient_id) WHERE r.report_date < p.enrol_date",
 "alerts for unknown patients": "SELECT COUNT(*) FROM alerts WHERE patient_id NOT IN (SELECT patient_id FROM patients)",
 "negative response time": "SELECT COUNT(*) FROM alerts WHERE hours_to_acknowledge < 0",
}
failed = False
for name, q in checks.items():
    n = con.execute(q).fetchone()[0]
    print(f"{'OK  ' if n==0 else 'WARN'} {name}: {n}")
    failed |= (n > 0 and "missing" not in name)

con.execute("""CREATE OR REPLACE TABLE kpi_alerts AS
SELECT level, COUNT(*) n_alerts, ROUND(median(hours_to_acknowledge),1) median_hours,
       ROUND(100*avg((hours_to_acknowledge<=24)::int),1) pct_within_24h
FROM alerts GROUP BY 1""")
con.execute("""CREATE OR REPLACE TABLE kpi_hosp AS
SELECT p.treatment_type, COUNT(DISTINCT p.patient_id) patients,
       ROUND(100.0*COUNT(DISTINCT h.patient_id)/COUNT(DISTINCT p.patient_id),1) hosp_rate_pct
FROM patients p LEFT JOIN hospitalizations h USING(patient_id) GROUP BY 1 ORDER BY 3 DESC""")
con.execute("""CREATE OR REPLACE TABLE kpi_engagement AS
SELECT week, COUNT(DISTINCT patient_id) active_patients FROM symptom_reports GROUP BY 1 ORDER BY 1""")
con.execute("""CREATE OR REPLACE TABLE survival AS
WITH first_sev AS (SELECT patient_id, MIN(alert_date) d FROM alerts WHERE level='severe' GROUP BY 1),
last_rep AS (SELECT patient_id, MAX(report_date) d FROM symptom_reports GROUP BY 1)
SELECT p.patient_id, p.age, p.sex, p.cancer_type, p.treatment_type,
  GREATEST(1, date_diff('day', p.enrol_date, COALESCE(f.d, l.d)))/7.0 AS duration_weeks,
  (f.d IS NOT NULL)::int AS event
FROM patients p LEFT JOIN first_sev f USING(patient_id) LEFT JOIN last_rep l USING(patient_id)""")
print(con.sql("SELECT * FROM kpi_alerts").df()); print(con.sql("SELECT * FROM kpi_hosp").df())
sys.exit(1 if failed else 0)
