"""NileWear DSS: Courier Partner Selection with AHP + TOPSIS.  Run: streamlit run app.py"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from ahp_engine import (CR_THRESHOLD, SAATY_SCALE, build_matrix_from_judgments,
                        calculate_ahp, load_case, most_inconsistent_judgment)
from topsis_engine import calculate_topsis

st.set_page_config(page_title="NileWear DSS | AHP + TOPSIS", page_icon="📦", layout="wide")
CASE = load_case(Path(__file__).parent / "data" / "case.json")

st.title("📦 NileWear Courier Selection DSS")
st.caption("Decision Support System using AHP (criteria weights) and TOPSIS (ranking). "
           "Change any input and every result updates instantly.")

# ------------------------------------------------------------------ A. Problem
with st.expander("A. Problem Definition", expanded=False):
    c1, c2 = st.columns(2)
    org = c1.text_input("Organization", "NileWear")
    c1.text_area("Business problem",
                 "Select the optimal third-party courier across Egypt, balancing shipping cost, "
                 "delivery time, delay rate, service quality and API integration.", height=110)
    alts_text = c2.text_input("Alternatives (comma-separated)", ", ".join(CASE["alternatives"]))
    crit_text = c2.text_input("Criteria (comma-separated)", ", ".join(CASE["criteria"]))
    types_text = c2.text_input("Criteria types (cost / benefit)", ", ".join(CASE["types"]))

alternatives = [a.strip() for a in alts_text.split(",") if a.strip()]
criteria = [c.strip() for c in crit_text.split(",") if c.strip()]
types = [t.strip().lower() for t in types_text.split(",") if t.strip()]
n, m = len(criteria), len(alternatives)

if not (2 <= n <= 10) or m < 2:
    st.error("Use 2-10 criteria and at least 2 alternatives.")
    st.stop()
if len(types) != n or any(t not in ("cost", "benefit") for t in types):
    st.error("Provide one type ('cost' or 'benefit') per criterion.")
    st.stop()

# ------------------------------------------------------------------ B. Data input
st.subheader("B. Data Input")
tab_matrix, tab_ahp = st.tabs(["Decision matrix (TOPSIS input)", "Pairwise comparisons (AHP input)"])

default_df = pd.DataFrame(CASE["matrix"], index=CASE["alternatives"], columns=CASE["criteria"])
default_df = default_df.reindex(index=alternatives, columns=criteria).fillna(1.0)

with tab_matrix:
    matrix_df = st.data_editor(default_df, use_container_width=True, num_rows="fixed")

OPTIONS = [float(v) for v in range(9, 1, -1)] + [1.0] + [1 / v for v in range(2, 10)]


def label(v):
    return str(int(round(v))) if v >= 1 else f"1/{int(round(1 / v))}"


def nearest(v):
    return min(OPTIONS, key=lambda o: abs(np.log(o) - np.log(v)))


case_ahp = np.array(CASE["ahp"], dtype=float)
use_defaults = case_ahp.shape == (n, n)

with tab_ahp:
    with st.expander("Saaty scale (1-9)"):
        st.table(pd.DataFrame({"Intensity": list(SAATY_SCALE), "Meaning": list(SAATY_SCALE.values())}))
        st.caption("If the second criterion is more important, pick the reciprocal (1/3, 1/5 ...).")
    judgments, cols, k = {}, st.columns(2), 0
    for i in range(n):
        for j in range(i + 1, n):
            default = nearest(case_ahp[i, j]) if use_defaults else 1.0
            with cols[k % 2]:
                judgments[(i, j)] = st.select_slider(
                    f"{criteria[i]} vs {criteria[j]}", options=OPTIONS, value=default,
                    format_func=label, key=f"pc_{i}_{j}_{n}")
            k += 1

# ------------------------------------------------------------------ Calculations
A = build_matrix_from_judgments(n, judgments)
ahp = calculate_ahp(A)
w = ahp["weights"]
top = calculate_topsis(matrix_df.values, w, types)

results = pd.DataFrame({
    "Alternative": alternatives,
    "S+": top["s_plus"].round(4), "S-": top["s_minus"].round(4),
    "Closeness (Ci)": top["closeness"].round(4), "Rank": top["ranks"],
}).sort_values("Rank").reset_index(drop=True)
weights_df = pd.DataFrame({"Criterion": criteria, "Type": types, "Weight": w.round(4),
                           "Weight (%)": (w * 100).round(2)})

best, second = results.iloc[0], results.iloc[1]

# ------------------------------------------------------------------ C. KPI cards
st.divider()
st.subheader("C. Results & Recommendation")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Recommended courier", best["Alternative"])
k2.metric("Closeness (Ci)", f"{best['Closeness (Ci)']:.4f}",
          f"+{best['Closeness (Ci)'] - second['Closeness (Ci)']:.4f} vs #2")
k3.metric("AHP Consistency Ratio", f"{ahp['cr']:.4f}",
          "Consistent" if ahp["is_consistent"] else "Inconsistent", delta_color="off")
k4.metric("λ max", f"{ahp['lambda_max']:.4f}")

# ------------------------------------------------------------------ Charts
g1, g2 = st.columns(2)
g1.plotly_chart(px.bar(weights_df, x="Criterion", y="Weight (%)", text="Weight (%)", color="Type",
                       title="Criteria weights (AHP)"), use_container_width=True)
g2.plotly_chart(px.bar(results, x="Alternative", y="Closeness (Ci)", text="Closeness (Ci)",
                       color="Closeness (Ci)", color_continuous_scale="Blues",
                       title="TOPSIS closeness (higher is better)"), use_container_width=True)
dist = results.melt(id_vars="Alternative", value_vars=["S+", "S-"], var_name="Distance", value_name="Value")
st.plotly_chart(px.bar(dist, x="Alternative", y="Value", color="Distance", barmode="group",
                       title="Distance to ideal (S+, small is good) and to anti-ideal (S-, large is good)"),
                use_container_width=True)

# ------------------------------------------------------------------ Tables
t1, t2 = st.columns(2)
t1.markdown("**Criteria weights (AHP)**")
t1.dataframe(weights_df, hide_index=True, use_container_width=True)
t2.markdown("**Final ranking (TOPSIS)**")
t2.dataframe(results, hide_index=True, use_container_width=True)

# ------------------------------------------------------------------ Automated insights
st.markdown("#### 💡 Automated insights")
order = np.argsort(-w)
if ahp["is_consistent"]:
    st.success(f"AHP judgments are consistent (CR = {ahp['cr']:.4f} < {CR_THRESHOLD}).")
else:
    i, j, a, implied = most_inconsistent_judgment(A, w)
    st.error(f"CR = {ahp['cr']:.4f} ≥ {CR_THRESHOLD}. Revise **{criteria[i]} vs {criteria[j]}** "
             f"(chosen {label(a)}, other judgments imply ≈ {implied:.2f}).")
st.info(f"Most important criteria: **{criteria[order[0]]}** ({w[order[0]]*100:.1f}%) and "
        f"**{criteria[order[1]]}** ({w[order[1]]*100:.1f}%), together {(w[order[0]]+w[order[1]])*100:.1f}% of the decision.")
st.info(f"**{best['Alternative']}** ranks first (Ci = {best['Closeness (Ci)']:.4f}), ahead of "
        f"**{second['Alternative']}** (Ci = {second['Closeness (Ci)']:.4f}).")
worst = results.iloc[-1]
st.warning(f"**{worst['Alternative']}** ranks last (Ci = {worst['Closeness (Ci)']:.4f}).")

# ------------------------------------------------------------------ Step-by-step
with st.expander("Step-by-step calculations"):
    st.markdown("**AHP: column sums**")
    st.dataframe(pd.DataFrame([ahp["col_sums"]], columns=criteria).round(4), hide_index=True)
    st.markdown("**AHP: normalized matrix** (entry ÷ column sum), weights = row averages")
    st.dataframe(pd.DataFrame(ahp["normalized_matrix"], index=criteria, columns=criteria).round(4))
    st.latex(r"CI=\frac{\lambda_{max}-n}{n-1},\quad CR=\frac{CI}{RI}")
    st.markdown(f"CI = **{ahp['ci']:.4f}**, RI = **{ahp['ri']:.2f}**, CR = **{ahp['cr']:.4f}**")
    st.markdown("**TOPSIS: normalized matrix**")
    st.dataframe(pd.DataFrame(top["norm_matrix"], index=alternatives, columns=criteria).round(4))
    st.markdown("**TOPSIS: weighted normalized matrix**")
    st.dataframe(pd.DataFrame(top["weighted_matrix"], index=alternatives, columns=criteria).round(4))
    st.markdown("**Ideal solution (A+) and anti-ideal solution (A-)**")
    st.dataframe(pd.DataFrame([top["ideal_best"], top["ideal_worst"]], index=["A+", "A-"],
                              columns=criteria).round(4))

# ------------------------------------------------------------------ Download
st.download_button("⬇️ Download ranking (CSV)", results.to_csv(index=False).encode("utf-8"),
                   file_name="nilewear_courier_ranking.csv", mime="text/csv")
