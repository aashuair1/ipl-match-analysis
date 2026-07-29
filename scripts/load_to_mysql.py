"""
Loads data/matches.csv and data/player_performance.csv into a local MySQL database.
Run from your project folder: python scripts/load_to_mysql.py

Before running: edit MYSQL_PASSWORD below to your actual MySQL root password.
"""
import pandas as pd
import mysql.connector

MYSQL_HOST = "localhost"
MYSQL_USER = "root"
MYSQL_PASSWORD = "YOUR_MYSQL_PASSWORD_HERE"   # <-- change this
MYSQL_DB = "ipl_analysis"

conn = mysql.connector.connect(host=MYSQL_HOST, user=MYSQL_USER, password=MYSQL_PASSWORD)
cursor = conn.cursor()
cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DB}")
cursor.execute(f"USE {MYSQL_DB}")

cursor.execute("""
CREATE TABLE IF NOT EXISTS matches (
    id INT PRIMARY KEY,
    season INT,
    city VARCHAR(50),
    venue VARCHAR(100),
    team1 VARCHAR(50),
    team2 VARCHAR(50),
    toss_winner VARCHAR(50),
    toss_decision VARCHAR(10),
    winner VARCHAR(50),
    win_by_runs INT,
    win_by_wickets INT,
    player_of_match VARCHAR(30)
)
""")
cursor.execute("TRUNCATE TABLE matches")

cursor.execute("""
CREATE TABLE IF NOT EXISTS player_performance (
    season INT,
    player VARCHAR(30),
    matches_played INT,
    runs INT,
    strike_rate DECIMAL(6,2),
    wickets INT,
    economy DECIMAL(5,2)
)
""")
cursor.execute("TRUNCATE TABLE player_performance")

matches = pd.read_csv("data/matches.csv")
matches_insert = """
INSERT INTO matches (id, season, city, venue, team1, team2, toss_winner, toss_decision,
                      winner, win_by_runs, win_by_wickets, player_of_match)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""
cursor.executemany(matches_insert, [tuple(r) for r in matches.itertuples(index=False)])

player_perf = pd.read_csv("data/player_performance.csv")
perf_insert = """
INSERT INTO player_performance (season, player, matches_played, runs, strike_rate, wickets, economy)
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""
cursor.executemany(perf_insert, [tuple(r) for r in player_perf.itertuples(index=False)])

conn.commit()
print(f"Inserted {len(matches)} matches and {len(player_perf)} player-season rows into {MYSQL_DB}")

cursor.close()
conn.close()
print("Done.")
