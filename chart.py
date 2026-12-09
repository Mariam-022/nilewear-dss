import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from ahp_engine import (
    CR_THRESHOLD,
    SAATY_SCALE,
    build_matrix_from_judgments,
    calculate_ahp,
    load_case,
    most_inconsistent_judgment,
)
from topsis_engine import calculate_topsis

# ---------------------------------------------------------
# 1. Page Config & Luxury Navy + Gold Theme (No Images)
# ---------------------------------------------------------
st.set_page_config(
    page_title="Decision Lens | NileWear DSS",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        .stApp {
            background: linear-gradient(180deg, #090E1A 0%, #0E1628 55%, #121C31 100%);
            color: #F3EFE6;
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #070B14 0%, #0C1322 100%);
            border-right: 1px solid rgba(212, 175, 106, 0.22);
        }

        .brand-box {
            padding: 12px 14px 18px 14px;
            border-bottom: 1px solid rgba(212, 175, 106, 0.2);
            margin-bottom: 14px;
        }

        .brand-title {
            font-size: 1.35rem;
            font-weight: 700;
            color: #E6C378;
            letter-spacing: 0.02em;
            margin: 0;
        }

        .brand-sub {
            font-size: 0.78rem;
            color: #A8B3C7;
            margin: 3px 0 0 0;
        }

        .top-banner {
            background: linear-gradient(125deg, #101A2F 0%, #192642 60%, #24314D 100%);
            border: 1px solid rgba(212, 175, 106, 0.35);
            border-radius: 18px;
            padding: 22px 28px;
            margin-bottom: 18px;
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
        }

        .top-kicker {
            font-size: 0.76rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #E6C378;
            margin-bottom: 6px;
        }

        .top-heading {
            font-size: 1.85rem;
            font-weight: 700;
            color: #FFFFFF;
            margin: 0 0 6px 0;
        }

        .top-desc {
            font-size: 0.95rem;
            color: #C7D0E0;
            margin: 0;
        }

        .kpi-box {
            background: linear-gradient(160deg, #131F36 0%, #0D1526 100%);
            border: 1px solid rgba(212, 175, 106, 0.28);
            border-radius: 15px;
            padding: 16px 18px;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.25);
        }

        .kpi-lbl {
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #9FB0C9;
            margin-bottom: 6px;
        }

        .kpi-val {
            font-size: 1.45rem;
            font-weight: 700;
            color: #F7DF9E;
            margin: 0;
        }

        .kpi-note {
            font-size: 0.8rem;
            color: #CBD5E1;
            margin-top: 4px;
        }

        .panel-card {
            background: rgba(17, 27, 46, 0.9);
            border: 1px solid rgba(212, 175, 106, 0.24);
            border-radius: 16px;
            padding: 18px 20px;
            margin-bottom: 16px;
        }

        .rec-emerald {
            background: linear-gradient(145deg, #0D2922 0%, #133B31 65%, #1A4A3D 100%);
            border: 1px solid rgba(110, 231, 183, 0.45);
            border-radius: 18px;
            padding: 22px 24px;
            color: #ECFDF5;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35);
        }

        .rec-pill {
            display: inline-block;
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #A7F3D0;
            background: rgba(16, 185, 129, 0.18);
            border: 1px solid rgba(110, 231, 183, 0.4);
            padding: 4px 12px;
            border-radius: 999px;
            margin-bottom: 10px;
        }

        .rec-winner {
            font-size: 1.7rem;
            font-weight: 700;
            color: #FDE68A;
            margin: 4px 0;
        }

        .rec-copy {
            font-size: 0.93rem;
            line-height: 1.6;
            color: #D1FAE5;
            margin: 8px 0 14px 0;
        }

        .bullet-item {
            font-size: 0.88rem;
            color: #ECFDF5;
            margin: 5px 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

GOLD_PALETTE = ["#E6C378", "#4EA8DE", "#9B72CF", "#52B788", "#F4A261", "#90A4AE"]

# ---------------------------------------------------------
# 2. Load Default Case & Initialize Session State
# ---------------------------------------------------------
@st.cache_data
def get_default_case():
    case_path = Path(__file__).parent / "data" / "case.json"
    if case_path.exists():
        return load_case(case_path)
    return {
        "alternatives": ["Bosta", "Mylerz", "Aramex", "J&T Express"],
        "criteria": ["Cost", "Time", "Delay", "Quality", "API"],
        "types": ["cost", "cost", "cost", "benefit", "benefit"],
        "matrix": [
            [55.0, 1.8, 6.0, 4.4, 9.5],
            [50.0, 1.5, 7.0, 4.1, 9.0],
            [75.0, 2.5, 9.0, 3.8, 8.5],
            [48.0, 2.2, 11.0, 3.6, 8.0],
        ],
        "ahp": [
            [1.0, 1.0, 2.0, 3.0, 4.0],
            [1.0, 1.0, 2.0, 3.0, 4.0],
            [0.5, 0.5, 1.0, 2.0, 3.0],
            [1/3, 1/3, 0.5, 1.0, 2.0],
            [0.25, 0.25, 1/3, 0.5, 1.0],
        ],
    }

def init_app_state():
    base = get_default_case()
    if "dl_org" not in st.session_state:
        st.session_state.dl_org = "NileWear"
    if "dl_alts" not in st.session_state:
        st.session_state.dl_alts = list(base["alternatives"])
    if "dl_crits" not in st.session_state:
        st.session_state.dl_crits = list(base["criteria"])
    if "dl_types" not in st.session_state:
        st.session_state.dl_types = list(base["types"])
    if "dl_matrix_df" not in st.session_state:
        st.session_state.dl_matrix_df = pd.DataFrame(
            base["matrix"],
            index=base["alternatives"],
            columns=base["criteria"],
            dtype=float,
        )
    if "dl_ahp_matrix" not in st.session_state:
        st.session_state.dl_ahp_matrix = np.array(base["ahp"], dtype=float)
    if "dl_page" not in st.session_state:
        st.session_state.dl_page = "Overview"

def reset_to_default():
    base = get_default_case()
    st.session_state.dl_org = "NileWear"
    st.session_state.dl_alts = list(base["alternatives"])
    st.session_state.dl_crits = list(base["criteria"])
    st.session_state.dl_types = list(base["types"])
    st.session_state.dl_matrix_df = pd.DataFrame(
        base["matrix"],
        index=base["alternatives"],
        columns=base["criteria"],
        dtype=float,
    )
    st.session_state.dl_ahp_matrix = np.array(base["ahp"], dtype=float)

init_app_state()

# ---------------------------------------------------------
# 3. Sidebar Navigation (All Pages)
# ---------------------------------------------------------
PAGES = [
    "Overview",
    "Criteria Management",
    "AHP Analysis",
    "Courier Comparison",
    "Sensitivity Analysis",
    "Final Recommendation",
    "Reports",
]

with st.sidebar:
    st.markdown(
        """
        <div class="brand-box">
            <div class="brand-title">Decision Lens</div>
            <div class="brand-sub">Smart Decisions. Greater Impact.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_page = st.radio(
        "Navigation",
        PAGES,
        index=PAGES.index(st.session_state.dl_page),
        label_visibility="collapsed",
    )
    st.session_state.dl_page = selected_page

    st.divider()
    st.caption(f"Organization: **{st.session_state.dl_org}**")
    st.caption(f"Couriers: **{len(st.session_state.dl_alts)}** | Criteria: **{len(st.session_state.dl_crits)}**")

    if st.button("Reset to Default Data", use_container_width=True):
        reset_to_default()
        st.rerun()

# ---------------------------------------------------------
# 4. Compute Live AHP + TOPSIS + Weighted Reference
# ---------------------------------------------------------
alts = st.session_state.dl_alts
crits = st.session_state.dl_crits
types = st.session_state.dl_types
mdf = st.session_state.dl_matrix_df.reindex(index=alts, columns=crits).astype(float)

if mdf.isna().any().any() or (mdf.to_numpy() <= 0).any():
    st.error("Please make sure every cell in the decision matrix has a positive number.")
    st.stop()

ahp_res = calculate_ahp(st.session_state.dl_ahp_matrix)
ahp_weights = ahp_res["weights"]
top_res = calculate_topsis(mdf.to_numpy(), ahp_weights, types)

# Weighted Sum reference score (normalized per criterion direction)
is_benefit = np.array([t.lower() == "benefit" for t in types])
mat_np = mdf.to_numpy()
norm_wsm = np.zeros_like(mat_np, dtype=float)
for j in range(mat_np.shape[1]):
    col = mat_np[:, j]
    if is_benefit[j]:
        norm_wsm[:, j] = col / col.max() if col.max() != 0 else 0.0
    else:
        norm_wsm[:, j] = col.min() / np.where(col == 0, 1e-12, col)
wsm_scores = norm_wsm @ ahp_weights
wsm_ranks = np.argsort(np.argsort(-wsm_scores)) + 1

summary_df = pd.DataFrame({
    "Courier": alts,
    "TOPSIS_Score": np.round(top_res["closeness"], 4),
    "TOPSIS_Rank": top_res["ranks"],
    "Weighted_Score": np.round(wsm_scores, 4),
    "Weighted_Rank": wsm_ranks,
    "S_Plus": np.round(top_res["s_plus"], 4),
    "S_Minus": np.round(top_res["s_minus"], 4),
}).sort_values("TOPSIS_Rank").reset_index(drop=True)

best_courier = summary_df.iloc[0]
second_courier = summary_df.iloc[1] if len(summary_df) > 1 else best_courier
top_crit_idx = int(np.argmax(ahp_weights))
top_crit_name = crits[top_crit_idx]
top_crit_pct = ahp_weights[top_crit_idx] * 100

def dark_chart_layout(fig, title, height=360):
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color="#F3EFE6")),
        paper_bgcolor="rgba(16, 26, 47, 0.85)",
        plot_bgcolor="rgba(16, 26, 47, 0.85)",
        font=dict(color="#D6DFEE"),
        margin=dict(t=48, b=35, l=45, r=25),
        height=height,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#E2E8F0")),
    )
    fig.update_xaxes(showgrid=False, linecolor="rgba(212,175,106,0.2)", tickfont=dict(color="#E2E8F0"))
    fig.update_yaxes(showgrid=True, gridcolor="rgba(255,255,255,0.07)", linecolor="rgba(212,175,106,0.2)", tickfont=dict(color="#CBD5E1"))
    return fig

def render_recommendation_card(weights_vec=None, closeness_vec=None, ranks_vec=None):
    w_use = ahp_weights if weights_vec is None else weights_vec
    c_use = top_res["closeness"] if closeness_vec is None else closeness_vec
    r_use = top_res["ranks"] if ranks_vec is None else ranks_vec

    temp_df = pd.DataFrame({
        "Courier": alts,
        "Score": c_use,
        "Rank": r_use,
    }).sort_values("Rank").reset_index(drop=True)

    winner = temp_df.iloc[0]
    w_idx = int(np.argmax(w_use))
    w_crit = crits[w_idx]
    w_pct = w_use[w_idx] * 100

    # Find strongest criterion for winning courier
    alt_i = alts.index(winner["Courier"])
    best_crit_j = int(np.argmax(top_res["weighted_matrix"][alt_i]))
    best_crit_label = crits[best_crit_j]

    st.markdown(
        f"""
        <div class="rec-emerald">
            <div class="rec-pill">Our Recommendation</div>
            <div class="rec-winner">{winner['Courier']}</div>
            <div style="font-size:0.95rem;color:#A7F3D0;font-weight:600;">
                Overall TOPSIS Score: {winner['Score']:.4f}
            </div>
            <p class="rec-copy">
                <b>{winner['Courier']}</b> ranks #1 for <b>{st.session_state.dl_org}</b> based on
                balanced multi-criteria performance, led by <b>{w_crit}</b> ({w_pct:.1f}% weight)
                and strong standing on <b>{best_crit_label}</b>.
            </p>
            <div class="bullet-item">• Top weighted criterion: <b>{w_crit}</b> ({w_pct:.1f}%)</div>
            <div class="bullet-item">• Strongest weighted contribution: <b>{best_crit_label}</b></div>
            <div class="bullet-item">• AHP Consistency: <b>{"Acceptable" if ahp_res["is_consistent"] else "Review Required"}</b> (CR = {ahp_res["cr"]:.4f})</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Go to Final Recommendation Details", key=f"go_rec_{selected_page}", use_container_width=True):
        st.session_state.dl_page = "Final Recommendation"
        st.rerun()

# Top Header (Clean, No Images)
st.markdown(
    f"""
    <div class="top-banner">
        <div class="top-kicker">Decision Lens • {st.session_state.dl_org} Courier Selection DSS</div>
        <h1 class="top-heading">{selected_page}</h1>
        <p class="top-desc">Powered by AHP (Criteria Weights & Consistency) and TOPSIS (Alternative Ranking & Closeness)</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# PAGE 1: OVERVIEW
# ---------------------------------------------------------
if selected_page == "Overview":
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="kpi-box"><div class="kpi-lbl">Total Couriers</div><div class="kpi-val">{len(alts)}</div><div class="kpi-note">Active evaluated partners</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-box"><div class="kpi-lbl">Best Courier</div><div class="kpi-val">{best_courier["Courier"]}</div><div class="kpi-note">Rank #1 in TOPSIS</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-box"><div class="kpi-lbl">Highest Score</div><div class="kpi-val">{best_courier["TOPSIS_Score"]:.4f}</div><div class="kpi-note">+{best_courier["TOPSIS_Score"] - second_courier["TOPSIS_Score"]:.4f} vs #{2 if len(summary_df)>1 else 1}</div></div>', unsafe_allow_html=True)
    cr_status = "Acceptable" if ahp_res["is_consistent"] else "High CR"
    k4.markdown(f'<div class="kpi-box"><div class="kpi-lbl">Consistency Ratio</div><div class="kpi-val">{ahp_res["cr"]:.4f}</div><div class="kpi-note">{cr_status} (< 0.10)</div></div>', unsafe_allow_html=True)

    st.write("")
    row1_left, row1_mid, row1_right = st.columns([1.25, 1.15, 1.1])

    with row1_left:
        fig_rank_bar = px.bar(
            summary_df,
            x="Courier",
            y="TOPSIS_Score",
            text="TOPSIS_Score",
            color="Courier",
            color_discrete_sequence=GOLD_PALETTE,
        )
        fig_rank_bar.update_traces(texttemplate="%{text:.4f}", textposition="outside")
        fig_rank_bar.update_layout(showlegend=False, yaxis_range=[0, max(summary_df["TOPSIS_Score"]) * 1.2])
        st.plotly_chart(dark_chart_layout(fig_rank_bar, "Courier Ranking (TOPSIS Closeness)", 350), use_container_width=True)

    with row1_mid:
        w_donut_df = pd.DataFrame({
            "Criterion": crits,
            "Weight_Pct": np.round(ahp_weights * 100, 1),
        })
        fig_donut = px.pie(
            w_donut_df,
            names="Criterion",
            values="Weight_Pct",
            hole=0.58,
            color_discrete_sequence=GOLD_PALETTE,
        )
        fig_donut.update_traces(textinfo="percent", textfont_color="#FFFFFF")
        fig_donut.add_annotation(
            text=f"<b>{top_crit_pct:.1f}%</b><br>{top_crit_name}",
            x=0.5, y=0.5, font_size=13, font_color="#F7DF9E", showarrow=False
        )
        st.plotly_chart(dark_chart_layout(fig_donut, "Criteria Weights (AHP)", 350), use_container_width=True)

    with row1_right:
        render_recommendation_card()

    row2_left, row2_right = st.columns([1.55, 1])

    with row2_left:
        # Normalized performance profile across criteria (0-100)
        prof = pd.DataFrame({"Courier": alts})
        for j, c in enumerate(crits):
            vals = mdf[c].astype(float)
            vmin, vmax = vals.min(), vals.max()
            if vmax == vmin:
                prof[c] = 100.0
            elif is_benefit[j]:
                prof[c] = ((vals - vmin) / (vmax - vmin) * 100).round(1)
            else:
                prof[c] = ((vmax - vals) / (vmax - vmin) * 100).round(1)

        prof_long = prof.melt(id_vars="Courier", value_vars=crits, var_name="Criterion", value_name="Score_100")
        fig_line = px.line(
            prof_long,
            x="Criterion",
            y="Score_100",
            color="Courier",
            markers=True,
            color_discrete_sequence=GOLD_PALETTE,
        )
        fig_line.update_traces(line=dict(width=3), marker=dict(size=8))
        fig_line.update_layout(yaxis_range=[0, 108])
        st.plotly_chart(dark_chart_layout(fig_line, "Courier Performance Comparison (Normalized 0–100)", 320), use_container_width=True)

    with row2_right:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown("#### Quick What-If Weight Check")
        pick_c = st.selectbox("Select criterion to test", crits, index=top_crit_idx, key="ov_whatif_crit")
        p_idx = crits.index(pick_c)
        cur_pct = int(round(ahp_weights[p_idx] * 100))
        test_pct = st.slider(f"{pick_c} Weight (%)", 0, 100, cur_pct, key="ov_whatif_slider")

        mod_w = ahp_weights.copy()
        mod_w[p_idx] = test_pct / 100.0
        if mod_w.sum() <= 0:
            mod_w = np.ones_like(mod_w) / len(mod_w)
        else:
            mod_w = mod_w / mod_w.sum()

        sim_top = calculate_topsis(mdf.to_numpy(), mod_w, types)
        sim_best = alts[int(np.argmax(sim_top["closeness"]))]
        if sim_best == best_courier["Courier"]:
            st.success(f"**{sim_best}** remains #1 under this weight adjustment.")
        else:
            st.warning(f"Leader shifts to **{sim_best}** at {test_pct}% raw weight for {pick_c}.")
        st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# PAGE 2: CRITERIA MANAGEMENT
# ---------------------------------------------------------
elif selected_page == "Criteria Management":
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.markdown("### Edit Decision Matrix & Criterion Goals")
    st.caption("Edit any courier score directly in the table below. Changes apply immediately across all pages.")

    c_goal1, c_goal2 = st.columns([1.2, 1])
    with c_goal1:
        edited_matrix = st.data_editor(
            mdf,
            use_container_width=True,
            num_rows="fixed",
            key="cm_matrix_editor",
        )
        if st.button("Save Matrix Changes", type="primary"):
            vals = edited_matrix.to_numpy(dtype=float)
            if np.isnan(vals).any() or (vals <= 0).any():
                st.error("All values must be positive numbers.")
            else:
                st.session_state.dl_matrix_df = edited_matrix.copy()
                st.success("Decision matrix updated!")
                st.rerun()

    with c_goal2:
        st.markdown("**Criteria Optimization Direction**")
        new_types = []
        for idx, c in enumerate(crits):
            choice = st.selectbox(
                f"{c}",
                options=["cost", "benefit"],
                index=0 if types[idx] == "cost" else 1,
                key=f"cm_type_{idx}",
            )
            new_types.append(choice)
        if st.button("Apply Criteria Types"):
            st.session_state.dl_types = new_types
            st.success("Criteria types updated!")
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# PAGE 3: AHP ANALYSIS
# ---------------------------------------------------------
elif selected_page == "AHP Analysis":
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.markdown("### Pairwise Comparisons & Consistency Check (AHP)")
    n_c = len(crits)
    options = [float(v) for v in range(9, 1, -1)] + [1.0] + [1 / v for v in range(2, 10)]

    def fmt_saaty(v):
        return str(int(round(v))) if v >= 1 else f"1/{int(round(1 / v))}"

    def snap_saaty(v):
        return min(options, key=lambda o: abs(np.log(o) - np.log(v)))

    judgments = {}
    cols = st.columns(2)
    k_idx = 0
    for i in range(n_c):
        for j in range(i + 1, n_c):
            init_val = snap_saaty(st.session_state.dl_ahp_matrix[i, j])
            with cols[k_idx % 2]:
                judgments[(i, j)] = st.select_slider(
                    f"{crits[i]} vs {crits[j]}",
                    options=options,
                    value=init_val,
                    format_func=fmt_saaty,
                    key=f"ahp_slider_{i}_{j}",
                )
            k_idx += 1

    new_A = build_matrix_from_judgments(n_c, judgments)
    new_ahp = calculate_ahp(new_A)
    st.session_state.dl_ahp_matrix = new_A

    m1, m2, m3 = st.columns(3)
    m1.metric("Lambda Max (λ max)", f"{new_ahp['lambda_max']:.4f}")
    m2.metric("Consistency Index (CI)", f"{new_ahp['ci']:.4f}")
    m3.metric("Consistency Ratio (CR)", f"{new_ahp['cr']:.4f}", "Consistent" if new_ahp["is_consistent"] else "Inconsistent")

    if not new_ahp["is_consistent"]:
        wi, wj, wa, wimp = most_inconsistent_judgment(new_A, new_ahp["weights"])
        st.warning(f"CR ≥ {CR_THRESHOLD}. Consider reviewing **{crits[wi]} vs {crits[wj]}** (implied ≈ {wimp:.2f}).")

    w_tbl = pd.DataFrame({
        "Criterion": crits,
        "Type": types,
        "Weight": np.round(new_ahp["weights"], 4),
        "Weight (%)": np.round(new_ahp["weights"] * 100, 2),
    })
    st.dataframe(w_tbl, hide_index=True, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# PAGE 4: COURIER COMPARISON
# ---------------------------------------------------------
elif selected_page == "Courier Comparison":
    c1, c2 = st.columns(2)

    with c1:
        prof = pd.DataFrame({"Courier": alts})
        for j, c in enumerate(crits):
            vals = mdf[c].astype(float)
            vmin, vmax = vals.min(), vals.max()
            if vmax == vmin:
                prof[c] = 100.0
            elif is_benefit[j]:
                prof[c] = ((vals - vmin) / (vmax - vmin) * 100).round(1)
            else:
                prof[c] = ((vmax - vals) / (vmax - vmin) * 100).round(1)

        fig_radar = go.Figure()
        for idx, row in prof.iterrows():
            r_vals = [row[c] for c in crits] + [row[crits[0]]]
            t_vals = crits + [crits[0]]
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=r_vals,
                    theta=t_vals,
                    fill="toself",
                    name=str(row["Courier"]),
                    line=dict(color=GOLD_PALETTE[idx % len(GOLD_PALETTE)], width=2),
                    opacity=0.45,
                )
            )
        fig_radar.update_layout(
            polar=dict(
                bgcolor="rgba(16, 26, 47, 0.85)",
                radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(255,255,255,0.12)"),
                angularaxis=dict(gridcolor="rgba(255,255,255,0.12)"),
            ),
            paper_bgcolor="rgba(16, 26, 47, 0.85)",
            font=dict(color="#E2E8F0"),
            title="Multi-Criteria Radar Profile (0–100)",
            height=410,
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    with c2:
        dist_long = summary_df.melt(id_vars="Courier", value_vars=["S_Plus", "S_Minus"], var_name="Distance", value_name="Value")
        fig_dist = px.bar(
            dist_long,
            x="Courier",
            y="Value",
            color="Distance",
            barmode="group",
            color_discrete_sequence=["#E6C378", "#4EA8DE"],
        )
        st.plotly_chart(dark_chart_layout(fig_dist, "TOPSIS Distances: Ideal (S+) vs Anti-Ideal (S-)", 410), use_container_width=True)

    st.dataframe(summary_df, hide_index=True, use_container_width=True)

# ---------------------------------------------------------
# PAGE 5: SENSITIVITY ANALYSIS
# ---------------------------------------------------------
elif selected_page == "Sensitivity Analysis":
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.markdown("### Interactive Weight Sensitivity (What-If Simulator)")
    sens_c = st.selectbox("Choose criterion to sweep", crits, index=top_crit_idx, key="sens_crit")
    s_idx = crits.index(sens_c)

    grid_pct = np.linspace(0, 100, 21)
    rows_sens = []
    for pct in grid_pct:
        w_try = ahp_weights.copy()
        w_try[s_idx] = pct / 100.0
        w_try = w_try / w_try.sum() if w_try.sum() > 0 else np.ones_like(w_try) / len(w_try)
        t_try = calculate_topsis(mdf.to_numpy(), w_try, types)
        for a_i, a_name in enumerate(alts):
            rows_sens.append({
                f"{sens_c}_Weight_Pct": round(float(pct), 1),
                "Courier": a_name,
                "Closeness": round(float(t_try["closeness"][a_i]), 4),
            })

    sens_df = pd.DataFrame(rows_sens)
    fig_sens = px.line(
        sens_df,
        x=f"{sens_c}_Weight_Pct",
        y="Closeness",
        color="Courier",
        markers=True,
        color_discrete_sequence=GOLD_PALETTE,
    )
    st.plotly_chart(dark_chart_layout(fig_sens, f"Closeness Sensitivity as {sens_c} Weight Varies (0%–100%)", 400), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# PAGE 6: FINAL RECOMMENDATION
# ---------------------------------------------------------
elif selected_page == "Final Recommendation":
    r_left, r_right = st.columns([1.15, 1])
    with r_left:
        render_recommendation_card()
    with r_right:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.markdown("#### Ranking Comparison (TOPSIS vs Weighted Reference)")
        st.dataframe(
            summary_df[["Courier", "TOPSIS_Score", "TOPSIS_Rank", "Weighted_Score", "Weighted_Rank"]],
            hide_index=True,
            use_container_width=True,
        )
        st.markdown("#### Key Decision Takeaways")
        st.markdown(f"- **Primary Choice:** **{best_courier['Courier']}** (Score: **{best_courier['TOPSIS_Score']:.4f}**)")
        st.markdown(f"- **Runner-Up:** **{second_courier['Courier']}** (Score: **{second_courier['TOPSIS_Score']:.4f}**)")
        st.markdown(f"- **Dominant Criterion:** **{top_crit_name}** (**{top_crit_pct:.1f}%**)")
        st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------
# PAGE 7: REPORTS
# ---------------------------------------------------------
elif selected_page == "Reports":
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.markdown("### Executive Decision Report & Export")
    st.markdown(f"**Organization:** {st.session_state.dl_org}")
    st.markdown(f"**Recommended Courier:** {best_courier['Courier']} (TOPSIS Closeness: {best_courier['TOPSIS_Score']:.4f})")
    st.markdown(f"**AHP Consistency Ratio (CR):** {ahp_res['cr']:.4f}")
    st.dataframe(summary_df, hide_index=True, use_container_width=True)

    st.download_button(
        "Download Ranking Table (CSV)",
        data=summary_df.to_csv(index=False).encode("utf-8"),
        file_name="nilewear_decision_lens_ranking.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)