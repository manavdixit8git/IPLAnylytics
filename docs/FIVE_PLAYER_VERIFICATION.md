# Five-Player Verification Plan

This verification table compares our dataset's calculated IPL statistics against official IPL records.

- **Dataset Coverage:** `2008-04-18` to `2024-05-26` (IPL seasons `2008` through `2024`, 1,095 matches)
- **Scoring Scope:** Main match innings (`inning` 1 and 2) only; **super overs excluded**
- **Official Reference Page:** [https://www.ipl.com/records/ipl](https://www.ipl.com/records/ipl) (or [https://www.iplt20.com/stats/all-time](https://www.iplt20.com/stats/all-time))
- **Generated Dataset Extract:** `data/processed/five_player_verification.csv`

> **Important Presentation Note:** Do not claim an exact match if the official records page includes seasons after `2024` (such as IPL 2025 or later) or applies different super-over / innings conventions. Always record the exact date you checked the official page.

---

## Verification Table (Pre-filled with Dataset Calculations)

| Player | Metric Verified | Dataset Coverage | Calculated Value (Dataset) | Official Source Value | Difference | Date Checked | Official Source URL | Notes / Reason for Difference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **V Kohli** (Virat Kohli) | Batting Runs / Inns / Avg / SR | 2008–2024 (excl. SO) | **8,004** runs (244 inns, 37 NO, Avg 38.67, SR 131.97) | _Fill when checked_ | _Fill_ | _YYYY-MM-DD_ | https://www.ipl.com/records/ipl | Check if official table includes seasons after 2024 |
| **RG Sharma** (Rohit Sharma) | Batting Runs / Inns / Avg / SR | 2008–2024 (excl. SO) | **6,628** runs (252 inns, 29 NO, Avg 29.72, SR 131.14) | _Fill when checked_ | _Fill_ | _YYYY-MM-DD_ | https://www.ipl.com/records/ipl | Check if official table includes seasons after 2024 |
| **MS Dhoni** | Batting Runs / Inns / Avg / SR | 2008–2024 (excl. SO) | **5,243** runs (228 inns, 94 NO, Avg 39.13, SR 137.54) | _Fill when checked_ | _Fill_ | _YYYY-MM-DD_ | https://www.ipl.com/records/ipl | Check if official table includes seasons after 2024 |
| **DA Warner** (David Warner) | Batting Runs / Inns / Avg / SR | 2009–2024 (excl. SO) | **6,565** runs (184 inns, 22 NO, Avg 40.52, SR 139.77) | _Fill when checked_ | _Fill_ | _YYYY-MM-DD_ | https://www.ipl.com/records/ipl | Note 2018 absence; check post-2024 seasons |
| **JJ Bumrah** (Jasprit Bumrah) | Bowling Wickets / Overs / Econ | 2013–2024 (excl. SO) | **165** wickets (508.5 overs, Econ 7.30, Avg 22.52, SR 18.50) | _Fill when checked_ | _Fill_ | _YYYY-MM-DD_ | https://www.ipl.com/records/ipl | Excludes super overs and run-outs; check post-2024 seasons |

---

## How to Update This Table Before Your Presentation
1. Open [https://www.ipl.com/records/ipl](https://www.ipl.com/records/ipl) in your browser.
2. Check each player's career runs (or wickets for Jasprit Bumrah).
3. Enter the **Official Source Value**, **Date Checked**, and **Difference** (`Official - Dataset`).
4. If the difference equals the runs/wickets scored in seasons after 2024, state clearly: *"Our CSV dataset covers IPL 2008–2024; the official website includes newer seasons."*
