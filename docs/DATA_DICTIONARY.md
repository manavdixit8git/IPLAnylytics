# Data Dictionary

## 1. Raw Input Files (`data/raw/`)

### `matches.csv` (1,095 rows)
| Column | Meaning | Notes |
| --- | --- | --- |
| `id` | Unique match identifier | Primary key; joins to `deliveries.match_id` |
| `season` | Raw IPL season label | Examples: `2007/08`, `2009/10`, `2020/21`, `2024` |
| `city` | Host city | Missing in 51 UAE matches (`Dubai` / `Sharjah` filled during cleaning) |
| `date` | Match date (`YYYY-MM-DD`) | Coverage: `2008-04-18` to `2024-05-26` |
| `match_type` | Stage of tournament | `League`, `Qualifier 1`, `Eliminator`, `Qualifier 2`, `Final`, etc. |
| `player_of_match` | Man of the match | `"None"` for 5 `no result` matches |
| `venue` | Stadium name | Raw stadium label |
| `team1`, `team2` | Competing teams (raw) | Preserved alongside standardized names |
| `winner` | Winning team (raw) | `"No Result"` for 5 abandoned matches |
| `super_over` | Whether match had a super over | `'Y'` (14 matches) or `'N'` (1,081 matches) |

### `deliveries.csv` (260,920 rows)
| Column | Meaning | Notes |
| --- | --- | --- |
| `match_id` | Foreign key to `matches.id` | Zero orphan records |
| `inning` | Innings number | `1`, `2` = main innings; `3`, `4`, `5`, `6` = super overs |
| `batter` | Striker facing the ball | Cleaned of whitespace |
| `bowler` | Bowler delivering the ball | Cleaned of whitespace |
| `non_striker` | Partner at the non-striker end | Can be dismissed via run out |
| `batsman_runs` | Runs scored off the bat | Renamed to `batter_runs` in cleaned files |
| `extra_runs` | Extra runs on the delivery | Wides, no-balls, byes, leg-byes, or penalty |
| `total_runs` | `batter_runs + extra_runs` | Verified zero arithmetic mismatches |
| `extras_type` | Type of extra | `none`, `wides`, `legbyes`, `noballs`, `byes`, `penalty` |
| `is_wicket` | `1` if a dismissal occurred, else `0` | Total 12,950 raw wickets (12,923 in main innings) |
| `player_dismissed` | Dismissed batter name | Can be `non_striker` (530 run-outs) |
| `dismissal_kind` | How dismissed | `caught`, `bowled`, `lbw`, `stumped`, `caught and bowled`, `hit wicket`, `run out`, `retired hurt`, `retired out`, `obstructing the field` |

---

## 2. Cleaned & Derived Fields (`data/processed/`)

| Field | Table(s) | Definition / Rule |
| --- | --- | --- |
| `season_year` | `cleaned_matches`, `cleaned_deliveries`, summaries | Integer calendar year (`2008` to `2024`) for clean sorting and filtering |
| `*_standard` | `cleaned_matches`, `cleaned_deliveries`, `team_name_mapping` | Standardized franchise names (`Delhi Daredevils` -> `Delhi Capitals`, `Kings XI Punjab` -> `Punjab Kings`, `Rising Pune Supergiants` -> `Rising Pune Supergiant`, `Royal Challengers Bangalore` -> `Royal Challengers Bengaluru`) |
| `is_super_over` | `cleaned_deliveries` | `1` if `inning >= 3`, else `0`. **Super overs (161 deliveries) are excluded from main career & season statistics.** |
| `is_invalid_ball` | `cleaned_deliveries` | `1` if `over < 0`, `ball <= 0`, or null; `0` otherwise (0 invalid rows found) |
| `is_legal_ball` | `cleaned_deliveries` | `1` if `extras_type` not in `('wides', 'noballs')`, else `0` |
| `is_ball_faced` | `cleaned_deliveries` | `1` if `extras_type != 'wides'`, else `0` (no-balls count as balls faced) |
| `bowler_runs_conceded` | `cleaned_deliveries` | `total_runs` excluding `byes`, `legbyes`, and `penalty` extras; includes `wides` and `noballs` |
| `is_bowler_wicket` | `cleaned_deliveries` | `1` if `is_wicket == 1` and `dismissal_kind` is in `{'caught', 'bowled', 'lbw', 'stumped', 'caught and bowled', 'hit wicket'}` |
| `is_batter_dismissal` | `cleaned_deliveries` | `1` if `is_wicket == 1` and `dismissal_kind != 'retired hurt'` (`retired out` counts as a dismissal) |

---

## 3. Cricket Metric Formulas

| Metric | Formula | Edge-Case Rule |
| --- | --- | --- |
| **Innings (Batting)** | Count of `(match_id, inning)` where batter faced a delivery or was dismissed | Non-strikers who never faced a ball and were not dismissed do not count |
| **Not Outs** | `innings - dismissals` | Includes `retired hurt` innings |
| **Batting Average** | `runs / dismissals` | Displays `N/A` (SQL `NULL`) when `dismissals == 0` |
| **Batting Strike Rate** | `(runs / balls_faced) * 100` | Excludes wides; includes no-balls; `N/A` if `balls_faced == 0` |
| **Overs (Bowling)** | `legal_balls / 6` (decimal) and `floor(legal_balls/6) . (legal_balls%6)` (notation) | Example: 25 legal balls = `4.1` overs in cricket notation, `4.17` in decimal |
| **Bowling Economy** | `runs_conceded / (legal_balls / 6.0)` | Uses decimal overs (`legal_balls / 6.0`) |
| **Bowling Average** | `runs_conceded / wickets` | Displays `N/A` when `wickets == 0` |
| **Bowling Strike Rate** | `legal_balls / wickets` | Displays `N/A` when `wickets == 0` |
