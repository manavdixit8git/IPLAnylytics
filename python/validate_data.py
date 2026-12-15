"""
Step 5: Automated validation checks for cricket statistics and data integrity.
Run after build_summaries.py to verify that all rules and totals match.
"""

import math
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def run_validations():
    raw_matches = pd.read_csv(RAW_DIR / "matches.csv")
    raw_deliveries = pd.read_csv(RAW_DIR / "deliveries.csv")
    cleaned_matches = pd.read_csv(PROCESSED_DIR / "cleaned_matches.csv", dtype={"season": str})
    cleaned_deliveries = pd.read_csv(PROCESSED_DIR / "cleaned_deliveries.csv", dtype={"season": str}, low_memory=False)
    batting_summary = pd.read_csv(PROCESSED_DIR / "batting_summary.csv")
    bowling_summary = pd.read_csv(PROCESSED_DIR / "bowling_summary.csv")

    main_deliveries = cleaned_deliveries[
        (cleaned_deliveries["is_super_over"] == 0) & (cleaned_deliveries["is_invalid_ball"] == 0)
    ]

    checks = []

    # 1. Row counts preserved from raw to cleaned
    checks.append(("Match row count preserved", len(raw_matches) == len(cleaned_matches)))
    checks.append(("Delivery row count preserved", len(raw_deliveries) == len(cleaned_deliveries)))

    # 2. No orphan deliveries or invalid ball values
    checks.append(("Zero orphan deliveries", cleaned_deliveries["season_year"].isna().sum() == 0))
    checks.append(("Zero invalid ball rows", int(cleaned_deliveries["is_invalid_ball"].sum()) == 0))

    # 3. Batting totals reconcile with main deliveries (super overs excluded)
    checks.append((
        "Batting runs == main batter_runs",
        int(batting_summary["runs"].sum()) == int(main_deliveries["batter_runs"].sum()),
    ))
    checks.append((
        "Batting dismissals == main is_batter_dismissal",
        int(batting_summary["dismissals"].sum()) == int(main_deliveries["is_batter_dismissal"].sum()),
    ))
    checks.append((
        "Innings == Not-outs + Dismissals",
        int(batting_summary["innings"].sum())
        == int(batting_summary["not_outs"].sum() + batting_summary["dismissals"].sum()),
    ))
    checks.append((
        "Batting balls_faced == main is_ball_faced",
        int(batting_summary["balls_faced"].sum()) == int(main_deliveries["is_ball_faced"].sum()),
    ))

    # 4. Bowling totals reconcile with main deliveries (super overs excluded)
    checks.append((
        "Bowling legal_balls == main is_legal_ball",
        int(bowling_summary["legal_balls"].sum()) == int(main_deliveries["is_legal_ball"].sum()),
    ))
    checks.append((
        "Bowling wickets == main is_bowler_wicket",
        int(bowling_summary["wickets"].sum()) == int(main_deliveries["is_bowler_wicket"].sum()),
    ))
    checks.append((
        "Bowling runs_conceded == main bowler_runs_conceded",
        int(bowling_summary["runs_conceded"].sum()) == int(main_deliveries["bowler_runs_conceded"].sum()),
    ))

    # 5. Zero-dismissal batters never produce infinity
    zero_dis = batting_summary[batting_summary["dismissals"] == 0]
    has_inf = zero_dis["batting_average"].apply(lambda x: pd.notna(x) and math.isinf(x)).any()
    checks.append(("Zero-dismissal batting_average is NaN (no inf)", not has_inf))

    # 6. Five-player spot checks (2008-2024, main innings excluding super overs)
    kohli = batting_summary[batting_summary["player_name"] == "V Kohli"].iloc[0]
    bumrah = bowling_summary[bowling_summary["player_name"] == "JJ Bumrah"].iloc[0]
    checks.append(("Spot check: V Kohli runs == 8004", int(kohli["runs"]) == 8004))
    checks.append(("Spot check: JJ Bumrah wickets == 165", int(bumrah["wickets"]) == 165))

    print("VALIDATION TEST RESULTS")
    print("=" * 60)
    passed = 0
    for name, ok in checks:
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}")
        if ok:
            passed += 1

    print("=" * 60)
    print(f"Summary: {passed}/{len(checks)} checks passed.")
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    run_validations()
