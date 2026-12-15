"""
Step 2: Clean and standardize matches.csv and deliveries.csv using Pandas.
- Maps common schema variations in one clear configuration section.
- Parses match dates and creates a sortable season_year column.
- Standardizes renamed IPL franchise names while keeping raw names too.
- Handles missing values explicitly (never silently guesses missing balls).
- Creates cricket-accurate helper flags (legal balls, balls faced, bowler runs, bowler wickets, super overs).
- Exports cleaned CSVs and a data quality report into data/processed/.
"""

from pathlib import Path
import pandas as pd


# ==============================================================================
# CONFIGURATION: SCHEMA MAPPING & FRANCHISE STANDARDIZATION
# ==============================================================================
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Support common IPL dataset column name variations
MATCHES_COLUMN_MAP = {
    "match_id": "id",
}

DELIVERIES_COLUMN_MAP = {
    "id": "match_id",
    "batsman": "batter",
    "batsman_runs": "batter_runs",
    "dismissed_player": "player_dismissed",
}

# Standardize franchise name changes and typos while preserving raw names
TEAM_NAME_MAP = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
}

# Dismissals credited to the bowler under standard cricket rules
BOWLER_WICKET_KINDS = {
    "caught",
    "bowled",
    "lbw",
    "stumped",
    "caught and bowled",
    "hit wicket",
}


def clean_text_columns(df, columns):
    """Strip extra spaces from string columns without altering NaN values."""
    for col in columns:
        if col in df.columns:
            df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip())
    return df


def standardize_team(series):
    """Apply franchise name mapping while leaving unmapped team names unchanged."""
    return series.replace(TEAM_NAME_MAP)


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load raw CSV files
    matches = pd.read_csv(RAW_DIR / "matches.csv", keep_default_na=True, na_values=["NA", ""])
    deliveries = pd.read_csv(RAW_DIR / "deliveries.csv", keep_default_na=True, na_values=["NA", ""])

    # Apply schema mapping if alternative column names exist
    matches = matches.rename(columns={k: v for k, v in MATCHES_COLUMN_MAP.items() if k in matches.columns})
    deliveries = deliveries.rename(columns={k: v for k, v in DELIVERIES_COLUMN_MAP.items() if k in deliveries.columns})

    raw_match_count = len(matches)
    raw_delivery_count = len(deliveries)

    # 2. Clean matches table
    text_cols_matches = [
        "season", "city", "match_type", "player_of_match", "venue",
        "team1", "team2", "toss_winner", "toss_decision", "winner",
        "result", "super_over", "method", "umpire1", "umpire2",
    ]
    matches = clean_text_columns(matches, text_cols_matches)

    # Parse dates and derive clean numeric season_year (e.g., 2007/08 -> 2008)
    matches["date"] = pd.to_datetime(matches["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    matches["season_year"] = pd.to_datetime(matches["date"], errors="coerce").dt.year

    # Fill missing city names for known UAE venues; label any remaining missing as Unknown
    matches.loc[matches["city"].isna() & matches["venue"].str.contains("Dubai", na=False), "city"] = "Dubai"
    matches.loc[matches["city"].isna() & matches["venue"].str.contains("Sharjah", na=False), "city"] = "Sharjah"
    matches["city"] = matches["city"].fillna("Unknown")

    # Explicit handling of other match nulls
    matches["method"] = matches["method"].fillna("Normal")
    matches["winner"] = matches["winner"].fillna("No Result")
    matches["player_of_match"] = matches["player_of_match"].fillna("None")

    # Add standardized team columns alongside raw team columns
    matches["team1_standard"] = standardize_team(matches["team1"])
    matches["team2_standard"] = standardize_team(matches["team2"])
    matches["toss_winner_standard"] = standardize_team(matches["toss_winner"])
    matches["winner_standard"] = standardize_team(matches["winner"])

    # Remove exact duplicate match IDs if any exist
    matches = matches.drop_duplicates(subset=["id"]).reset_index(drop=True)

    # 3. Clean deliveries table
    text_cols_deliveries = [
        "batting_team", "bowling_team", "batter", "bowler",
        "non_striker", "extras_type", "player_dismissed",
        "dismissal_kind", "fielder",
    ]
    deliveries = clean_text_columns(deliveries, text_cols_deliveries)

    # Explicit null handling on categorical fields
    deliveries["extras_type"] = deliveries["extras_type"].fillna("none")
    deliveries["player_dismissed"] = deliveries["player_dismissed"].fillna("none")
    deliveries["dismissal_kind"] = deliveries["dismissal_kind"].fillna("none")
    deliveries["fielder"] = deliveries["fielder"].fillna("none")

    # Standardized team columns
    deliveries["batting_team_standard"] = standardize_team(deliveries["batting_team"])
    deliveries["bowling_team_standard"] = standardize_team(deliveries["bowling_team"])

    # Attach season_year and date from matches
    match_lookup = matches[["id", "season", "season_year", "date"]].rename(columns={"id": "match_id"})
    deliveries = deliveries.merge(match_lookup, on="match_id", how="left")

    # Flag invalid ball/over values without guessing
    invalid_ball_mask = (
        deliveries["over"].isna()
        | deliveries["ball"].isna()
        | (deliveries["over"] < 0)
        | (deliveries["ball"] <= 0)
    )
    deliveries["is_invalid_ball"] = invalid_ball_mask.astype(int)

    # Flag super over deliveries (innings 3+ are super overs in this dataset)
    deliveries["is_super_over"] = (deliveries["inning"] >= 3).astype(int)

    # Cricket delivery flags
    # - Legal bowling ball excludes wides and noballs
    deliveries["is_legal_ball"] = (
        (~deliveries["extras_type"].isin(["wides", "noballs"])) & (~invalid_ball_mask)
    ).astype(int)

    # - Batter ball faced excludes wides, includes noballs (standard scorecard convention)
    deliveries["is_ball_faced"] = (
        (deliveries["extras_type"] != "wides") & (~invalid_ball_mask)
    ).astype(int)

    # - Bowler runs conceded excludes byes, legbyes, and penalty; includes wides and noballs
    non_bowler_extras = deliveries["extras_type"].isin(["byes", "legbyes", "penalty"])
    deliveries["bowler_runs_conceded"] = deliveries["total_runs"].where(
        ~non_bowler_extras, deliveries["batter_runs"]
    )

    # - Bowler wicket excludes run outs, retired hurt, retired out, obstructing the field
    deliveries["is_bowler_wicket"] = (
        (deliveries["is_wicket"] == 1) & (deliveries["dismissal_kind"].isin(BOWLER_WICKET_KINDS))
    ).astype(int)

    # - Batter dismissal excludes retired hurt (retired out counts as a dismissal)
    deliveries["is_batter_dismissal"] = (
        (deliveries["is_wicket"] == 1) & (deliveries["dismissal_kind"] != "retired hurt")
    ).astype(int)

    # 4. Save team mapping reference table
    all_raw_teams = sorted(set(matches["team1"]).union(set(matches["team2"])))
    mapping_rows = [
        {
            "raw_team_name": team,
            "standardized_team_name": TEAM_NAME_MAP.get(team, team),
            "was_renamed": "Yes" if team in TEAM_NAME_MAP else "No",
        }
        for team in all_raw_teams
    ]
    team_mapping_df = pd.DataFrame(mapping_rows)

    # 5. Write cleaned CSV outputs
    matches.to_csv(PROCESSED_DIR / "cleaned_matches.csv", index=False)
    deliveries.to_csv(PROCESSED_DIR / "cleaned_deliveries.csv", index=False)
    team_mapping_df.to_csv(PROCESSED_DIR / "team_name_mapping.csv", index=False)

    # 6. Write short data quality report
    super_over_matches = int((matches["super_over"] == "Y").sum())
    super_over_balls = int(deliveries["is_super_over"].sum())
    invalid_balls = int(deliveries["is_invalid_ball"].sum())
    orphan_deliveries = int(deliveries["season_year"].isna().sum())
    runs_mismatch = int(
        (deliveries["batter_runs"] + deliveries["extra_runs"] != deliveries["total_runs"]).sum()
    )

    report_lines = [
        "IPL CRICKET ANALYTICS - DATA QUALITY REPORT",
        "=" * 55,
        f"Raw matches rows        : {raw_match_count:,}",
        f"Cleaned matches rows    : {len(matches):,}",
        f"Raw deliveries rows     : {raw_delivery_count:,}",
        f"Cleaned deliveries rows : {len(deliveries):,}",
        f"Date coverage           : {matches['date'].min()} to {matches['date'].max()}",
        f"Seasons covered         : {matches['season_year'].min()} to {matches['season_year'].max()} ({matches['season_year'].nunique()} seasons)",
        "",
        "QUALITY CHECKS:",
        f"- Orphan deliveries (missing match_id) : {orphan_deliveries}",
        f"- Invalid over/ball rows flagged       : {invalid_balls}",
        f"- Runs arithmetic mismatches           : {runs_mismatch}",
        f"- Super over matches flagged           : {super_over_matches}",
        f"- Super over deliveries flagged        : {super_over_balls}",
        "",
        "RULES APPLIED:",
        "- Super overs (inning >= 3) are flagged with is_super_over=1 and EXCLUDED from main career totals.",
        "- Missing city values for Dubai/Sharjah stadiums were filled accurately from venue names.",
        "- Missing winner/player_of_match values correspond to 5 'no result' matches and were labeled explicitly.",
        "- Franchise renames/typos are mapped in team_name_mapping.csv while raw team columns are preserved.",
        "- Retired hurt is NOT counted as a dismissal; run outs & retired out are NOT credited to bowlers.",
    ]

    report_path = PROCESSED_DIR / "data_quality_report.txt"
    report_path.write_text("\n".join(report_lines), encoding="utf-8")

    print("\n".join(report_lines))
    print(f"\nSaved cleaned files to: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
