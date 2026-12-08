"""
AHP page -- teammate's ahp_app.py (Role 2) integrated into the multi-page app.
Changes from ahp_app.py: criteria/alternatives come from the shared state
(Home page) and the judgments are inside a form with a Calculate button.
The AHP calculations themselves are unchanged.
"""
import json

import numpy as np
import pandas as pd
import streamlit as st

from ahp_engine import (SAATY_SCALE, CR_THRESHOLD, build_matrix_from_judgments,
                        calculate_ahp, most_inconsistent_judgment)
from shared import (bar_chart, get_case, get_weights, show,
                    labels, set_ahp_matrix, table)

st.set_page_config(page_title="AHP | Criteria Weights", layout="wide")
st.title("AHP: Criteria Weighting & Consistency Check")
st.caption("Analytical Hierarchy Process with Saaty's 1-9 scale")

case = get_case()
get_weights()                                   # makes sure the AHP matrix fits the criteria
criteria = case["criteria"]
crit_lbl = labels(criteria)
alternatives = case["alternatives"]
n = len(criteria)
if n < 2 or n > 10:
    st.error("Please use between 2 and 10 criteria (Home page).")
    st.stop()

st.markdown(f"**Goal:** best courier for {st.session_state['org']}  ➜  **Criteria:** "
            f"{' | '.join(crit_lbl)}  ➜  **Alternatives:** {' | '.join(alternatives)}")

with st.expander("Saaty scale (1-9)"):
    st.table(pd.DataFrame({"Intensity": list(SAATY_SCALE.keys()),
                           "Meaning": list(SAATY_SCALE.values())}))
    st.caption("If the second criterion is more important, choose the reciprocal (1/3, 1/5 ...).")

# ---------------------------------------------------- Pairwise inputs
st.subheader("B. Pairwise Comparisons")
OPTIONS = [float(v) for v in range(9, 1, -1)] + [1.0] + [1 / v for v in range(2, 10)]


def saaty_label(v):
    return str(int(round(v))) if v >= 1 else f"1/{int(round(1 / v))}"


def nearest(v):
    return min(OPTIONS, key=lambda o: abs(np.log(o) - np.log(v)))


current = np.array(st.session_state["ahp_matrix"], dtype=float)
with st.form("ahp_form"):
    judgments = {}
    cols = st.columns(2)
    k = 0
    for i in range(n):
        for j in range(i + 1, n):
            with cols[k % 2]:
                judgments[(i, j)] = st.select_slider(
                    f"{crit_lbl[i]}  vs  {crit_lbl[j]}", options=OPTIONS,
                    value=nearest(current[i, j]), format_func=saaty_label,
                    key=f"pc_{i}_{j}_{n}_{st.session_state['data_version']}")
            k += 1
    submitted = st.form_submit_button("Calculate", type="primary")

if submitted:
    unchanged = all(np.isclose(v, nearest(current[i, j])) for (i, j), v in judgments.items())
    # unchanged judgments -> keep the stored matrix exactly (e.g. 0.3333 from case.json),
    # so the app reproduces the manual calculation digit for digit
    if not unchanged:
        set_ahp_matrix(build_matrix_from_judgments(n, judgments))
    st.success("Weights recalculated: the TOPSIS page now uses them.")

A = np.array(st.session_state["ahp_matrix"], dtype=float)
res = calculate_ahp(A)
w = res["weights"]

# ---------------------------------------------------------------- Results
st.divider()
st.subheader("C. AHP Results")
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("λ max", f"{res['lambda_max']:.4f}")
m2.metric("CI", f"{res['ci']:.4f}")
m3.metric("RI", f"{res['ri']:.2f}")
m4.metric("CR", f"{res['cr']:.4f}")
m5.metric("Status", "Consistent ✔" if res["is_consistent"] else "Inconsistent ✘")

if res["is_consistent"]:
    st.success(f"CR = {res['cr']:.4f} < {CR_THRESHOLD}: the judgments are consistent "
               "and the weights can be used in TOPSIS.")
else:
    i, j, a, implied = most_inconsistent_judgment(A, w)
    st.error(f"CR = {res['cr']:.4f} ≥ {CR_THRESHOLD}: please revise the judgments.")
    st.warning(f"Most inconsistent judgment: **{crit_lbl[i]} vs {crit_lbl[j]}** "
               f"(you chose {saaty_label(a)}, the other judgments imply ≈ {implied:.2f}).")

weights_df = pd.DataFrame({"Criterion": crit_lbl, "Weight": np.round(w, 4),
                           "Weight (%)": np.round(w * 100, 2), "Rank": res["ranks"]})
t1, t2 = st.columns(2)
with t1:
    st.markdown("**Criteria weights**")
    show(weights_df, hide_index=True, width="stretch")
with t2:
    st.markdown("**Pairwise comparison matrix**")
    show(table(A, crit_lbl, crit_lbl), width="stretch")

st.plotly_chart(bar_chart(crit_lbl, list(w * 100), "Criteria weights (AHP, %)", fmt=".2f",
                          y_title="Weight (%)"), width="stretch")

with st.expander("Step-by-step calculations (weights)"):
    st.markdown("**1. Column sums**")
    show(pd.DataFrame([res["col_sums"]], columns=crit_lbl).round(4), hide_index=True)
    st.markdown("**2. Normalized matrix** (each entry ÷ its column sum)")
    show(table(res["normalized_matrix"], crit_lbl, crit_lbl))
    st.markdown("**3. Weights** = average of each row")
    st.markdown("**4. Consistency**: weighted sum vector = A·w, then λmax = average of (A·w)ᵢ / wᵢ")
    show(pd.DataFrame({"Criterion": crit_lbl,
                               "A·w": res["weighted_sum_vector"].round(4),
                               "(A·w)/w": res["ratios"].round(4)}), hide_index=True)
    st.latex(r"CI=\frac{\lambda_{max}-n}{n-1},\qquad CR=\frac{CI}{RI}")
    st.markdown(f"CI = ({res['lambda_max']:.4f} − {n}) / {n - 1} = **{res['ci']:.4f}**  \n"
                f"CR = {res['ci']:.4f} / {res['ri']:.2f} = **{res['cr']:.4f}**")

st.download_button("Download weights (JSON)",
                   json.dumps({"criteria": criteria, "weights": w.tolist(),
                               "lambda_max": res["lambda_max"], "cr": res["cr"]}, indent=2),
                   file_name="ahp_weights.json", mime="application/json")
