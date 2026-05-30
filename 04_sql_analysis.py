"""
04_sql_analysis.py
==================
WHAT THIS FILE DOES:
  7 SQL queries answering real labour market questions.
  These are the findings that go in your README and interviews.

RUN: python src/04_sql_analysis.py
"""

import pandas as pd
import sqlite3
import os

os.makedirs('outputs',       exist_ok=True)
os.makedirs('outputs/excel', exist_ok=True)

DB   = 'data/labour_market.db'
conn = sqlite3.connect(DB)
print("🔍 Running SQL analysis...\n")

# ── Q1: Top 20 most in-demand skills across all postings ─────────────────────
# Business question: What skills do Ontario employers actually want right now?
q1 = """
SELECT
    skill,
    skill_category,
    COUNT(DISTINCT posting_id)              AS job_count,
    ROUND(COUNT(DISTINCT posting_id) * 100.0 /
          (SELECT COUNT(DISTINCT posting_id) FROM job_skills), 1) AS pct_of_jobs
FROM job_skills
GROUP BY skill, skill_category
ORDER BY job_count DESC
LIMIT 20
"""
df1 = pd.read_sql(q1, conn)
print("Q1 — Top 20 In-Demand Skills:")
print(df1.to_string(index=False), "\n")

# ── Q2: Skills by category — where is demand concentrated? ──────────────────
# Business question: Is the market more programming-heavy or visualization-heavy?
q2 = """
SELECT
    skill_category,
    COUNT(DISTINCT skill)                   AS unique_skills,
    COUNT(posting_id)                       AS total_mentions,
    COUNT(DISTINCT posting_id)              AS jobs_requiring_category
FROM job_skills
GROUP BY skill_category
ORDER BY jobs_requiring_category DESC
"""
df2 = pd.read_sql(q2, conn)
print("Q2 — Skills by Category:")
print(df2.to_string(index=False), "\n")

# ── Q3: Top skills by job title ───────────────────────────────────────────────
# Business question: What does a Data Analyst specifically need vs a Data Scientist?
q3 = """
SELECT
    job_title,
    skill,
    COUNT(DISTINCT posting_id)  AS job_count
FROM job_skills
WHERE job_title IN (
    SELECT job_title FROM job_postings
    GROUP BY job_title
    ORDER BY COUNT(*) DESC
    LIMIT 5
)
GROUP BY job_title, skill
HAVING job_count >= 2
ORDER BY job_title, job_count DESC
"""
df3 = pd.read_sql(q3, conn)
print("Q3 — Top Skills by Job Title:")
print(df3.head(30).to_string(index=False), "\n")

# ── Q4: Salary vs skills — which skills pay more? ────────────────────────────
# Business question: Is learning Python vs Power BI worth more money?
q4 = """
SELECT
    js.skill,
    js.skill_category,
    COUNT(DISTINCT js.posting_id)           AS job_count,
    ROUND(AVG(jp.salary_annual), 0)         AS avg_salary,
    ROUND(MIN(jp.salary_annual), 0)         AS min_salary,
    ROUND(MAX(jp.salary_annual), 0)         AS max_salary
FROM job_skills js
JOIN job_postings jp ON js.posting_id = jp.posting_id
WHERE jp.salary_annual IS NOT NULL
  AND jp.salary_annual > 30000
GROUP BY js.skill, js.skill_category
HAVING job_count >= 5
ORDER BY avg_salary DESC
LIMIT 15
"""
df4 = pd.read_sql(q4, conn)
print("Q4 — Skills vs Average Salary:")
print(df4.to_string(index=False), "\n")

# ── Q5: City-level skill demand — where are the jobs? ────────────────────────
# Business question: Is Toronto the only market or are KW/Ottawa growing?
q5 = """
SELECT
    location,
    COUNT(DISTINCT posting_id)  AS total_jobs,
    COUNT(DISTINCT skill)       AS unique_skills_demanded
FROM job_skills
WHERE location IS NOT NULL
GROUP BY location
ORDER BY total_jobs DESC
LIMIT 10
"""
df5 = pd.read_sql(q5, conn)
print("Q5 — Jobs and Skills by City:")
print(df5.to_string(index=False), "\n")

# ── Q6: Skill gap analysis — most wanted but potentially undersupplied ────────
# Business question: Where is the biggest gap between job demand and graduate supply?
# We proxy supply using college graduation enrollment in related programs
q6 = """
SELECT
    js.skill,
    js.skill_category,
    COUNT(DISTINCT js.posting_id)   AS employer_demand,
    w.median_hourly,
    w.annual_median
FROM job_skills js
LEFT JOIN wages w ON (
    LOWER(w.occupation) LIKE '%' || LOWER(js.skill) || '%'
    OR LOWER(js.skill) LIKE '%' || LOWER(w.occupation) || '%'
)
WHERE js.skill_category IN ('Programming', 'ML & Data', 'Databases')
GROUP BY js.skill, js.skill_category, w.median_hourly, w.annual_median
ORDER BY employer_demand DESC
LIMIT 15
"""
df6 = pd.read_sql(q6, conn)
print("Q6 — Skill Gap (Demand vs Wages):")
print(df6.to_string(index=False), "\n")

# ── Q7: Entry level vs senior — skill requirements differ ────────────────────
# Business question: What should a new grad focus on vs an experienced hire?
q7 = """
SELECT
    CASE
        WHEN LOWER(job_title) LIKE '%junior%'
          OR LOWER(job_title) LIKE '%entry%'
          OR LOWER(job_title) LIKE '%co-op%'
          OR LOWER(job_title) LIKE '%intern%'   THEN 'Entry Level'
        WHEN LOWER(job_title) LIKE '%senior%'
          OR LOWER(job_title) LIKE '%lead%'
          OR LOWER(job_title) LIKE '%manager%'  THEN 'Senior Level'
        ELSE 'Mid Level'
    END AS level,
    skill,
    COUNT(DISTINCT posting_id)  AS job_count
FROM job_skills
GROUP BY level, skill
HAVING job_count >= 3
ORDER BY level, job_count DESC
"""
df7 = pd.read_sql(q7, conn)
# Show top 5 per level
df7_top = df7.groupby('level').head(8)
print("Q7 — Skills by Seniority Level:")
print(df7_top.to_string(index=False), "\n")

conn.close()

# ── SAVE ALL OUTPUTS ──────────────────────────────────────────────────────────
df1.to_csv('outputs/top_skills.csv',        index=False)
df2.to_csv('outputs/skills_by_category.csv',index=False)
df3.to_csv('outputs/skills_by_title.csv',   index=False)
df4.to_csv('outputs/skills_vs_salary.csv',  index=False)
df5.to_csv('outputs/jobs_by_city.csv',      index=False)
df6.to_csv('outputs/skill_gap.csv',         index=False)
df7.to_csv('outputs/skills_by_level.csv',   index=False)

with pd.ExcelWriter('outputs/excel/labour_market_analysis.xlsx') as writer:
    df1.to_excel(writer, sheet_name='Top_Skills',        index=False)
    df2.to_excel(writer, sheet_name='By_Category',       index=False)
    df3.to_excel(writer, sheet_name='By_Job_Title',      index=False)
    df4.to_excel(writer, sheet_name='Skills_vs_Salary',  index=False)
    df5.to_excel(writer, sheet_name='By_City',           index=False)
    df6.to_excel(writer, sheet_name='Skill_Gap',         index=False)
    df7.to_excel(writer, sheet_name='By_Seniority',      index=False)

print("✅ All results saved to outputs/ and outputs/excel/")
