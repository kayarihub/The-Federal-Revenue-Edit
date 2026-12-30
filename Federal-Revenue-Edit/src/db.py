from pathlib import Path
import sqlite3
import pandas as pd
SQL=Path(__file__).resolve().parents[1]/"sql"/"analytics.sql"

def query_views(awards, pipeline):
    """Execute the same analytical views for filtered dashboard data."""
    with sqlite3.connect(":memory:") as con:
        awards.to_sql("awards",con,index=False)
        pipeline.to_sql("pipeline",con,index=False)
        con.executescript(SQL.read_text())
        return {name:pd.read_sql_query(f"SELECT * FROM {name}",con) for name in
                ("agency_spending","competitor_share","pipeline_quarter","qualification_summary")}
