# 🌍 Africa Export Radar

Identifying Russia's export opportunities in African markets with data science and machine learning.

**Live dashboard:** https://africa-export-radar-jj.streamlit.app/ (Russian / English)

| Stage | Question | Method | Status |
|---|---|---|---|
| Research project (НИРС) | Which African countries have similar import profiles, and what can Russia sell to each group? | CLR + k-means clustering, revealed comparative advantage, fit score | ✅ analysis done |
| Master's thesis (ВКР) | Where to sell what, how much, and why? | Gravity model + gradient boosting + SHAP | ⏳ planned |

## Key results (2019–2023)
- **3 groups of African countries** by import structure:
  1. *Developing agrarian markets* (30 countries): fertilizer imports ×2.1 the African average.
  2. *Diversified middle-income economies* (17): machinery and manufactures.
  3. *Small island and port states* (7): food ×2.4.
- **Russia is competitive in 7 of 15 product families**: fertilizers (RCA 7.8), fuels (4.7), cereals (3.0), oils, wood, steel, metals.
- **Russia holds 2.1 % of Africa's imports.** It is already over-represented in cereals; the largest gap is in fuels (≈ 6.5 bn $/yr).
- **Priorities:** fertilizers, fuels and vegetable oils for group 1; fuels for group 2; group 3 is a niche.

## Structure
```
app/              Streamlit dashboard
assets/           Africa country shapes (Natural Earth, public domain)
data/raw/         raw API downloads (not committed)
data/processed/   clean datasets produced by each step
data/dashboard/   compact files read by the dashboard
docs/journal.md   research log, step by step (in Russian)
docs/glossary.md  key terms in English, Russian and French
notebooks/        analysis notebooks (03 coverage → 11c fit score)
scripts/          one script per step (data collection runs in GitHub Actions)
src/aer/          project code
```

## Data sources
- [UN Comtrade](https://comtradeplus.un.org/) — trade flows by product (HS codes). Russia stopped publishing detailed trade data in 2022, so its exports are measured with **mirror data** (what partners declare importing from Russia).
- [World Bank WDI](https://data.worldbank.org/) — GDP per capita, population.

## Languages
- **English:** code, comments, notebooks, README, commits.
- **Russian:** research log (`docs/journal.md`), university report and presentation (Tomsk Polytechnic University).
- **Dashboard:** Russian and English.
- Terms in all three languages: `docs/glossary.md`.

## Run the dashboard
```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```
After changing the analysis, refresh the dashboard files with `PYTHONPATH=src python scripts/step12_dashboard_data.py`.

## API key
Copy `.env.example` to `.env` and add your UN Comtrade key. Never commit `.env`.

---
**Author:** Jean-Jaurès Kedji — MSc Big Data, Tomsk Polytechnic University
