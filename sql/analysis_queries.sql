-- ============================================================================
-- IPL Cricket Performance Dashboard - SQL Analysis Queries
-- Compatible with MySQL 8+ and SQLite 3.25+ (window functions supported).
-- Note: Super overs (is_super_over = 1) are excluded from main career totals.
-- ============================================================================


-- ----------------------------------------------------------------------------
-- Query 1: Tournament Overview KPIs (Matches, Seasons, Runs, Wickets)
-- ----------------------------------------------------------------------------
SELECT
    COUNT(DISTINCT m.id) AS total_matches,
    COUNT(DISTINCT m.season_year) AS total_seasons,
    SUM(CASE WHEN d.is_super_over = 0 THEN d.total_runs ELSE 0 END) AS total_runs,
    SUM(CASE WHEN d.is_super_over = 0 THEN d.is_wicket ELSE 0 END) AS total_wickets,
    SUM(CASE WHEN d.is_super_over = 0 AND d.batter_runs = 4 THEN 1 ELSE 0 END) AS total_fours,
    SUM(CASE WHEN d.is_super_over = 0 AND d.batter_runs = 6 THEN 1 ELSE 0 END) AS total_sixes
FROM matches m
JOIN deliveries d ON m.id = d.match_id;


-- ----------------------------------------------------------------------------
-- Query 2: Top 15 Run Scorers with RANK() and DENSE_RANK()
-- Why both? If two players tie at rank 3, RANK() gives 3, 3, 5 (skips 4),
-- whereas DENSE_RANK() gives 3, 3, 4 (no gap after ties).
-- ----------------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY SUM(runs) DESC) AS run_rank,
    DENSE_RANK() OVER (ORDER BY SUM(runs) DESC) AS dense_run_rank,
    player_name,
    COUNT(*) AS innings,
    SUM(not_out) AS not_outs,
    SUM(was_dismissed) AS dismissals,
    SUM(runs) AS total_runs,
    MAX(runs) AS highest_score,
    COALESCE(CAST(ROUND(SUM(runs) * 1.0 / NULLIF(SUM(was_dismissed), 0), 2) AS CHAR), 'N/A') AS batting_average,
    ROUND(SUM(runs) * 100.0 / NULLIF(SUM(balls_faced), 0), 2) AS strike_rate
FROM batting_innings
GROUP BY player_name
ORDER BY total_runs DESC
LIMIT 15;


-- ----------------------------------------------------------------------------
-- Query 3: Top 15 Wicket Takers with RANK() (Ties share rank)
-- Bowler wickets exclude run-outs, retired hurt, retired out, etc.
-- ----------------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY SUM(wickets) DESC) AS wicket_rank,
    DENSE_RANK() OVER (ORDER BY SUM(wickets) DESC) AS dense_wicket_rank,
    player_name,
    COUNT(*) AS innings_bowled,
    ROUND(SUM(legal_balls) / 6.0, 2) AS overs_decimal,
    SUM(runs_conceded) AS runs_conceded,
    SUM(wickets) AS wickets,
    ROUND(SUM(runs_conceded) / NULLIF(SUM(legal_balls) / 6.0, 0), 2) AS economy,
    ROUND(SUM(runs_conceded) * 1.0 / NULLIF(SUM(wickets), 0), 2) AS bowling_average,
    ROUND(SUM(legal_balls) * 1.0 / NULLIF(SUM(wickets), 0), 2) AS bowling_strike_rate
FROM bowling_innings
GROUP BY player_name
ORDER BY wickets DESC, economy ASC
LIMIT 15;


-- ----------------------------------------------------------------------------
-- Query 4: Top 10 Batting Averages (Minimum 1,000 runs)
-- Demonstrates why dismissals (not innings) is the denominator.
-- ----------------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY (SUM(runs) * 1.0 / NULLIF(SUM(was_dismissed), 0)) DESC) AS avg_rank,
    player_name,
    COUNT(*) AS innings,
    SUM(not_out) AS not_outs,
    SUM(was_dismissed) AS dismissals,
    SUM(runs) AS total_runs,
    ROUND(SUM(runs) * 1.0 / NULLIF(SUM(was_dismissed), 0), 2) AS batting_average
FROM batting_innings
GROUP BY player_name
HAVING SUM(runs) >= 1000 AND SUM(was_dismissed) > 0
ORDER BY batting_average DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 5: Top 10 Highest Strike Rates (Minimum 500 balls faced)
-- Balls faced excludes wides and includes no-balls.
-- ----------------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY (SUM(runs) * 100.0 / NULLIF(SUM(balls_faced), 0)) DESC) AS sr_rank,
    player_name,
    SUM(runs) AS total_runs,
    SUM(balls_faced) AS balls_faced,
    SUM(fours) AS fours,
    SUM(sixes) AS sixes,
    ROUND(SUM(runs) * 100.0 / NULLIF(SUM(balls_faced), 0), 2) AS strike_rate
FROM batting_innings
GROUP BY player_name
HAVING SUM(balls_faced) >= 500
ORDER BY strike_rate DESC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 6: Top 10 Most Economical Bowlers (Minimum 300 legal balls / 50 overs)
-- Economy = bowler-conceded runs / (legal_balls / 6.0).
-- ----------------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY (SUM(runs_conceded) / NULLIF(SUM(legal_balls) / 6.0, 0)) ASC) AS econ_rank,
    player_name,
    SUM(legal_balls) AS legal_balls,
    ROUND(SUM(legal_balls) / 6.0, 1) AS overs,
    SUM(runs_conceded) AS runs_conceded,
    SUM(wickets) AS wickets,
    ROUND(SUM(runs_conceded) / NULLIF(SUM(legal_balls) / 6.0, 0), 2) AS economy
FROM bowling_innings
GROUP BY player_name
HAVING SUM(legal_balls) >= 300
ORDER BY economy ASC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 7: Top 10 Bowling Strike Rates (Minimum 50 wickets)
-- Bowling strike rate = legal_balls / wickets_credited.
-- ----------------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY (SUM(legal_balls) * 1.0 / NULLIF(SUM(wickets), 0)) ASC) AS bowl_sr_rank,
    player_name,
    SUM(wickets) AS wickets,
    SUM(legal_balls) AS legal_balls,
    ROUND(SUM(runs_conceded) * 1.0 / NULLIF(SUM(wickets), 0), 2) AS bowling_average,
    ROUND(SUM(legal_balls) * 1.0 / NULLIF(SUM(wickets), 0), 2) AS bowling_strike_rate
FROM bowling_innings
GROUP BY player_name
HAVING SUM(wickets) >= 50
ORDER BY bowling_strike_rate ASC
LIMIT 10;


-- ----------------------------------------------------------------------------
-- Query 8: Player Season-by-Season Batting Trend (Example: Virat Kohli)
-- ----------------------------------------------------------------------------
SELECT
    season_year,
    player_name,
    innings,
    not_outs,
    dismissals,
    runs,
    balls_faced,
    highest_score,
    COALESCE(CAST(batting_average AS CHAR), 'N/A') AS batting_average,
    strike_rate,
    fours,
    sixes
FROM batting_season_summary
WHERE player_name = 'V Kohli'
ORDER BY season_year ASC;


-- ----------------------------------------------------------------------------
-- Query 9: Player Season-by-Season Bowling Trend (Example: Jasprit Bumrah)
-- ----------------------------------------------------------------------------
SELECT
    season_year,
    player_name,
    innings,
    overs_notation,
    runs_conceded,
    wickets,
    bowling_economy,
    COALESCE(CAST(bowling_average AS CHAR), 'N/A') AS bowling_average,
    COALESCE(CAST(bowling_strike_rate AS CHAR), 'N/A') AS bowling_strike_rate
FROM bowling_season_summary
WHERE player_name = 'JJ Bumrah'
ORDER BY season_year ASC;


-- ----------------------------------------------------------------------------
-- Query 10: Team Totals & Match Wins (Using Standardized Franchise Names)
-- ----------------------------------------------------------------------------
WITH team_matches AS (
    SELECT team1_standard AS team, id AS match_id, winner_standard FROM matches
    UNION ALL
    SELECT team2_standard AS team, id AS match_id, winner_standard FROM matches
),
team_runs AS (
    SELECT
        batting_team_standard AS team,
        SUM(total_runs) AS total_runs_scored
    FROM deliveries
    WHERE is_super_over = 0
    GROUP BY batting_team_standard
)
SELECT
    RANK() OVER (ORDER BY SUM(CASE WHEN tm.winner_standard = tm.team THEN 1 ELSE 0 END) DESC) AS win_rank,
    tm.team AS franchise_name,
    COUNT(DISTINCT tm.match_id) AS matches_played,
    SUM(CASE WHEN tm.winner_standard = tm.team THEN 1 ELSE 0 END) AS matches_won,
    tr.total_runs_scored
FROM team_matches tm
JOIN team_runs tr ON tm.team = tr.team
GROUP BY tm.team, tr.total_runs_scored
ORDER BY matches_won DESC;


-- ----------------------------------------------------------------------------
-- Query 11: Undefeated Batters (Zero Dismissals -> Batting Average is N/A)
-- Demonstrates safe division avoiding infinity or zero-division errors.
-- ----------------------------------------------------------------------------
SELECT
    player_name,
    innings,
    not_outs,
    dismissals,
    runs,
    balls_faced,
    CASE
        WHEN dismissals = 0 THEN 'N/A'
        ELSE CAST(ROUND(runs * 1.0 / dismissals, 2) AS CHAR)
    END AS batting_average
FROM batting_summary
WHERE dismissals = 0 AND runs > 0
ORDER BY runs DESC
LIMIT 10;
