# 🌍 Africa Export Radar

**Work in progress.** Identifying Russia's export opportunities in African markets with machine learning.

| Stage | Question | Method | Status |
|---|---|---|---|
| Research project (НИРС) | Which African countries have similar import profiles? | Clustering (k-means, Ward) | 🚧 in progress |
| Master's thesis (ВКР) | Where to sell what, how much, and why? | Gravity model + gradient boosting + SHAP | ⏳ planned |

## Structure

```
app/            Streamlit dashboard (currently a mockup on fictional data)
assets/         Africa country shapes (Natural Earth, public domain)
data/mock/      FICTIONAL data used only to design the dashboard
data/raw/       raw API downloads (not committed)
data/processed/ clean datasets used by the analysis
docs/journal.md research log, step by step (in Russian)
docs/glossary.md key terms in English, Russian and French
notebooks/      step-by-step analysis notebooks (03 coverage → 10 interpretation)
src/aer/        project code
```

## Data sources
- [UN Comtrade](https://comtradeplus.un.org/) — trade flows by product (HS codes). Russia stopped publishing detailed trade data in 2022, so its exports are measured with **mirror data** (what partners declare importing from Russia).
- [World Bank WDI](https://data.worldbank.org/) — GDP per capita, population.

## Languages
- **English:** code, comments, notebooks, README, commits.
- **Russian:** research log (`docs/journal.md`), university report and presentation (Tomsk Polytechnic University).
- **Dashboard:** Russian and English.
- Terms in all three languages: `docs/glossary.md`.

## Run the mockup
```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## API key
Copy `.env.example` to `.env` and add your UN Comtrade key. Never commit `.env`.

---
**Author:** Jean-Jaurès Kedji — MSc Big Data, Tomsk Polytechnic University
