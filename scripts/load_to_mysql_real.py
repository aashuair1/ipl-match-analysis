"""
Loads the REAL Kaggle IPL matches.csv into MySQL, mapping its actual columns
(result / result_margin) into win_by_runs / win_by_wickets so the rest of the
pipeline (SQL queries, dashboard, ML script) works unchanged.

Run from your project folder: python scripts/load_to_mysql.py
Before running: edit MYSQL_PASSWORD below to your actual MySQL root password.
"""
import pandas as pd
import mysql.connector

MYSQL_HOST = "localhost"
MYSQL_USER = "root"
MYSQL_PASSWORD = "Aashuair2@"   # <-- change this
MYSQL_DB = "ipl_analysis"

# ---- 1. Read the real dataset ----
matches = pd.read_csv("data/matches.csv")
print(f"Loaded {len(matches)} rows from real matches.csv")
print("Columns found:", list(matches.columns))

# ---- 2. Derive win_by_runs / win_by_wickets from result + result_margin ----
matches["win_by_runs"] = matches.apply(
    lambda r: int(r["result_margin"]) if r["result"] == "runs" and pd.notna(r["result_margin"]) else 0,
    axis=1
)
matches["win_by_wickets"] = matches.apply(
    lambda r: int(r["result_margin"]) if r["result"] == "wickets" and pd.notna(r["result_margin"]) else 0,
    axis=1
)

# ---- 3. Handle ties / no-result matches (winner may be NaN) ----
before = len(matches)
matches = matches.dropna(subset=["winner"]).copy()
print(f"Dropped {before - len(matches)} tie/no-result matches with no winner "
      f"(kept {len(matches)} decisive matches for analysis)")

# ---- 4. Keep only the columns our pipeline expects ----
matches_clean = matches[[
    "id", "season", "city", "venue", "team1", "team2", "toss_winner",
    "toss_decision", "winner", "win_by_runs", "win_by_wickets", "player_of_match"
]].copy()
matches_clean["player_of_match"] = matches_clean["player_of_match"].fillna("Unknown")
matches_clean["city"] = matches_clean["city"].fillna("Unknown")

# ---- 5. Connect to MySQL, create DB + table ----
conn = mysql.connector.connect(host=MYSQL_HOST, user=MYSQL_USER, password=MYSQL_PASSWORD)
cursor = conn.cursor()
cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DB}")
cursor.execute(f"USE {MYSQL_DB}")

cursor.execute("""
CREATE TABLE IF NOT EXISTS matches (
    id INT PRIMARY KEY,
    season VARCHAR(10),
    city VARCHAR(50),
    venue VARCHAR(150),
    team1 VARCHAR(50),
    team2 VARCHAR(50),
    toss_winner VARCHAR(50),
    toss_decision VARCHAR(10),
    winner VARCHAR(50),
    win_by_runs INT,
    win_by_wickets INT,
    player_of_match VARCHAR(60)
)
""")
cursor.execute("TRUNCATE TABLE matches")

insert_query = """
INSERT INTO matches (id, season, city, venue, team1, team2, toss_winner, toss_decision,
                      winner, win_by_runs, win_by_wickets, player_of_match)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""
rows = [tuple(r) for r in matches_clean.itertuples(index=False)]
cursor.executemany(insert_query, rows)
conn.commit()

print(f"Inserted {len(rows)} matches into {MYSQL_DB}.matches")

# ---- Note on player_performance ----
print("\nNOTE: player_performance table is NOT loaded by this script.")
print("The real dataset doesn't include season-level player aggregates directly —")
print("those would need to be computed from deliveries.csv (ball-by-ball data).")
print("For now, top-player queries will use the synthetic player_performance.csv")
print("unless you want to build a real aggregation from deliveries.csv next.")

cursor.close()
conn.close()
print("\nDone.")
