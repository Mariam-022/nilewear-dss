"""
Home.py -- entry page of the NileWear DSS (multi-page Streamlit app).
Run:  streamlit run Home.py

  A. Problem Definition   (this page)
  B. Data Input           (this page: alternatives, criteria, types, decision matrix)
  C. AHP criteria weights (page: 1 AHP Weights)
  D. TOPSIS ranking       (page: 2 TOPSIS: results, charts, recommendation)
"""
import copy

import numpy as np
import pandas as pd
import streamlit as st

from shared import (bump_version, decision_matrix_form, get_case, init_state, label, show,
                    set_ahp_matrix)

st.set_page_config(page_title="NileWear DSS", layout="wide")
init_state()
case = get_case()

st.title("NileWear Courier Selection: Decision Support System")
st.caption("AHP gives the criteria weights; TOPSIS ranks the couriers by closeness "
           "to the ideal courier using those weights.")

# ------------------------------------------------------------ A. Problem
st.header("A. Problem Definition")
c1, c2 = st.columns([1, 2])
st.session_state["org"] = c1.text_input("Organization", st.session_state["org"])
c1.metric("Number of alternatives", len(case["alternatives"]))
st.session_state["problem"] = c2.text_area("Problem to solve", st.session_state["problem"],
                                           height=110)
st.markdown("**Alternatives:** " + " | ".join(case["alternatives"]))

# ------------------------------------------------------------ B. Structure
st.header("B. Data Input")
with st.expander("Alternatives & criteria (structure)", expanded=False):
    st.caption("Add, remove or rename alternatives/criteria and set each criterion type. "
               "New cells start empty: you must type their values in the decision matrix.")
    with st.form("structure_form"):
        s1, s2 = st.columns(2)
        alt_df = s1.data_editor(pd.DataFrame({"Alternative": case["alternatives"]}),
                                num_rows="dynamic", width="stretch",
                                key=f"alts_{st.session_state['data_version']}")
        crit_df = s2.data_editor(
            pd.DataFrame({"Criterion": case["criteria"], "Type": case["types"]}),
            num_rows="dynamic", width="stretch",
            column_config={"Type": st.column_config.SelectboxColumn(
                "Type", options=["benefit", "cost"], required=True)},
            key=f"crit_{st.session_state['data_version']}")
        apply_structure = st.form_submit_button("Apply structure")

    if apply_structure:
        alts = [str(a).strip() for a in alt_df["Alternative"].dropna() if str(a).strip()]
        crit_df = crit_df.dropna(subset=["Criterion"])
        crits = [str(c).strip() for c in crit_df["Criterion"] if str(c).strip()]
        types = [str(t) if t in ("benefit", "cost") else "benefit"
                 for t in crit_df["Type"]][:len(crits)]
        if len(alts) < 2 or len(crits) < 2 or len(set(alts)) < len(alts) \
                or len(set(crits)) < len(crits):
            st.error("Need at least 2 unique alternatives and 2 unique criteria.")
        else:
            old = pd.DataFrame(case["matrix"], index=case["alternatives"],
                               columns=case["criteria"])
            new = old.reindex(index=alts, columns=crits)          # unknown cells -> NaN
            # keep AHP judgments of criteria that still exist; new pairs = 1 (equal)
            oldA = pd.DataFrame(st.session_state["ahp_matrix"], index=case["criteria"],
                                columns=case["criteria"])
            newA = oldA.reindex(index=crits, columns=crits).fillna(1.0)
            case.update(alternatives=alts, criteria=crits, types=types,
                        matrix=new.to_numpy().tolist())
            set_ahp_matrix(newA.to_numpy())
            bump_version()
            st.rerun()

if st.button("Reset all data to case.json"):
    st.session_state["case"] = copy.deepcopy(st.session_state["case_file"])
    set_ahp_matrix(st.session_state["case"]["ahp"])
    bump_version()
    st.rerun()

# ------------------------------------------------------------ B. Matrix
info = pd.DataFrame({"Criterion": [label(c) for c in case["criteria"]],
                     "Type": case["types"],
                     "Goal": ["Maximize" if t == "benefit" else "Minimize"
                              for t in case["types"]]})
show(info, hide_index=True, width="stretch")
decision_matrix_form("home")

if np.isnan(np.array(case["matrix"], dtype=float)).any():
    st.warning("Some cells of the decision matrix are empty: fill them and press Calculate.")

st.info("Next: **AHP Weights** page (criteria weights) → **TOPSIS** page "
        "(ranking and recommendation). Use the sidebar.")
