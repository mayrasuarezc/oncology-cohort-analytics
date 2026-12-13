import streamlit as st, duckdb, plotly.express as px
con = duckdb.connect("cureety_demo.duckdb", read_only=True)
q = lambda s: con.sql(s).df()
st.set_page_config(page_title="Oncology Monitoring Analytics", layout="wide")
st.title("Oncology remote monitoring analytics (synthetic data)")

k = q("""SELECT (SELECT COUNT(*) FROM patients) patients, (SELECT COUNT(*) FROM symptom_reports) reports,
 (SELECT COUNT(*) FROM alerts) alerts, (SELECT COUNT(DISTINCT patient_id) FROM hospitalizations) hosp""").iloc[0]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Patients", f"{k.patients:,}"); c2.metric("Symptom reports", f"{k.reports:,}")
c3.metric("Alerts", f"{k.alerts:,}"); c4.metric("Hospitalized patients", f"{k.hosp:,}")

hosp, prod, res = st.tabs(["Hospital view", "Product view", "Research view"])

with hosp:
    st.subheader("Alert response")
    a, b = st.columns(2)
    a.dataframe(q("SELECT * FROM kpi_alerts"), use_container_width=True)
    b.plotly_chart(px.box(q("SELECT level, hours_to_acknowledge FROM alerts"), x="level", y="hours_to_acknowledge", title="Hours to acknowledge"), use_container_width=True)
    a, b = st.columns(2)
    a.plotly_chart(px.histogram(q("SELECT level, hours_to_acknowledge FROM alerts"), x="hours_to_acknowledge", color="level", nbins=40, barmode="overlay", title="Distribution of response times"), use_container_width=True)
    a2 = q("SELECT strftime(date_trunc('month', alert_date), '%Y-%m') AS month, level, COUNT(*) n FROM alerts GROUP BY 1,2 ORDER BY 1")
    b.plotly_chart(px.bar(a2, x="month", y="n", color="level", title="Alerts per month"), use_container_width=True)
    a, b = st.columns(2)
    a.plotly_chart(px.bar(q("SELECT * FROM kpi_hosp"), x="treatment_type", y="hosp_rate_pct", title="Hospitalization rate (%) by treatment"), use_container_width=True)
    b.plotly_chart(px.histogram(q("SELECT length_of_stay_days FROM hospitalizations"), x="length_of_stay_days", nbins=11, title="Length of stay (days)"), use_container_width=True)
    h = q("""SELECT hospital_id, COUNT(*) alerts, ROUND(median(hours_to_acknowledge),1) median_hours
             FROM alerts JOIN patients USING(patient_id) GROUP BY 1 ORDER BY 3""")
    st.plotly_chart(px.bar(h, x="hospital_id", y="median_hours", title="Median response time by hospital (h)"), use_container_width=True)

with prod:
    a, b = st.columns(2)
    e = q("SELECT * FROM kpi_engagement")
    a.plotly_chart(px.line(e, x="week", y="active_patients", title="Patients still reporting, by week"), use_container_width=True)
    ret = q("SELECT week, ROUND(100.0*active_patients/(SELECT COUNT(*) FROM patients),1) retention_pct FROM kpi_engagement")
    b.plotly_chart(px.area(ret, x="week", y="retention_pct", title="Retention (% of enrolled)"), use_container_width=True)
    a, b = st.columns(2)
    a.plotly_chart(px.pie(q("SELECT cancer_type, COUNT(*) patients FROM patients GROUP BY 1"), names="cancer_type", values="patients", title="Patients by cancer type"), use_container_width=True)
    b.plotly_chart(px.histogram(q("SELECT age, sex FROM patients"), x="age", color="sex", nbins=25, barmode="overlay", title="Age distribution"), use_container_width=True)
    a, b = st.columns(2)
    en = q("SELECT strftime(date_trunc('month', enrol_date), '%Y-%m') AS month, COUNT(*) enrolments FROM patients GROUP BY 1 ORDER BY 1")
    a.plotly_chart(px.line(en, x="month", y="enrolments", markers=True, title="New enrolments per month"), use_container_width=True)
    b.plotly_chart(px.bar(q("SELECT country, COUNT(*) patients FROM patients GROUP BY 1 ORDER BY 2 DESC"), x="country", y="patients", title="Patients by country"), use_container_width=True)

with res:
    ct = st.selectbox("Cancer type", ["All"] + q("SELECT DISTINCT cancer_type FROM patients").cancer_type.tolist())
    w = "" if ct == "All" else f"WHERE cancer_type='{ct}'"
    a, b = st.columns(2)
    s = q(f"SELECT treatment_type, AVG(event)*100 pct_severe, COUNT(*) n FROM survival {w} GROUP BY 1")
    a.plotly_chart(px.bar(s, x="treatment_type", y="pct_severe", hover_data=["n"], title="% patients with a severe alert"), use_container_width=True)
    b.plotly_chart(px.box(q(f"SELECT treatment_type, duration_weeks FROM survival {w}"), x="treatment_type", y="duration_weeks", title="Follow-up duration (weeks)"), use_container_width=True)
    sym = q(f"""SELECT treatment_type, AVG(nausea) nausea, AVG(fatigue) fatigue, AVG(pain) pain, AVG(fever) fever, AVG(diarrhea) diarrhea
                FROM symptom_reports JOIN patients USING(patient_id) {w} GROUP BY 1""")
    st.plotly_chart(px.imshow(sym.set_index("treatment_type"), text_auto=".2f", aspect="auto", color_continuous_scale="Blues", title="Mean symptom score by treatment"), use_container_width=True)
    tr = q(f"""SELECT week, AVG(nausea) nausea, AVG(fatigue) fatigue, AVG(pain) pain, AVG(fever) fever, AVG(diarrhea) diarrhea
               FROM symptom_reports JOIN patients USING(patient_id) {w} GROUP BY 1 ORDER BY 1""")
    st.plotly_chart(px.line(tr.melt("week", var_name="symptom", value_name="mean_score"), x="week", y="mean_score", color="symptom", title="Symptom trajectories over time"), use_container_width=True)
    ag = q(f"SELECT CASE WHEN age<50 THEN '<50' WHEN age<65 THEN '50-64' WHEN age<75 THEN '65-74' ELSE '75+' END age_group, AVG(event)*100 pct_severe FROM survival {w} GROUP BY 1 ORDER BY 1")
    st.plotly_chart(px.bar(ag, x="age_group", y="pct_severe", title="% with severe alert by age group"), use_container_width=True)
    st.caption("Kaplan-Meier curve: run survival_analysis.py and see km_curve.png. All data is synthetic.")
