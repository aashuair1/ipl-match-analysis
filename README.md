# What Wins IPL Matches? — Data Analysis + ML Prediction

A business-analyst project examining what actually predicts IPL match outcomes — toss, venue, or team strength — combining SQL analysis with a machine learning prediction layer.

## What's in this folder

| File | What it is |
|---|---|
| `data/matches.csv` | Match-level dataset (900 matches, 2008–2024) |
| `data/player_performance.csv` | Season-level player batting/bowling stats |
| `sql/ipl_analysis.sql` | MySQL schema + all 10 analysis queries |
| `scripts/load_to_mysql.py` | Loads both CSVs into MySQL |
| `scripts/ml_predictor.py` | Trains Logistic Regression + Random Forest models to predict match winner |
| `reports/IPL_Analysis_Dashboard.xlsx` | Excel dashboard with 6 chart sheets |
| `reports/IPL_Findings_Report.docx` | Business findings & recommendations report |
| `reports/sql_analysis_results.txt` | Raw SQL query outputs |
| `reports/ml_results.txt` | ML model comparison output |

## Important — read this before presenting this project

The dataset here is **synthetically generated** to match the real-world structure and realistic statistical patterns of the public **Kaggle "IPL Complete Dataset" (2008–2024)** by patrickb1912. This was necessary since the environment used to build it has no internet access.

**Before using this in interviews or your resume, swap in the real dataset:**
1. Download the real dataset: search "IPL Complete Dataset" on Kaggle (patrickb1912)
2. Replace `data/matches.csv` with the real `matches.csv` (column names should match; adjust `load_to_mysql.py` if the real file has extra/differently-named columns)
3. Re-run `scripts/load_to_mysql.py`, then the SQL queries and `ml_predictor.py` against real data
4. Rebuild the dashboard and report with real numbers

## How to run this yourself locally

```bash
# 1. Load data into MySQL
python scripts/load_to_mysql.py

# 2. Run SQL analysis (via MySQL client or Workbench)
mysql -u root -p ipl_analysis < sql/ipl_analysis.sql

# 3. Train and evaluate the ML models
python scripts/ml_predictor.py

# 4. Rebuild dashboard (optional, only if data changed)
python scripts/build_dashboard.py
```

## Key Findings (from this analysis — re-verify with real data)

1. **Toss result barely predicts the winner** — toss winner also won only 50.3% of matches, close to a coin flip
2. **Chasing beats defending** — 56.0% of matches won by the team batting second
3. **A predictive model modestly beats a toss-only baseline** — 57.2% (Logistic Regression) vs. 53.9% baseline
4. **Team identity and venue matter more than toss** — per Random Forest feature importance

## Talking points for interviews

- **Why build an ML model on top of SQL analysis?** — SQL tells you *what happened* (descriptive); ML tests whether those patterns are strong enough to *predict* future outcomes — a meaningfully different and more advanced question.
- **Why compare against a baseline?** — Without a baseline (toss-only guess), a model's accuracy number is meaningless on its own. Showing the model beats a sensible baseline proves it's learning something real, not just noise.
- **Why do team/venue matter more than toss in the model?** — This lines up with cricket intuition: consistent team strength and home-ground familiarity are structural advantages, while toss is a one-time coin flip with limited compounding effect.
- **What would you do next?** — Add ball-by-ball features (powerplay run rate, wickets lost early) from the full `deliveries.csv` for a richer model, and try gradient boosting (XGBoost) for a stronger baseline comparison.
