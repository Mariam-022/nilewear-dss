"""
TOPSIS page (Role 3): decision matrix + AHP weights -> ranking.
Every intermediate table of the manual calculation is shown, in the same
order and with the same 4-decimal rounding as the manual calculation file.
"""
import numpy as np
import pandas as pd
import streamlit as st

from shared import (bar_chart, color_map, decision_matrix_form, get_case, get_weights,
                    labels, show, table)
from topsis_engine import calculate_topsis

st.set_page_config(page_title="TOPSIS | Ranking", layout="wide")
st.title("TOPSIS: Ranking by Closeness to the Ideal Courier")
st.caption("Technique for Order Preference by Similarity to Ideal Solution "
           "(Hwang & Yoon), weights from AHP")

case = get_case()
w = get_weights()
alts, crit = case["alternatives"], case["criteria"]
cl = labels(crit)

# ------------------------------------------------------------------ Inputs
st.subheader("1. Inputs")
decision_matrix_form("topsis")
case = get_case()

inp = pd.DataFrame({"Criterion": cl, "Type": case["types"],
                    "Goal": ["Maximize" if t == "benefit" else "Minimize" for t in case["types"]],
                    "AHP weight": np.round(w, 4)})
show(inp, hide_index=True, width="stretch")
st.caption("Weights are computed live by AHP (page 1). Change the judgments there and press "
           "Calculate; this page updates automatically.")

try:
    r = calculate_topsis(case["matrix"], w, case["types"])
except ValueError as e:
    st.error(f"Cannot run TOPSIS: {e}")
    st.stop()

# ------------------------------------------------------------------ Results
st.divider()
st.subheader("2. Result")
order = np.argsort(r["ranks"])
best = alts[order[0]]
res_df = pd.DataFrame({"Rank": r["ranks"][order],
                       "Alternative": np.array(alts)[order],
                       "S+ (to ideal)": r["s_pos"][order].round(4),
                       "S− (to anti-ideal)": r["s_neg"][order].round(4),
                       "C* closeness": r["closeness"][order].round(4)})
c1, c2 = st.columns([1, 1])
with c1:
    st.success(f"**Best courier (TOPSIS): {best}**  with C* = {r['closeness'][order[0]]:.4f}")
    show(res_df, hide_index=True, width="stretch")
cmap = color_map(alts)
c2.plotly_chart(bar_chart(alts, list(r["closeness"]), "Closeness coefficient C* (higher = better)",
                          colors=[cmap[a] for a in alts], y_title="C*"),
                width="stretch")

# S+ and S- as two separate single-hue charts (same scale, no dual axis)
d1, d2 = st.columns(2)
ymax = float(max(r["s_pos"].max(), r["s_neg"].max())) * 1.18
f1 = bar_chart(alts, list(r["s_pos"]), "S+ distance to the ideal (lower = better)",
               colors=[cmap[a] for a in alts], y_title="S+")
f2 = bar_chart(alts, list(r["s_neg"]), "S− distance to the anti-ideal (higher = better)",
               colors=[cmap[a] for a in alts], y_title="S−")
for f in (f1, f2):
    f.update_yaxes(range=[0, ymax])
d1.plotly_chart(f1, width="stretch")
d2.plotly_chart(f2, width="stretch")

# ------------------------------------------------------------------ Steps
st.divider()
st.subheader("3. Step-by-step calculation (4 decimals; full precision is kept internally)")

st.markdown("**Step 1 – Vector normalization**")
st.latex(r"r_{ij}=\frac{x_{ij}}{\sqrt{\sum_{i=1}^{m}x_{ij}^{2}}}")
sq = table(r["squares"], alts, cl)
sq.loc["Σ x²"] = r["col_sum_squares"].round(4)
sq.loc["√Σ x²"] = r["col_norms"].round(4)
st.markdown("1a. Squares, column sums and square roots")
show(sq, width="stretch")
st.markdown("1b. Normalized matrix R")
show(table(r["normalized_matrix"], alts, cl), width="stretch")

st.markdown("**Step 2 – Weighted normalized matrix**")
st.latex(r"v_{ij}=w_j\cdot r_{ij}")
show(table(r["weighted_matrix"], alts, cl), width="stretch")

st.markdown("**Step 3 – Ideal (A+) and anti-ideal (A−) solutions**")
st.caption("Benefit: A+ = max, A− = min.   Cost: A+ = min, A− = max.")
show(table([r["ideal_best"], r["ideal_worst"]], ["A+ (ideal)", "A− (anti-ideal)"], cl),
             width="stretch")

st.markdown("**Step 4 – Euclidean distances**")
st.latex(r"S_i^{+}=\sqrt{\sum_j (v_{ij}-A_j^{+})^2},\qquad S_i^{-}=\sqrt{\sum_j (v_{ij}-A_j^{-})^2}")
st.caption("Squared differences are very small, so they are shown ×10⁻⁴ (multiplied by 10,000).")
p = table(r["dist_best_sq"] * 1e4, alts, cl)
p["Σ (×10⁻⁴)"] = (r["dist_best_sq"].sum(axis=1) * 1e4).round(4)
p["S+"] = r["s_pos"].round(4)
n_ = table(r["dist_worst_sq"] * 1e4, alts, cl)
n_["Σ (×10⁻⁴)"] = (r["dist_worst_sq"].sum(axis=1) * 1e4).round(4)
n_["S−"] = r["s_neg"].round(4)
st.markdown("4a. (vᵢⱼ − A+ⱼ)² ×10⁻⁴")
show(p, width="stretch")
st.markdown("4b. (vᵢⱼ − A−ⱼ)² ×10⁻⁴")
show(n_, width="stretch")

st.markdown("**Step 5 – Relative closeness and ranking**")
st.latex(r"C_i^{*}=\frac{S_i^{-}}{S_i^{+}+S_i^{-}}\quad(0\le C^{*}\le 1,\ \text{higher is better})")
show(pd.DataFrame({
    "Alternative": alts,
    "S+": r["s_pos"].round(4), "S−": r["s_neg"].round(4),
    "S+ + S−": (r["s_pos"] + r["s_neg"]).round(4),
    "C*": r["closeness"].round(4), "Rank": r["ranks"]}), hide_index=True,
    width="stretch")
st.caption("If you redo the steps by hand with values already rounded to 4 decimals, the last "
           "digit of C* can differ slightly (rounding error). The app keeps full precision.")

st.download_button("Download TOPSIS results (CSV)", res_df.to_csv(index=False),
                   file_name="topsis_results.csv", mime="text/csv")
