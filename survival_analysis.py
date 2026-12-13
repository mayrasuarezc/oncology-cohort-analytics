"""Kaplan-Meier + Cox: time to first severe alert. Needs: pip install lifelines matplotlib"""
import duckdb, pandas as pd, matplotlib.pyplot as plt
from lifelines import KaplanMeierFitter, CoxPHFitter
df = duckdb.connect("cureety_demo.duckdb").sql("SELECT * FROM survival").df()
# Cohort: age >= 40, at least some follow-up
df = df[(df.age >= 40) & (df.duration_weeks > 0)]
print("Cohort size:", len(df), "| events:", int(df.event.sum()))
ax = plt.subplot()
for t, g in df.groupby("treatment_type"):
    KaplanMeierFitter().fit(g.duration_weeks, g.event, label=t).plot_survival_function(ax=ax)
ax.set_xlabel("Weeks since enrolment"); ax.set_ylabel("Probability free of severe alert")
plt.title("Time to first severe alert by treatment"); plt.savefig("km_curve.png", dpi=150, bbox_inches="tight")
X = pd.get_dummies(df[["duration_weeks","event","age","sex","cancer_type","treatment_type"]], drop_first=True, dtype=float)
cph = CoxPHFitter().fit(X, "duration_weeks", "event")
cph.print_summary(); cph.summary.to_csv("cox_results.csv")
