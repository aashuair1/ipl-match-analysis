"""
Trains match-outcome prediction models on the REAL Kaggle IPL matches.csv.
Run from your project folder: python scripts/ml_predictor_real.py
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

matches = pd.read_csv("data/matches.csv")

# Drop tie/no-result matches (no winner to predict)
matches = matches.dropna(subset=["winner"]).copy()
matches = matches.dropna(subset=["venue", "toss_decision"]).copy()

# Target: did team1 win?
matches["team1_won"] = (matches["winner"] == matches["team1"]).astype(int)

le_team = LabelEncoder()
all_teams = pd.concat([matches["team1"], matches["team2"]]).unique()
le_team.fit(all_teams)

le_venue = LabelEncoder()
le_venue.fit(matches["venue"])

le_toss_decision = LabelEncoder()
le_toss_decision.fit(matches["toss_decision"])

X = pd.DataFrame({
    "team1_enc": le_team.transform(matches["team1"]),
    "team2_enc": le_team.transform(matches["team2"]),
    "venue_enc": le_venue.transform(matches["venue"]),
    "toss_winner_is_team1": (matches["toss_winner"] == matches["team1"]).astype(int),
    "toss_decision_enc": le_toss_decision.transform(matches["toss_decision"]),
})
y = matches["team1_won"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# Baseline: assume toss winner always wins
baseline_pred = (matches.loc[X_test.index, "toss_winner"] == matches.loc[X_test.index, "team1"]).astype(int)
baseline_acc = accuracy_score(y_test, baseline_pred)

logreg = LogisticRegression(max_iter=1000)
logreg.fit(X_train, y_train)
logreg_acc = accuracy_score(y_test, logreg.predict(X_test))

rf = RandomForestClassifier(n_estimators=200, max_depth=6, random_state=42)
rf.fit(X_train, y_train)
rf_acc = accuracy_score(y_test, rf.predict(X_test))

importances = pd.Series(rf.feature_importances_, index=X.columns).sort_values(ascending=False)

results = f"""
IPL MATCH OUTCOME PREDICTION - MODEL COMPARISON (REAL DATA)
=============================================================

Dataset: {len(matches)} matches | Train: {len(X_train)} | Test: {len(X_test)}

Baseline (assume toss winner always wins):  {baseline_acc*100:.2f}% accuracy
Logistic Regression:                         {logreg_acc*100:.2f}% accuracy
Random Forest:                               {rf_acc*100:.2f}% accuracy

Feature Importance (Random Forest):
{importances.to_string()}
"""

print(results)
with open("reports/ml_results_real.txt", "w") as f:
    f.write(results)
print("Saved -> reports/ml_results_real.txt")
