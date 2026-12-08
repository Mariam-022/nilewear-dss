"""
shared.py  --  state shared by all pages of the NileWear DSS app.

Single source of truth (st.session_state):
  "case"         : dict with alternatives, criteria, types, matrix, ahp
                   (loaded once from data/case.json or ./case.json)
  "ahp_matrix"   : pairwise matrix currently used by AHP
  "ahp_weights"  : AHP criteria weights (list)  -> input of TOPSIS
  "data_version" : bumped after every Calculate so editors reload fresh data
Every page recalculates from this state, so one Calculate on any page
updates every table and chart in the app.
"""
import copy

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ahp_engine import calculate_ahp, load_case

# Display labels (internal names stay as in case.json)
DISPLAY_LABELS = {"Rating": "Service Quality (Rating 1–5)"}

# Fixed entity colors (validated categorical palette, assigned in order,
# color follows the courier, never its rank)
SERIES_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600",
                 "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SINGLE_HUE = "#257de0"
TEXT_SECONDARY = "#666666"
GRID = "#e7e7e7"
BASELINE = "#c2c2c2"


def label(criterion):
    return DISPLAY_LABELS.get(criterion, criterion)


def labels(criteria):
    return [label(c) for c in criteria]


def color_map(alternatives):
    return {a: SERIES_COLORS[i % len(SERIES_COLORS)] for i, a in enumerate(alternatives)}


# ----------------------------------------------------------------------
# State
# ----------------------------------------------------------------------
def init_state():
    if "case" in st.session_state:
        return
    case = load_case()
    st.session_state["case"] = copy.deepcopy(case)
    st.session_state["case_file"] = copy.deepcopy(case)      # untouched original
    st.session_state["org"] = "NileWear"
    st.session_state["problem"] = (
        "Select the optimal courier partner for NileWear (Egyptian e-commerce "
        "apparel brand): high shipping fees, inconsistent transit times, delays, "
        "varying service quality and limited API integration.")
    st.session_state["data_version"] = 0
    set_ahp_matrix(case["ahp"])


def set_ahp_matrix(matrix):
    A = np.array(matrix, dtype=float)
    res = calculate_ahp(A)
    st.session_state["ahp_matrix"] = A.tolist()
    st.session_state["ahp_weights"] = res["weights"].tolist()
    st.session_state["criteria"] = list(st.session_state["case"]["criteria"])


def get_case():
    init_state()
    return st.session_state["case"]


def get_weights():
    """AHP weights for the current criteria (recomputed if criteria changed)."""
    init_state()
    case = st.session_state["case"]
    n = len(case["criteria"])
    A = np.array(st.session_state.get("ahp_matrix", []), dtype=float)
    if A.shape != (n, n):                  # criteria count changed -> neutral AHP
        set_ahp_matrix(np.ones((n, n)))
        st.warning("The number of criteria changed, so the AHP judgments were reset to "
                   "'equal importance'. Please set them on the AHP page.")
    return np.array(st.session_state["ahp_weights"], dtype=float)


def bump_version():
    st.session_state["data_version"] = st.session_state.get("data_version", 0) + 1


# ----------------------------------------------------------------------
# Shared input form: decision matrix (used on Home and TOPSIS pages)
# ----------------------------------------------------------------------
def decision_matrix_form(where):
    """Editable decision matrix + Calculate button. Returns True when saved."""
    case = get_case()
    crit = case["criteria"]
    cols = [f"{label(c)} [{t}]" for c, t in zip(crit, case["types"])]
    df = pd.DataFrame(case["matrix"], index=case["alternatives"], columns=cols, dtype=float)
    df.index.name = "Alternative"

    with st.form(f"dm_form_{where}"):
        st.markdown("**Decision matrix** (edit any number, then press **Calculate**)")
        edited = st.data_editor(
            df, key=f"dm_{where}_{st.session_state['data_version']}",
            width="stretch",
            column_config={c: st.column_config.NumberColumn(c, min_value=0.0, format="%.4g")
                           for c in cols})
        submitted = st.form_submit_button("Calculate", type="primary")

    if st.session_state.pop(f"saved_{where}", False):
        st.success("Data saved: all tables, results and charts were recalculated.")

    if submitted:
        values = edited.to_numpy(dtype=float)
        if np.isnan(values).any() or (values <= 0).any():
            st.error("Every cell must contain a positive number.")
            return False
        case["matrix"] = values.tolist()
        bump_version()                      # every editor reloads the saved data
        st.session_state[f"saved_{where}"] = True
        st.rerun()                          # redraw now, so the next edit is kept
    return False


# ----------------------------------------------------------------------
# Formatting & chart helpers
# ----------------------------------------------------------------------
def table(values, index, columns, decimals=4):
    return pd.DataFrame(np.asarray(values, dtype=float), index=index,
                        columns=columns).round(decimals)


def bar_chart(names, values, title, colors=None, fmt=".4f", y_title=""):
    """Thin bars, value labels on every bar (few bars), recessive axes."""
    fig = go.Figure(go.Bar(
        x=names, y=values, marker_color=colors or SINGLE_HUE,
        marker_line_width=0, width=0.5,
        text=[format(v, fmt) for v in values], textposition="outside",
        textfont_color="#191919",
        hovertemplate="%{x}: %{y:" + fmt + "}<extra></extra>"))
    style(fig, title, y_title)
    fig.update_yaxes(range=[0, max(values) * 1.18 if len(values) else 1])
    return fig


def style(fig, title, y_title=""):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color="#191919")),
        plot_bgcolor="#ffffff", paper_bgcolor="#ffffff",
        font=dict(color=TEXT_SECONDARY), margin=dict(t=60, b=40, l=50, r=20),
        hoverlabel=dict(bgcolor="#ffffff", font_color="#191919"),
        legend=dict(orientation="h", y=-0.2), bargap=0.4)
    fig.update_yaxes(title=y_title, gridcolor=GRID, zerolinecolor=BASELINE)
    fig.update_xaxes(showgrid=False, linecolor=BASELINE)
    return fig


def show(df, precision=4, **kwargs):
    """st.dataframe with every float shown to exactly 4 decimals."""
    kwargs.setdefault("width", "stretch")
    st.dataframe(df.style.format(precision=precision), **kwargs)
