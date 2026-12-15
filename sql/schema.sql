-- ============================================================================
-- IPL Cricket Performance Dashboard - MySQL 8 Database Schema
-- Note: Main career & summary tables exclude super overs (is_super_over = 0).
-- ============================================================================

CREATE DATABASE IF NOT EXISTS ipl_analytics;
USE ipl_analytics;

DROP TABLE IF EXISTS bowling_season_summary;
DROP TABLE IF EXISTS batting_season_summary;
DROP TABLE IF EXISTS bowling_summary;
DROP TABLE IF EXISTS batting_summary;
DROP TABLE IF EXISTS bowling_innings;
DROP TABLE IF EXISTS batting_innings;
DROP TABLE IF EXISTS deliveries;
DROP TABLE IF EXISTS matches;
DROP TABLE IF EXISTS team_name_mapping;

CREATE TABLE team_name_mapping (
    raw_team_name           VARCHAR(100) PRIMARY KEY,
    standardized_team_name  VARCHAR(100) NOT NULL,
    was_renamed             VARCHAR(5)   NOT NULL
);

CREATE TABLE matches (
    id                      INT PRIMARY KEY,
    season                  VARCHAR(20)  NOT NULL,
    city                    VARCHAR(100) NOT NULL,
    date                    DATE         NOT NULL,
    match_type              VARCHAR(50)  NOT NULL,
    player_of_match         VARCHAR(100) NOT NULL,
    venue                   VARCHAR(200) NOT NULL,
    team1                   VARCHAR(100) NOT NULL,
    team2                   VARCHAR(100) NOT NULL,
    toss_winner             VARCHAR(100) NOT NULL,
    toss_decision           VARCHAR(20)  NOT NULL,
    winner                  VARCHAR(100) NOT NULL,
    result                  VARCHAR(30)  NOT NULL,
    result_margin           DOUBLE       NULL,
    target_runs             DOUBLE       NULL,
    target_overs            DOUBLE       NULL,
    super_over              VARCHAR(5)   NOT NULL,
    method                  VARCHAR(30)  NOT NULL,
    umpire1                 VARCHAR(100) NOT NULL,
    umpire2                 VARCHAR(100) NOT NULL,
    season_year             INT          NOT NULL,
    team1_standard          VARCHAR(100) NOT NULL,
    team2_standard          VARCHAR(100) NOT NULL,
    toss_winner_standard    VARCHAR(100) NOT NULL,
    winner_standard         VARCHAR(100) NOT NULL
);

CREATE TABLE deliveries (
    match_id                INT          NOT NULL,
    inning                  INT          NOT NULL,
    batting_team            VARCHAR(100) NOT NULL,
    bowling_team            VARCHAR(100) NOT NULL,
    over                    INT          NOT NULL,
    ball                    INT          NOT NULL,
    batter                  VARCHAR(100) NOT NULL,
    bowler                  VARCHAR(100) NOT NULL,
    non_striker             VARCHAR(100) NOT NULL,
    batter_runs             INT          NOT NULL,
    extra_runs              INT          NOT NULL,
    total_runs              INT          NOT NULL,
    extras_type             VARCHAR(30)  NOT NULL,
    is_wicket               INT          NOT NULL,
    player_dismissed        VARCHAR(100) NOT NULL,
    dismissal_kind          VARCHAR(50)  NOT NULL,
    fielder                 VARCHAR(100) NOT NULL,
    batting_team_standard   VARCHAR(100) NOT NULL,
    bowling_team_standard   VARCHAR(100) NOT NULL,
    season                  VARCHAR(20)  NOT NULL,
    season_year             INT          NOT NULL,
    date                    DATE         NOT NULL,
    is_invalid_ball         INT          NOT NULL,
    is_super_over           INT          NOT NULL,
    is_legal_ball           INT          NOT NULL,
    is_ball_faced           INT          NOT NULL,
    bowler_runs_conceded    INT          NOT NULL,
    is_bowler_wicket        INT          NOT NULL,
    is_batter_dismissal     INT          NOT NULL,
    FOREIGN KEY (match_id) REFERENCES matches(id)
);

CREATE TABLE batting_innings (
    match_id                INT          NOT NULL,
    inning                  INT          NOT NULL,
    season_year             INT          NOT NULL,
    match_date              DATE         NOT NULL,
    batting_team            VARCHAR(100) NOT NULL,
    player_name             VARCHAR(100) NOT NULL,
    runs                    INT          NOT NULL,
    balls_faced             INT          NOT NULL,
    fours                   INT          NOT NULL,
    sixes                   INT          NOT NULL,
    was_dismissed           INT          NOT NULL,
    dismissal_kind          VARCHAR(50)  NOT NULL,
    not_out                 INT          NOT NULL,
    PRIMARY KEY (match_id, inning, player_name)
);

CREATE TABLE bowling_innings (
    match_id                INT          NOT NULL,
    inning                  INT          NOT NULL,
    season_year             INT          NOT NULL,
    match_date              DATE         NOT NULL,
    bowling_team            VARCHAR(100) NOT NULL,
    player_name             VARCHAR(100) NOT NULL,
    legal_balls             INT          NOT NULL,
    runs_conceded           INT          NOT NULL,
    wickets                 INT          NOT NULL,
    wides                   INT          NOT NULL,
    noballs                 INT          NOT NULL,
    dot_balls               INT          NOT NULL,
    overs_decimal           DOUBLE       NOT NULL,
    overs_notation          VARCHAR(20)  NOT NULL,
    PRIMARY KEY (match_id, inning, player_name)
);

CREATE TABLE batting_summary (
    player_name             VARCHAR(100) PRIMARY KEY,
    matches                 INT          NOT NULL,
    innings                 INT          NOT NULL,
    not_outs                INT          NOT NULL,
    dismissals              INT          NOT NULL,
    runs                    INT          NOT NULL,
    balls_faced             INT          NOT NULL,
    highest_score           INT          NOT NULL,
    fours                   INT          NOT NULL,
    sixes                   INT          NOT NULL,
    fifties                 INT          NOT NULL,
    hundreds                INT          NOT NULL,
    highest_score_not_out   INT          NOT NULL,
    batting_average         DOUBLE       NULL,
    strike_rate             DOUBLE       NULL
);

CREATE TABLE bowling_summary (
    player_name             VARCHAR(100) PRIMARY KEY,
    matches                 INT          NOT NULL,
    innings                 INT          NOT NULL,
    legal_balls             INT          NOT NULL,
    runs_conceded           INT          NOT NULL,
    wickets                 INT          NOT NULL,
    dot_balls               INT          NOT NULL,
    four_wickets            INT          NOT NULL,
    five_wickets            INT          NOT NULL,
    overs                   DOUBLE       NOT NULL,
    overs_notation          VARCHAR(20)  NOT NULL,
    bowling_economy         DOUBLE       NULL,
    bowling_average         DOUBLE       NULL,
    bowling_strike_rate     DOUBLE       NULL
);

CREATE TABLE batting_season_summary (
    season_year             INT          NOT NULL,
    player_name             VARCHAR(100) NOT NULL,
    matches                 INT          NOT NULL,
    innings                 INT          NOT NULL,
    not_outs                INT          NOT NULL,
    dismissals              INT          NOT NULL,
    runs                    INT          NOT NULL,
    balls_faced             INT          NOT NULL,
    highest_score           INT          NOT NULL,
    fours                   INT          NOT NULL,
    sixes                   INT          NOT NULL,
    fifties                 INT          NOT NULL,
    hundreds                INT          NOT NULL,
    highest_score_not_out   INT          NOT NULL,
    batting_average         DOUBLE       NULL,
    strike_rate             DOUBLE       NULL,
    PRIMARY KEY (season_year, player_name)
);

CREATE TABLE bowling_season_summary (
    season_year             INT          NOT NULL,
    player_name             VARCHAR(100) NOT NULL,
    matches                 INT          NOT NULL,
    innings                 INT          NOT NULL,
    legal_balls             INT          NOT NULL,
    runs_conceded           INT          NOT NULL,
    wickets                 INT          NOT NULL,
    dot_balls               INT          NOT NULL,
    four_wickets            INT          NOT NULL,
    five_wickets            INT          NOT NULL,
    overs                   DOUBLE       NOT NULL,
    overs_notation          VARCHAR(20)  NOT NULL,
    bowling_economy         DOUBLE       NULL,
    bowling_average         DOUBLE       NULL,
    bowling_strike_rate     DOUBLE       NULL,
    PRIMARY KEY (season_year, player_name)
);
