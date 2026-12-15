"""
Step 3: Build cricket-accurate batting and bowling summaries from cleaned data.
- Excludes super overs (is_super_over == 1) and invalid ball records from main career stats.
- Saves summary CSVs in data/processed/.
- Loads all tables into a local SQLite database (data/processed/ipl_analytics.db)
  so SQL queries can be executed locally on Mac without extra database setup.
- Exports compact aggregated JSON data to dashboard/data.js for the 3-page dashboard.
"""

import json
import sqlite3
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"


def format_overs_notation(legal_balls):
    """Convert legal balls to standard cricket overs notation (e.g., 25 balls -> '4.1')."""
    balls = int(legal_balls)
    return f"{balls // 6}.{balls % 6}"


def build_batting_innings(deliveries):
    """Aggregate ball-by-ball rows to one row per batter per match inning."""
    # 1. Runs, balls faced, and boundaries where player appeared as striker
    striker_df = (
        deliveries.groupby(["match_id", "inning", "batter"], as_index=False)
        .agg(
            season_year=("season_year", "first"),
            match_date=("date", "first"),
            batting_team=("batting_team_standard", "first"),
            runs=("batter_runs", "sum"),
            balls_faced=("is_ball_faced", "sum"),
            fours=("batter_runs", lambda s: int((s == 4).sum())),
            sixes=("batter_runs", lambda s: int((s == 6).sum())),
        )
        .rename(columns={"batter": "player_name"})
    )

    # 2. Dismissals credited against the batter (includes non-striker run outs, excludes retired hurt)
    dismissals_df = deliveries[deliveries["is_batter_dismissal"] == 1][
        ["match_id", "inning", "player_dismissed", "dismissal_kind", "season_year", "date", "batting_team_standard"]
    ].copy()
    dismissals_df = dismissals_df.rename(
        columns={
            "player_dismissed": "player_name",
            "date": "match_date",
            "batting_team_standard": "batting_team",
        }
    )
    dismissals_df = dismissals_df.groupby(["match_id", "inning", "player_name"], as_index=False).agg(
        was_dismissed=("dismissal_kind", lambda _: 1),
        dismissal_kind=("dismissal_kind", "first"),
        dis_season=("season_year", "first"),
        dis_date=("match_date", "first"),
        dis_team=("batting_team", "first"),
    )

    # 3. Outer join so non-strikers dismissed without facing a ball still count as an innings
    innings = striker_df.merge(dismissals_df, on=["match_id", "inning", "player_name"], how="outer")
    innings["season_year"] = innings["season_year"].fillna(innings["dis_season"]).astype(int)
    innings["match_date"] = innings["match_date"].fillna(innings["dis_date"])
    innings["batting_team"] = innings["batting_team"].fillna(innings["dis_team"])
    innings = innings.drop(columns=["dis_season", "dis_date", "dis_team"])

    for col in ["runs", "balls_faced", "fours", "sixes", "was_dismissed"]:
        innings[col] = innings[col].fillna(0).astype(int)

    innings["dismissal_kind"] = innings["dismissal_kind"].fillna("not out")
    innings["not_out"] = 1 - innings["was_dismissed"]
    return innings.sort_values(["season_year", "match_id", "inning", "runs"], ascending=[True, True, True, False])


def build_bowling_innings(deliveries):
    """Aggregate ball-by-ball rows to one row per bowler per match inning."""
    bowling = (
        deliveries.groupby(["match_id", "inning", "bowler"], as_index=False)
        .agg(
            season_year=("season_year", "first"),
            match_date=("date", "first"),
            bowling_team=("bowling_team_standard", "first"),
            legal_balls=("is_legal_ball", "sum"),
            runs_conceded=("bowler_runs_conceded", "sum"),
            wickets=("is_bowler_wicket", "sum"),
            wides=("extras_type", lambda s: int((s == "wides").sum())),
            noballs=("extras_type", lambda s: int((s == "noballs").sum())),
            dot_balls=("total_runs", lambda s: int((s == 0).sum())),
        )
        .rename(columns={"bowler": "player_name"})
    )
    bowling["overs_decimal"] = (bowling["legal_balls"] / 6.0).round(2)
    bowling["overs_notation"] = bowling["legal_balls"].apply(format_overs_notation)
    return bowling.sort_values(["season_year", "match_id", "inning", "wickets"], ascending=[True, True, True, False])


def add_batting_rates(df):
    """Compute batting average and strike rate safely (NaN if denominator is 0)."""
    nan = float("nan")
    df["batting_average"] = (df["runs"] / df["dismissals"].replace(0, nan)).round(2)
    df["strike_rate"] = ((df["runs"] * 100.0) / df["balls_faced"].replace(0, nan)).round(2)
    return df


def add_bowling_rates(df):
    """Compute bowling overs, economy, average, and strike rate safely."""
    nan = float("nan")
    df["overs"] = (df["legal_balls"] / 6.0).round(2)
    df["overs_notation"] = df["legal_balls"].apply(format_overs_notation)
    df["bowling_economy"] = (df["runs_conceded"] / (df["legal_balls"].replace(0, nan) / 6.0)).round(2)
    df["bowling_average"] = (df["runs_conceded"] / df["wickets"].replace(0, nan)).round(2)
    df["bowling_strike_rate"] = (df["legal_balls"] / df["wickets"].replace(0, nan)).round(2)
    return df


def summarize_batting(batting_innings, group_cols):
    """Aggregate batting innings into career or season summaries."""
    summary = batting_innings.groupby(group_cols, as_index=False).agg(
        matches=("match_id", "nunique"),
        innings=("match_id", "count"),
        not_outs=("not_out", "sum"),
        dismissals=("was_dismissed", "sum"),
        runs=("runs", "sum"),
        balls_faced=("balls_faced", "sum"),
        highest_score=("runs", "max"),
        fours=("fours", "sum"),
        sixes=("sixes", "sum"),
        fifties=("runs", lambda s: int(((s >= 50) & (s < 100)).sum())),
        hundreds=("runs", lambda s: int((s >= 100).sum())),
    )
    # Check whether the player's highest score was achieved while not out
    max_rows = batting_innings.sort_values(["runs", "not_out"], ascending=[False, False]).drop_duplicates(
        subset=group_cols
    )
    max_lookup = max_rows[group_cols + ["not_out"]].rename(columns={"not_out": "highest_score_not_out"})
    summary = summary.merge(max_lookup, on=group_cols, how="left")
    return add_batting_rates(summary)


def summarize_bowling(bowling_innings, group_cols):
    """Aggregate bowling innings into career or season summaries."""
    summary = bowling_innings.groupby(group_cols, as_index=False).agg(
        matches=("match_id", "nunique"),
        innings=("match_id", "count"),
        legal_balls=("legal_balls", "sum"),
        runs_conceded=("runs_conceded", "sum"),
        wickets=("wickets", "sum"),
        dot_balls=("dot_balls", "sum"),
        four_wickets=("wickets", lambda s: int((s == 4).sum())),
        five_wickets=("wickets", lambda s: int((s >= 5).sum())),
    )
    return add_bowling_rates(summary)


def export_dashboard_data(matches, main_deliveries, bat_season, bowl_season):
    """Export compact JSON payload to dashboard/data.js for offline browser use."""
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)

    # Season-level overview totals
    match_season = matches.groupby("season_year", as_index=False).agg(
        matches=("id", "count"),
        teams=("team1_standard", lambda s: len(set(s).union(set(matches.loc[s.index, "team2_standard"])))),
    )
    del_season = main_deliveries.groupby("season_year", as_index=False).agg(
        total_runs=("total_runs", "sum"),
        total_wickets=("is_wicket", "sum"),
        bowler_wickets=("is_bowler_wicket", "sum"),
        fours=("batter_runs", lambda s: int((s == 4).sum())),
        sixes=("batter_runs", lambda s: int((s == 6).sum())),
    )
    season_overview = match_season.merge(del_season, on="season_year", how="left").sort_values("season_year")

    # Team season runs & wins
    team_wins = (
        matches[matches["winner_standard"] != "No Result"]
        .groupby(["season_year", "winner_standard"], as_index=False)
        .agg(wins=("id", "count"))
        .rename(columns={"winner_standard": "team"})
    )
    team_runs = main_deliveries.groupby(["season_year", "batting_team_standard"], as_index=False).agg(
        runs_scored=("total_runs", "sum"),
        matches_played=("match_id", "nunique"),
    ).rename(columns={"batting_team_standard": "team"})
    team_season = team_runs.merge(team_wins, on=["season_year", "team"], how="left")
    team_season["wins"] = team_season["wins"].fillna(0).astype(int)

    # Keep dashboard JSON compact and clean (convert NaN to None -> null in JSON)
    bat_cols = [
        "season_year", "player_name", "matches", "innings", "not_outs", "dismissals",
        "runs", "balls_faced", "highest_score", "highest_score_not_out",
        "fours", "sixes", "fifties", "hundreds",
    ]
    bowl_cols = [
        "season_year", "player_name", "matches", "innings", "legal_balls",
        "runs_conceded", "wickets", "dot_balls", "four_wickets", "five_wickets",
    ]

    payload = {
        "meta": {
            "date_min": str(matches["date"].min()),
            "date_max": str(matches["date"].max()),
            "total_matches": int(len(matches)),
            "total_seasons": int(matches["season_year"].nunique()),
            "super_over_matches": int((matches["super_over"] == "Y").sum()),
            "super_over_note": "Super over deliveries (innings 3+) are excluded from main career & season statistics.",
        },
        "season_overview": json.loads(season_overview.to_json(orient="records")),
        "team_season": json.loads(team_season.to_json(orient="records")),
        "batting_season": json.loads(bat_season[bat_cols].to_json(orient="records")),
        "bowling_season": json.loads(bowl_season[bowl_cols].to_json(orient="records")),
    }

    js_text = "window.IPL_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n"
    (DASHBOARD_DIR / "data.js").write_text(js_text, encoding="utf-8")


def main():
    matches = pd.read_csv(PROCESSED_DIR / "cleaned_matches.csv", dtype={"season": str})
    deliveries = pd.read_csv(PROCESSED_DIR / "cleaned_deliveries.csv", dtype={"season": str}, low_memory=False)
    team_mapping = pd.read_csv(PROCESSED_DIR / "team_name_mapping.csv")

    # Exclude super overs and invalid ball records from main career statistics
    main_deliveries = deliveries[(deliveries["is_super_over"] == 0) & (deliveries["is_invalid_ball"] == 0)].copy()

    # Build innings-level tables
    batting_innings = build_batting_innings(main_deliveries)
    bowling_innings = build_bowling_innings(main_deliveries)

    # Build career summaries
    batting_summary = summarize_batting(batting_innings, ["player_name"]).sort_values(
        ["runs", "batting_average"], ascending=[False, False]
    )
    bowling_summary = summarize_bowling(bowling_innings, ["player_name"]).sort_values(
        ["wickets", "bowling_economy"], ascending=[False, True]
    )

    # Build season-by-season player summaries
    batting_season_summary = summarize_batting(batting_innings, ["season_year", "player_name"]).sort_values(
        ["season_year", "runs"], ascending=[True, False]
    )
    bowling_season_summary = summarize_bowling(bowling_innings, ["season_year", "player_name"]).sort_values(
        ["season_year", "wickets", "bowling_economy"], ascending=[True, False, True]
    )

    # Five-player verification extract
    target_players = ["V Kohli", "RG Sharma", "MS Dhoni", "DA Warner", "JJ Bumrah"]
    bat_check = batting_summary[batting_summary["player_name"].isin(target_players)][
        ["player_name", "innings", "not_outs", "dismissals", "runs", "balls_faced", "batting_average", "strike_rate", "fours", "sixes", "highest_score"]
    ]
    bowl_check = bowling_summary[bowling_summary["player_name"].isin(target_players)][
        ["player_name", "innings", "overs_notation", "runs_conceded", "wickets", "bowling_economy", "bowling_average", "bowling_strike_rate"]
    ]
    five_player_df = bat_check.merge(bowl_check, on="player_name", how="outer", suffixes=("_bat", "_bowl"))

    # Save CSVs
    batting_innings.to_csv(PROCESSED_DIR / "batting_innings.csv", index=False)
    bowling_innings.to_csv(PROCESSED_DIR / "bowling_innings.csv", index=False)
    batting_summary.to_csv(PROCESSED_DIR / "batting_summary.csv", index=False)
    bowling_summary.to_csv(PROCESSED_DIR / "bowling_summary.csv", index=False)
    batting_season_summary.to_csv(PROCESSED_DIR / "batting_season_summary.csv", index=False)
    bowling_season_summary.to_csv(PROCESSED_DIR / "bowling_season_summary.csv", index=False)
    five_player_df.to_csv(PROCESSED_DIR / "five_player_verification.csv", index=False)

    # Save SQLite database for local SQL execution
    db_path = PROCESSED_DIR / "ipl_analytics.db"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)
    matches.to_sql("matches", conn, index=False)
    deliveries.to_sql("deliveries", conn, index=False)
    batting_innings.to_sql("batting_innings", conn, index=False)
    bowling_innings.to_sql("bowling_innings", conn, index=False)
    batting_summary.to_sql("batting_summary", conn, index=False)
    bowling_summary.to_sql("bowling_summary", conn, index=False)
    batting_season_summary.to_sql("batting_season_summary", conn, index=False)
    bowling_season_summary.to_sql("bowling_season_summary", conn, index=False)
    team_mapping.to_sql("team_name_mapping", conn, index=False)
    conn.close()

    # Export dashboard data
    export_dashboard_data(matches, main_deliveries, batting_season_summary, bowling_season_summary)

    print("Summary files built successfully:")
    print(f"  - batting_innings.csv        : {len(batting_innings):,} rows")
    print(f"  - bowling_innings.csv        : {len(bowling_innings):,} rows")
    print(f"  - batting_summary.csv        : {len(batting_summary):,} players")
    print(f"  - bowling_summary.csv        : {len(bowling_summary):,} players")
    print(f"  - batting_season_summary.csv : {len(batting_season_summary):,} rows")
    print(f"  - bowling_season_summary.csv : {len(bowling_season_summary):,} rows")
    print(f"  - ipl_analytics.db           : SQLite database ready")
    print(f"  - dashboard/data.js          : Dashboard data exported")


if __name__ == "__main__":
    main()
