-- ============================================================
-- IPL Match Analysis — MySQL analysis queries
-- Run after loading data with load_to_mysql.py
-- ============================================================

USE ipl_analysis;

-- Q1: Overall toss impact
SELECT
    COUNT(*) AS total_matches,
    SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) AS toss_winner_also_won,
    ROUND(100.0 * SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) / COUNT(*), 2) AS toss_win_correlation_pct
FROM matches;

-- Q2: Toss decision (bat vs field) win rate
SELECT
    toss_decision,
    COUNT(*) AS total_matches,
    SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) AS toss_winner_won,
    ROUND(100.0 * SUM(CASE WHEN toss_winner = winner THEN 1 ELSE 0 END) / COUNT(*), 2) AS win_rate_pct
FROM matches
GROUP BY toss_decision;

-- Q3: Team win rate (overall)
SELECT winner AS team, COUNT(*) AS wins
FROM matches
GROUP BY winner
ORDER BY wins DESC;

-- Q4: Matches played per venue
SELECT venue, COUNT(*) AS matches_at_venue
FROM matches
GROUP BY venue
ORDER BY matches_at_venue DESC;

-- Q5: Win margin type distribution (chased vs defended)
SELECT
    CASE WHEN win_by_runs > 0 THEN 'Won by runs (defended)' ELSE 'Won by wickets (chased)' END AS win_type,
    COUNT(*) AS total,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM matches), 2) AS pct_of_matches
FROM matches
GROUP BY win_type;

-- Q6: Season-by-season match count
SELECT season, COUNT(*) AS matches_played
FROM matches
GROUP BY season
ORDER BY season;

-- Q7: Top 10 players by total runs (all seasons combined)
SELECT
    player,
    SUM(runs) AS total_runs,
    SUM(matches_played) AS total_matches,
    ROUND(AVG(strike_rate), 1) AS avg_strike_rate
FROM player_performance
GROUP BY player
ORDER BY total_runs DESC
LIMIT 10;

-- Q8: Top 10 bowlers by total wickets
SELECT
    player,
    SUM(wickets) AS total_wickets,
    ROUND(AVG(economy), 2) AS avg_economy
FROM player_performance
GROUP BY player
ORDER BY total_wickets DESC
LIMIT 10;

-- Q9: Close matches (margin < 10 runs or 1-2 wickets)
SELECT
    COUNT(*) AS close_matches,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM matches), 2) AS pct_of_all_matches
FROM matches
WHERE (win_by_runs > 0 AND win_by_runs < 10)
   OR (win_by_wickets > 0 AND win_by_wickets <= 2);

-- Q10: Player of the match — most frequent winners
SELECT player_of_match, COUNT(*) AS awards
FROM matches
GROUP BY player_of_match
ORDER BY awards DESC
LIMIT 10;
