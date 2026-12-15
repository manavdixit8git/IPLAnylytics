"""
Step 4: Run all SQL analysis queries from sql/analysis_queries.sql locally
against data/processed/ipl_analytics.db (SQLite) so you can inspect and
demonstrate the SQL results directly on Mac without installing MySQL.
"""

import re
import sqlite3
from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "data" / "processed" / "ipl_analytics.db"
SQL_FILE = PROJECT_ROOT / "sql" / "analysis_queries.sql"


def main():
    if not DB_PATH.exists():
        print("ERROR: Database not found. Run python/build_summaries.py first.")
        return

    sql_text = SQL_FILE.read_text(encoding="utf-8")
    # Split queries cleanly by semicolon
    raw_blocks = [block.strip() for block in sql_text.split(";") if block.strip()]

    conn = sqlite3.connect(DB_PATH)
    for idx, block in enumerate(raw_blocks, start=1):
        # Extract query title comment if present
        title_match = re.search(r"--\s*(Query\s+\d+:.*)", block)
        title = title_match.group(1).strip() if title_match else f"Query {idx}"

        # Strip comment lines for execution check
        sql_lines = [line for line in block.splitlines() if not line.strip().startswith("--")]
        query = "\n".join(sql_lines).strip()
        if not query:
            continue

        print("\n" + "=" * 75)
        print(title)
        print("=" * 75)
        df = pd.read_sql_query(query, conn)
        print(df.to_string(index=False))

    conn.close()


if __name__ == "__main__":
    main()
