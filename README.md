# NileWear Courier Selection DSS

An interactive Decision Support System built with **Streamlit** and **Plotly** for the DSS course project. It selects the best courier partner for NileWear, an Egyptian online fashion brand, using **AHP** to weight the criteria and **TOPSIS** to rank the couriers.

🔗 **Live app:** [Open NileWear DSS on Streamlit](https://nilewear-dss.streamlit.app/)

![Dashboard](screenshots/dashboard.png)

## Features

- **Problem definition and hierarchy**: goal, 5 criteria, 4 alternatives, all editable
- **AHP**: Saaty 1-9 pairwise comparisons, criteria weights, λmax, CI, CR with a consistency check and a hint for the most inconsistent judgment
- **TOPSIS**: normalization, weighted matrix, ideal / anti-ideal solutions, S+, S-, closeness (Ci) and ranking
- **4 KPI cards**: recommended courier, closeness, Consistency Ratio, λmax
- **3 interactive Plotly charts**:
  - Criteria weights (AHP)
  - Closeness score by courier (comparison)
  - Distance to ideal vs anti-ideal (S+, S-)
- **Automated insights** that update with every input change
- **Step-by-step calculations** for the committee discussion
- **One-click CSV download** of the final ranking
- **Fully dynamic**: edit the decision matrix, the pairwise judgments, the criteria or the alternatives, and all results recalculate instantly

## Dataset

Illustrative NileWear data (not official courier prices), stored in `data/case.json`.

| Courier | Cost (EGP) | Time (days) | Delay (%) | Quality (1-5) | API (1-10) |
|---|---|---|---|---|---|
| Bosta | 55 | 1.8 | 6.0 | 4.4 | 9.5 |
| Mylerz | 50 | 1.5 | 7.0 | 4.1 | 9.0 |
| Aramex | 75 | 2.5 | 9.0 | 3.8 | 8.5 |
| J&T Express | 48 | 2.2 | 11.0 | 3.6 | 8.0 |

Cost, Time and Delay are **cost** criteria (lower is better). Quality and API are **benefit** criteria (higher is better).

## Results

**AHP weights**: Cost 0.3186, Time 0.3186, Delay 0.1841, Quality 0.1100, API 0.0687.
λmax = 5.0364, CI = 0.0091, RI = 1.12, **CR = 0.0081 < 0.10** (consistent).

**TOPSIS ranking**

| Rank | Courier | S+ | S- | Ci |
|---|---|---|---|---|
| 1 | Mylerz | 0.0130 | 0.1131 | 0.8968 |
| 2 | Bosta | 0.0303 | 0.0955 | 0.7589 |
| 3 | J&T Express | 0.0782 | 0.0778 | 0.4988 |
| 4 | Aramex | 0.1130 | 0.0220 | 0.1629 |

## Final Recommendation

1. **Choose Mylerz.** It has the fastest delivery (1.5 days) and the second-lowest cost (50 EGP), and cost plus time carry about 64% of the decision weight.
2. **Bosta is the strong alternative.** It leads on quality (4.4) and API (9.5). With the weights Cost, Time, Delay = 0.15 each, Quality = 0.30 and API = 0.25, Bosta overtakes Mylerz, so revisit the decision if management shifts priority toward quality and integration.
3. **Avoid Aramex.** The highest cost (75 EGP) and the slowest delivery (2.5 days) place it last.

## Run Locally

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest                  # verify the numbers
streamlit run app.py
```

## Project Structure

```
app.py                # Streamlit DSS (inputs, results, charts, insights)
ahp_engine.py         # AHP: weights, lambda max, CI, CR, consistency hints
topsis_engine.py      # TOPSIS: normalization, ideal solutions, distances, ranking
requirements.txt      # Dependencies
.streamlit/config.toml# Theme
data/case.json        # All case numbers (single source of truth)
tests/test_dss.py     # Checks against hand calculations
docs/                 # AHP methodology and slide notes
screenshots/          # README images
```

## Methodology

- **AHP**: pairwise matrix ➜ column normalization ➜ row average = weights ➜ λmax ➜ CI = (λmax − n)/(n − 1) ➜ CR = CI/RI, accepted if CR < 0.10.
- **TOPSIS**: vector normalization ➜ weighted matrix ➜ A+ / A- ➜ S+ / S- ➜ Ci = S-/(S+ + S-) ➜ rank. Validated against the hand-solved lecture example.

## Limitations

Values are illustrative, ratings and API scores are subjective, and AHP judgments reflect a single management view.

## Team

| Role | Member | ID |
|---|---|---|
| Problem & Data | Alaa Abdelhalim Galal Abdelhalim | 57953 |
| AHP | Mariam Ibrahim Amin Elrefaei | 29686 |
| TOPSIS | Youmna Mostafa Ismail | 57917 |
| Streamlit UI | Mariam Luke Faik Hanna | 57940 |
| Results & Charts | Rokaya Ahmed El Said | 57886 |
| Presentation & Docs | Dawlat Mohamed Ragab Ramadan | 57957 |

## Tech Stack

Python, Pandas, NumPy, Plotly, Streamlit, Git & GitHub
