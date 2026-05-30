"""
02_build_database.py
====================
WHAT THIS FILE DOES:
  Loads all 4 cleaned CSVs into a SQLite database.
  Creates 5 tables:
    - job_postings   → every job posting with title, company, location, description
    - job_skills     → extracted skill tags per posting (one row per skill)
    - lfs            → StatsCan labour force survey by sector
    - wages          → Ontario Ministry of Labour wage data by occupation
    - grads          → College graduation and employment rates by program

RUN: python src/02_build_database.py
"""

import pandas as pd
import sqlite3
import os

os.makedirs('data', exist_ok=True)
DB   = 'data/labour_market.db'
conn = sqlite3.connect(DB)
print("📦 Building SQLite database...\n")

# ── TABLE 1: job_postings ────────────────────────────────────────────────────
df_jobs = pd.read_csv('data/processed/job_postings_clean.csv')
df_jobs['posting_id'] = range(1, len(df_jobs) + 1)
df_jobs.to_sql('job_postings', conn, if_exists='replace', index=False)
print(f"✅ job_postings    → {len(df_jobs):,} rows")

# ── TABLE 2: job_skills (extracted skill tags) ───────────────────────────────
# This is the NLP output table — one row per skill per posting
# We'll populate this properly in 03_nlp_skills.py
# Create empty structure now so the DB schema is complete
skills_schema = pd.DataFrame(columns=['posting_id', 'skill', 'skill_category', 'job_title', 'location'])
skills_schema.to_sql('job_skills', conn, if_exists='replace', index=False)
print(f"✅ job_skills      → (populated in step 3)")

# ── TABLE 3: lfs ─────────────────────────────────────────────────────────────
df_lfs = pd.read_csv('data/processed/lfs_clean.csv')
df_lfs.to_sql('lfs', conn, if_exists='replace', index=False)
print(f"✅ lfs             → {len(df_lfs):,} rows")

# ── TABLE 4: wages ───────────────────────────────────────────────────────────
df_wages = pd.read_csv('data/processed/wages_clean.csv')
df_wages.to_sql('wages', conn, if_exists='replace', index=False)
print(f"✅ wages           → {len(df_wages):,} rows")

# ── TABLE 5: grads ───────────────────────────────────────────────────────────
df_grads = pd.read_csv('data/processed/grads_clean.csv')
df_grads.to_sql('grads', conn, if_exists='replace', index=False)
print(f"✅ grads           → {len(df_grads):,} rows")

# ── VERIFY ───────────────────────────────────────────────────────────────────
print("\n=== DATABASE SUMMARY ===")
cursor = conn.cursor()
for tbl in ['job_postings', 'job_skills', 'lfs', 'wages', 'grads']:
    n = cursor.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
    print(f"  {tbl:<20} {n:>6,} rows")

conn.commit()
conn.close()
print(f"\n✅ Database saved → {DB}")
