# NileWear Courier Selection DSS

An interactive Decision Support System built with **Streamlit** and **Plotly** for the DSS course project. It selects the best courier partner for NileWear, an Egyptian online fashion brand, using AHP and TOPSIS multi-criteria decision-making methods.

## Features

- Editable problem definition, criteria, alternatives, and decision matrix
- AHP pairwise comparisons with consistency ratio
- TOPSIS ranking with ideal and anti-ideal distances
- Interactive Plotly charts and downloadable CSV results

## Run locally

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1  # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m pytest
streamlit run app.py
```

## Project structure

```text
app.py                # Streamlit DSS application
ahp_engine.py         # AHP calculation engine
topsis_engine.py      # TOPSIS calculation engine
requirements.txt      # Python dependencies
data/case.json        # Default case data
.streamlit/config.toml# Streamlit theme
tests/                # Automated tests
docs/                 # Project methodology documentation
screenshots/          # Application screenshots
```
