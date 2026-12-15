# Power BI Desktop Setup Guide (Click-by-Click)

> Note for Mac users: Power BI Desktop is a Windows application. You can use the ready-to-present browser dashboard in `dashboard/index.html` directly on your Mac, and use this guide whenever building or presenting the `.pbix` file on Power BI Desktop (Windows or VM).

---

## Step 1: Import Data into Power BI Desktop

### Option A (Simplest): Import Processed CSVs
1. Open **Power BI Desktop**.
2. Click **Get Data** > **Text/CSV**.
3. Import these four files from `data/processed/`:
   - `cleaned_matches.csv` (rename query to `Matches`)
   - `batting_innings.csv` (rename query to `BattingInnings`)
   - `bowling_innings.csv` (rename query to `BowlingInnings`)
   - `team_name_mapping.csv` (rename query to `TeamMapping`)
4. In **Transform Data** (Power Query), verify:
   - `season_year`, `runs`, `balls_faced`, `fours`, `sixes`, `was_dismissed`, `not_out`, `legal_balls`, `runs_conceded`, `wickets` are **Whole Number**.
   - `match_date` / `date` is **Date**.
5. Click **Close & Apply**.

### Option B (MySQL 8 Connection)
1. Load the CSVs into MySQL 8 using `sql/schema.sql`.
2. In Power BI Desktop, click **Get Data** > **Database** > **MySQL database**.
3. Server: `localhost`, Database: `ipl_analytics`.
4. Select `matches`, `batting_innings`, `bowling_innings`, `team_name_mapping` and click **Load**.

---

## Step 2: Create Relationships (Model View)
1. Go to **Model View** on the left sidebar.
2. Connect:
   - `Matches[id]` (1) -> `BattingInnings[match_id]` (*)
   - `Matches[id]` (1) -> `BowlingInnings[match_id]` (*)
3. Keep filter direction **Single** (`Matches` filters `BattingInnings` and `BowlingInnings`).

---

## Step 3: Add Cricket DAX Measures
Create a blank measure table (`Home` > `Enter Data` > name it `CricketMeasures`) and add these measures so averages and strike rates recalculate dynamically when filtered by Season or Player:

```dax
Total Matches = DISTINCTCOUNT(Matches[id])
Total Seasons = DISTINCTCOUNT(Matches[season_year])

Bat Innings = COUNTROWS(BattingInnings)
Bat Not Outs = SUM(BattingInnings[not_out])
Bat Dismissals = SUM(BattingInnings[was_dismissed])
Bat Runs = SUM(BattingInnings[runs])
Bat Balls Faced = SUM(BattingInnings[balls_faced])
Bat 4s = SUM(BattingInnings[fours])
Bat 6s = SUM(BattingInnings[sixes])
Bat Highest Score = MAX(BattingInnings[runs])

Batting Average =
DIVIDE([Bat Runs], [Bat Dismissals], BLANK())

Batting Strike Rate =
DIVIDE([Bat Runs] * 100, [Bat Balls Faced], BLANK())

Bowl Wickets = SUM(BowlingInnings[wickets])
Bowl Legal Balls = SUM(BowlingInnings[legal_balls])
Bowl Runs Conceded = SUM(BowlingInnings[runs_conceded])

Bowl Overs =
DIVIDE([Bowl Legal Balls], 6, 0)

Bowling Economy =
DIVIDE([Bowl Runs Conceded], [Bowl Overs], BLANK())

Bowling Average =
DIVIDE([Bowl Runs Conceded], [Bowl Wickets], BLANK())

Bowling Strike Rate =
DIVIDE([Bowl Legal Balls], [Bowl Wickets], BLANK())
```

---

## Step 4: Apply the Clean Student Theme
1. Go to **View** tab > **Themes** dropdown > **Browse for themes**.
2. Select `powerbi/ipl_student_theme.json`.
   - Background: `#F4F6F9` (very light grey)
   - Cards: `#FFFFFF` with `1px` `#D9E0E8` border, zero drop shadows
   - Headings: `#1B365D` (dark navy), Accent: `#2B6CB0` (subtle blue), Font: `Segoe UI`

---

## Step 5: Build the 3 Report Pages

### Shared Filter Slicers (Place at Top of Each Page)
- **Season Slicer**: Dropdown using `Matches[season_year]`
- **Player Slicer**: Dropdown using `BattingInnings[player_name]` (on Page 2) / `BowlingInnings[player_name]` (on Page 3)
- Sync slicers across pages (`View` > `Sync slicers`) if desired.

### Page 1: Overview
- **4 Rectangular KPI Cards**: `Total Matches`, `Total Seasons`, `Bat Runs`, `Bowl Wickets`
- **2 Highlight Cards**: Top Run Scorer (Card sorted Top 1 by `Bat Runs`), Top Wicket Taker (Card sorted Top 1 by `Bowl Wickets`)
- **Line Chart**: X-axis = `Matches[season_year]`, Y-axis = `Bat Runs`
- **Clustered Bar Chart**: Y-axis = `Matches[winner_standard]` (exclude `"No Result"`), X-axis = `Count of id` (Top 10)
- **Table**: `Matches[season_year]`, `Total Matches`, `Bat Runs`, `Bowl Wickets`, `Bat 4s`, `Bat 6s`

### Page 2: Batting Performance
- **5 Rectangular KPI Cards**: `Bat Runs`, `Bat Innings`, `Batting Average`, `Batting Strike Rate`, `Bat Highest Score`
- **Clustered Bar Chart**: Top 10 `BattingInnings[player_name]` by `Bat Runs`
- **Line Chart**: X-axis = `Matches[season_year]`, Y-axis = `Bat Runs`
- **Table**: `player_name`, `Bat Innings`, `Bat Not Outs`, `Bat Runs`, `Bat Highest Score`, `Batting Average`, `Batting Strike Rate`, `Bat 4s`, `Bat 6s`

### Page 3: Bowling Performance
- **5 Rectangular KPI Cards**: `Bowl Wickets`, `Bowl Overs`, `Bowling Economy`, `Bowling Average`, `Bowling Strike Rate`
- **Clustered Bar Chart**: Top 10 `BowlingInnings[player_name]` by `Bowl Wickets`
- **Line Chart**: X-axis = `Matches[season_year]`, Y-axis = `Bowl Wickets`
- **Table**: `player_name`, `Bowl Overs`, `Bowl Runs Conceded`, `Bowl Wickets`, `Bowling Economy`, `Bowling Average`, `Bowling Strike Rate`
