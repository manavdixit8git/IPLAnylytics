# IPL / Cricket Player Performance Dashboard — Project Report

## 1. Problem Statement
Raw ball-by-ball cricket datasets contain raw delivery events rather than ready-to-use player statistics. Calculating cricket metrics naively (such as dividing runs by innings instead of dismissals, counting wides as legal balls, or crediting run-outs to bowlers) produces inaccurate statistics. Additionally, franchise renames (e.g., *Delhi Daredevils* to *Delhi Capitals*) and super-over deliveries can distort historical totals if not handled explicitly.

## 2. Objectives
- Inspect and clean raw IPL match and ball-by-ball datasets (`matches.csv` and `deliveries.csv`) using beginner-friendly Python and Pandas.
- Implement accurate cricket scoring rules for batting average, strike rate, legal balls, overs, bowling economy, bowling average, bowling strike rate, and not-outs.
- Rank players and franchises transparently using SQL window functions (`RANK()` and `DENSE_RANK()`).
- Present the insights in a clean, simple, 3-page dashboard (**Overview**, **Batting Performance**, **Bowling Performance**) with Season and Player filters.
- Validate results programmatically and provide a 5-player verification template against official IPL records.

## 3. Workflow
```text
Raw IPL CSVs (matches.csv + deliveries.csv)
   │
   ▼  python/inspect_data.py
Schema, Null, Duplicate & Date-Range Inspection
   │
   ▼  python/clean_data.py
Cleaned CSVs + Franchise Mapping + Cricket Delivery Flags + Data Quality Report
   │
   ▼  python/build_summaries.py
Batting & Bowling Innings/Career/Season CSVs + Local SQLite DB + Dashboard Data
   │
   ├──▶ sql/analysis_queries.sql (11 SQL queries + RANK() vs DENSE_RANK())
   ├──▶ python/validate_data.py (14 automated integrity checks)
   └──▶ dashboard/index.html & powerbi/ (3-Page Interactive Dashboard)
```

## 4. Tools Used
- **Python 3 & Pandas:** Data inspection, cleaning, standardization, and summary generation.
- **SQL (MySQL 8 schema & SQLite local execution):** Relational tables, aggregations, and `RANK()` / `DENSE_RANK()` leaderboard queries.
- **HTML, CSS, Vanilla JavaScript + Power BI Desktop Guide:** Clean 3-page interactive dashboard (white/light-grey background, dark navy headings, subtle blue accent, Segoe UI font).

## 5. Key Results (IPL Seasons 2008–2024, Super Overs Excluded)
- **Dataset Scope:** `1,095` matches and `260,920` deliveries across `17` seasons (`2008-04-18` to `2024-05-26`).
- **Tournament Totals (Main Innings):** `347,470` total runs, `12,923` wickets (`29,827` fours and `13,036` sixes).
- **Super Overs Handled:** `14` matches (`161` deliveries in innings `3–6`) were flagged (`is_super_over = 1`) and excluded from main career statistics.
- **Top Run Scorers:** `V Kohli` (`8,004` runs, Avg `38.67`, SR `131.97`), followed by `S Dhawan` (`6,769`), `RG Sharma` (`6,628`), and `DA Warner` (`6,565`).
- **Top Wicket Takers:** `YS Chahal` (`205` wickets, Econ `7.84`), `PP Chawla` (`192`), `DJ Bravo` (`183`), `B Kumar` (`181`), and `SP Narine` & `R Ashwin` tied at `180` wickets (demonstrating `RANK()` assigning `5, 5, 7` vs `DENSE_RANK()` assigning `5, 5, 6`).
- **Top Franchises by Wins:** `Mumbai Indians` (`144` wins), `Chennai Super Kings` (`138`), and `Kolkata Knight Riders` (`131`).

## 6. Limitations
- **Season Cutoff:** Dataset ends at the `2024` IPL final (`2024-05-26`); later seasons are not included.
- **Player Name Variations:** Abbreviated player names from Cricsheet/Kaggle (e.g., `V Kohli`, `RG Sharma`) are preserved as recorded; two distinct players sharing initials are not merged without verification.
- **Boundary Detection:** Fours and sixes are counted from `batter_runs == 4` or `6`, which is standard in ball-by-ball CSVs (boundary flags are not explicitly stored in the raw schema).

## 7. Future Scope
- Append 2025+ match and delivery CSVs using the same pipeline.
- Add phase-wise splits (Powerplay overs 1–6, Middle overs 7–15, Death overs 16–20).
- Add venue-level and head-to-head team filters.

## 8. Viva / Presentation Talking Points
1. **Why do not-outs affect batting average?**
   Batting average measures runs per *completed* dismissal (`runs / dismissals`), not runs per innings. Counting not-outs in the denominator would unfairly penalize finishers like `MS Dhoni` (`94` not-outs in `228` innings). If a batter has `0` dismissals, average is shown as `N/A` instead of infinity.
2. **Why do wides and no-balls affect legal balls differently?**
   - **Batting balls faced:** Excludes wides (a batter cannot legally score off a wide delivery without hitting it), but **includes no-balls** per official cricket scorecard rules.
   - **Bowling legal balls:** Excludes **both wides and no-balls**, because the bowler must re-bowl them to complete a 6-ball over (`overs = legal_balls / 6`).
   - **Bowler runs conceded:** Includes wides and no-balls, and excludes byes, leg-byes, and penalty runs.
3. **How does SQL handle tied ranks (`RANK()` vs `DENSE_RANK()`)?**
   When `SP Narine` and `R Ashwin` tie at `180` wickets (5th place), both receive rank `5`. `RANK()` assigns the next bowler (`A Mishra`, `174` wickets) rank `7` (leaving a gap for rank `6`), while `DENSE_RANK()` assigns rank `6` (no gap).
