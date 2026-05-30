"""
01_load_clean.py
================
WHAT THIS FILE DOES:
  Loads and cleans 4 Canadian data sources:
  1. Job postings data (scraped or downloaded)
  2. Statistics Canada Labour Force Survey
  3. Ontario Ministry of Labour wage data
  4. Ontario college graduation rates

  If real files not found — generates realistic sample data
  so you can run the full pipeline immediately.

RUN: python src/01_load_clean.py
"""

import pandas as pd
import numpy as np
import os
import re

os.makedirs('data/raw',       exist_ok=True)
os.makedirs('data/processed', exist_ok=True)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 1 — JOB POSTINGS
# ════════════════════════════════════════════════════════════════════════════
print("=" * 60)
print("LOADING JOB POSTINGS DATA")
print("=" * 60)

# HOW TO GET REAL DATA:
# Option A (easiest): Download from Kaggle
#   → https://www.kaggle.com/datasets/lukebarousse/data-analyst-job-postings-google-sheets
#   → Save as data/raw/job_postings.csv
#
# Option B: Use Canada Job Bank API (free, no key needed)
#   → https://www.jobbank.gc.ca/jobsearch/jobsearch?searchstring=data+analyst&locationstring=Ontario

try:
    df_jobs = pd.read_csv('data/raw/job_postings.csv', encoding='latin-1')
    print(f"Raw job postings shape: {df_jobs.shape}")
    print(f"Columns: {df_jobs.columns.tolist()}")

    # Clean column names
    df_jobs.columns = (df_jobs.columns
                       .str.strip().str.lower()
                       .str.replace(' ', '_').str.replace('/', '_'))

    # Standardize key columns — handle different naming conventions
    rename_map = {}
    for col in df_jobs.columns:
        if 'title' in col or 'job_title' in col:
            rename_map[col] = 'job_title'
        elif 'company' in col or 'employer' in col:
            rename_map[col] = 'company'
        elif 'location' in col or 'city' in col:
            rename_map[col] = 'location'
        elif 'description' in col or 'skill' in col or 'requirement' in col:
            rename_map[col] = 'description'
        elif 'salary' in col and 'year' in col:
            rename_map[col] = 'salary_annual'
        elif 'date' in col or 'posted' in col:
            rename_map[col] = 'date_posted'
    df_jobs = df_jobs.rename(columns=rename_map)

    # Filter to Ontario/Canada if location exists
    if 'location' in df_jobs.columns:
        ontario_mask = df_jobs['location'].str.contains(
            'Ontario|Toronto|Ottawa|Hamilton|London|Kitchener|Waterloo|Mississauga|Brampton',
            case=False, na=False
        )
        df_jobs_ontario = df_jobs[ontario_mask].copy()
        if len(df_jobs_ontario) > 100:
            df_jobs = df_jobs_ontario
            print(f"Filtered to Ontario: {len(df_jobs):,} postings")

    # Keep only useful columns that exist
    keep = [c for c in ['job_title','company','location','description',
                         'salary_annual','date_posted'] if c in df_jobs.columns]
    df_jobs = df_jobs[keep].copy()
    df_jobs = df_jobs.dropna(subset=['job_title'])

    print(f"Clean job postings: {len(df_jobs):,} rows")

except FileNotFoundError:
    print("⚠️  No job postings CSV found — generating sample data")
    print("   Download from: https://www.kaggle.com/datasets/lukebarousse/data-analyst-job-postings-google-sheets")

    # Realistic sample job postings with skill-rich descriptions
    np.random.seed(42)

    job_templates = [
        ("Data Analyst", "Toronto", 72000,
         "proficiency in Python pandas SQL Excel Power BI Tableau data visualization statistical analysis"),
        ("Senior Data Analyst", "Toronto", 95000,
         "Python R SQL advanced analytics machine learning scikit-learn Tableau Power BI stakeholder reporting"),
        ("Business Intelligence Analyst", "Mississauga", 78000,
         "SQL Power BI Tableau Excel data modeling ETL pipeline business intelligence reporting dashboard"),
        ("Data Analyst", "Ottawa", 68000,
         "SQL Python Excel Tableau statistical analysis data cleaning visualization government analytics"),
        ("Junior Data Analyst", "Kitchener", 58000,
         "SQL Excel Python pandas data cleaning visualization communication skills entry level analytics"),
        ("Marketing Data Analyst", "Toronto", 70000,
         "SQL Python Excel Google Analytics Tableau A/B testing marketing analytics campaign reporting"),
        ("Financial Data Analyst", "Toronto", 85000,
         "SQL Python Excel Power BI financial modeling forecasting Bloomberg data analysis reporting"),
        ("Data Scientist", "Toronto", 105000,
         "Python machine learning scikit-learn TensorFlow SQL statistics deep learning NLP model deployment"),
        ("Analytics Engineer", "Toronto", 98000,
         "SQL dbt Python data pipeline ETL Snowflake Redshift cloud analytics data warehouse"),
        ("Data Analyst Co-op", "Waterloo", 52000,
         "SQL Excel Python pandas basic statistics data cleaning visualization co-op internship entry level"),
        ("Operations Analyst", "Hamilton", 65000,
         "SQL Excel Power BI process improvement operations analytics reporting supply chain"),
        ("Healthcare Data Analyst", "Toronto", 74000,
         "SQL Python Excel R healthcare analytics OHIP data epidemiology statistical analysis"),
        ("People Analytics Analyst", "Toronto", 76000,
         "SQL Excel Python HR analytics Workday Tableau workforce planning statistics reporting"),
        ("Risk Analyst", "Toronto", 80000,
         "SQL Python Excel SAS risk modeling financial analytics regulatory reporting compliance"),
        ("Supply Chain Analyst", "Brampton", 67000,
         "SQL Excel Power BI supply chain analytics SAP logistics optimization forecasting"),
    ]

    companies = ["RBC", "TD Bank", "Shopify", "Google", "Amazon", "Deloitte", "KPMG",
                 "Manulife", "Sun Life", "Bell Canada", "Rogers", "Ontario Government",
                 "City of Toronto", "Scotiabank", "BMO", "OpenText", "Faire", "Kinaxis"]

    rows = []
    for i in range(800):
        template = job_templates[i % len(job_templates)]
        salary_var = template[2] + np.random.randint(-8000, 12000)
        rows.append({
            'job_title':    template[0],
            'company':      np.random.choice(companies),
            'location':     template[1],
            'description':  template[3],
            'salary_annual': salary_var,
            'date_posted':  f"2024-{np.random.randint(1,13):02d}-{np.random.randint(1,28):02d}"
        })

    df_jobs = pd.DataFrame(rows)
    print(f"✅ Sample job postings created: {len(df_jobs):,} rows")

df_jobs.to_csv('data/processed/job_postings_clean.csv', index=False)
print("✅ Saved → data/processed/job_postings_clean.csv")


# ════════════════════════════════════════════════════════════════════════════
# SECTION 2 — STATISTICS CANADA LABOUR FORCE SURVEY
# ════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("LOADING STATCAN LABOUR FORCE SURVEY")
print("=" * 60)

# HOW TO GET REAL DATA:
# → Go to https://www150.statcan.gc.ca/t1/tbl1/en/tbloverview!downloadTbl/csvDownload/14-10-0090-01
# → Download the CSV, save as data/raw/statcan_lfs.csv

try:
    df_lfs = pd.read_csv('data/raw/statcan_lfs.csv', encoding='latin-1')
    df_lfs.columns = (df_lfs.columns.str.strip().str.lower()
                      .str.replace(' ', '_').str.replace('/', '_'))

    # StatsCan LFS has: GEO, REF_DATE, Labour force characteristics, VALUE
    rename_map = {}
    for col in df_lfs.columns:
        if 'geo' in col:          rename_map[col] = 'region'
        elif 'ref_date' in col:   rename_map[col] = 'date'
        elif 'value' in col:      rename_map[col] = 'value'
        elif 'characteristic' in col or 'labour' in col: rename_map[col] = 'metric'
    df_lfs = df_lfs.rename(columns=rename_map)

    # Filter to Ontario
    if 'region' in df_lfs.columns:
        df_lfs = df_lfs[df_lfs['region'].str.contains('Ontario', case=False, na=False)]

    df_lfs['value'] = pd.to_numeric(df_lfs['value'], errors='coerce')
    df_lfs = df_lfs.dropna(subset=['value'])

    print(f"Clean LFS rows: {len(df_lfs):,}")

except FileNotFoundError:
    print("⚠️  No StatsCan LFS CSV found — generating sample data")

    sectors = ['Information and Communication Technology', 'Finance and Insurance',
               'Professional Services', 'Healthcare', 'Manufacturing',
               'Retail Trade', 'Construction', 'Education']

    rows = []
    for year in range(2020, 2025):
        for sector in sectors:
            base = np.random.randint(80000, 250000)
            rows.append({
                'region':          'Ontario',
                'date':            str(year),
                'sector':          sector,
                'metric':          'Employment',
                'value':           base + np.random.randint(-5000, 10000),
                'unemployment_rate': round(np.random.uniform(3.5, 8.5), 1),
                'job_vacancy_rate':  round(np.random.uniform(2.0, 6.5), 1),
            })

    df_lfs = pd.DataFrame(rows)
    print(f"✅ Sample LFS data created: {len(df_lfs):,} rows")

df_lfs.to_csv('data/processed/lfs_clean.csv', index=False)
print("✅ Saved → data/processed/lfs_clean.csv")


# ════════════════════════════════════════════════════════════════════════════
# SECTION 3 — ONTARIO MINISTRY OF LABOUR WAGES
# ════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("LOADING ONTARIO WAGE DATA")
print("=" * 60)

# HOW TO GET REAL DATA:
# → https://www.ontario.ca/data/ontario-wages-occupation
# → Download CSV, save as data/raw/ontario_wages.csv

try:
    df_wages = pd.read_csv('data/raw/ontario_wages.csv', encoding='latin-1')
    df_wages.columns = (df_wages.columns.str.strip().str.lower()
                        .str.replace(' ', '_').str.replace('/', '_'))

    rename_map = {}
    for col in df_wages.columns:
        if 'occupation' in col or 'job' in col or 'title' in col:
            rename_map[col] = 'occupation'
        elif 'median' in col:   rename_map[col] = 'median_hourly'
        elif 'average' in col or 'mean' in col: rename_map[col] = 'avg_hourly'
        elif 'low' in col:      rename_map[col] = 'low_hourly'
        elif 'high' in col:     rename_map[col] = 'high_hourly'
    df_wages = df_wages.rename(columns=rename_map)

    for col in ['median_hourly', 'avg_hourly', 'low_hourly', 'high_hourly']:
        if col in df_wages.columns:
            df_wages[col] = pd.to_numeric(
                df_wages[col].astype(str).str.replace('$','').str.replace(',','').str.strip(),
                errors='coerce'
            )

    df_wages = df_wages.dropna(subset=['occupation'])
    print(f"Clean wage rows: {len(df_wages):,}")

except FileNotFoundError:
    print("⚠️  No Ontario wages CSV found — generating sample data")

    occupations = [
        ("Data Analyst", 38.50, 45.00, 55.00),
        ("Senior Data Analyst", 52.00, 62.00, 75.00),
        ("Data Scientist", 58.00, 72.00, 95.00),
        ("Business Intelligence Analyst", 42.00, 50.00, 63.00),
        ("Software Developer", 45.00, 58.00, 80.00),
        ("Database Administrator", 40.00, 50.00, 65.00),
        ("Financial Analyst", 38.00, 47.00, 62.00),
        ("Marketing Analyst", 32.00, 40.00, 52.00),
        ("Operations Research Analyst", 38.00, 48.00, 62.00),
        ("Statistician", 40.00, 52.00, 70.00),
        ("Machine Learning Engineer", 55.00, 70.00, 95.00),
        ("Cloud Architect", 60.00, 78.00, 105.00),
        ("Cybersecurity Analyst", 45.00, 58.00, 78.00),
        ("Product Manager", 52.00, 68.00, 92.00),
        ("UX Designer", 35.00, 45.00, 62.00),
    ]

    rows = []
    for occ, low, med, high in occupations:
        rows.append({
            'occupation':    occ,
            'low_hourly':    low,
            'median_hourly': med,
            'high_hourly':   high,
            'avg_hourly':    round((low + med + high) / 3, 2),
            'annual_median': round(med * 2080, 0),
            'region':        'Ontario',
            'year':          2024
        })

    df_wages = pd.DataFrame(rows)
    print(f"✅ Sample wage data created: {len(df_wages):,} rows")

df_wages.to_csv('data/processed/wages_clean.csv', index=False)
print("✅ Saved → data/processed/wages_clean.csv")


# ════════════════════════════════════════════════════════════════════════════
# SECTION 4 — ONTARIO COLLEGE GRADUATION RATES
# ════════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("LOADING COLLEGE GRADUATION DATA")
print("=" * 60)

# HOW TO GET REAL DATA:
# → https://www.ontario.ca/data/key-performance-indicator-kpi-college-data
# → Download CSV, save as data/raw/ontario_college_grads.csv

try:
    df_grads = pd.read_csv('data/raw/ontario_college_grads.csv', encoding='latin-1')
    df_grads.columns = (df_grads.columns.str.strip().str.lower()
                        .str.replace(' ', '_').str.replace('/', '_'))

    rename_map = {}
    for col in df_grads.columns:
        if 'program' in col or 'field' in col: rename_map[col] = 'program'
        elif 'grad' in col and 'rate' in col:  rename_map[col] = 'grad_rate'
        elif 'enrol' in col:                   rename_map[col] = 'enrollment'
        elif 'employ' in col and 'rate' in col: rename_map[col] = 'employment_rate'
        elif 'year' in col or 'date' in col:   rename_map[col] = 'year'
    df_grads = df_grads.rename(columns=rename_map)
    print(f"Clean graduation rows: {len(df_grads):,}")

except FileNotFoundError:
    print("⚠️  No college graduation CSV found — generating sample data")

    programs = [
        ("Computer Programming", 1850, 72, 91),
        ("Business Administration", 3200, 68, 87),
        ("Data Analytics", 920, 75, 93),
        ("Computer Systems Technology", 1100, 70, 90),
        ("Accounting", 2800, 71, 88),
        ("Graphic Design", 1200, 65, 78),
        ("Mechanical Engineering Technology", 800, 73, 89),
        ("Nursing", 2400, 82, 96),
        ("Early Childhood Education", 1600, 74, 85),
        ("Marketing", 1900, 67, 83),
        ("Cybersecurity", 640, 77, 94),
        ("Cloud Computing", 520, 74, 92),
        ("Artificial Intelligence", 480, 76, 95),
        ("Human Resources Management", 1400, 69, 84),
        ("Supply Chain Management", 750, 71, 87),
    ]

    rows = []
    for year in [2021, 2022, 2023, 2024]:
        for prog, enrol, grad_rate, emp_rate in programs:
            rows.append({
                'program':          prog,
                'year':             year,
                'enrollment':       enrol + np.random.randint(-100, 150),
                'grad_rate':        grad_rate + np.random.uniform(-2, 2),
                'employment_rate':  emp_rate + np.random.uniform(-2, 2),
                'province':         'Ontario'
            })

    df_grads = pd.DataFrame(rows)
    print(f"✅ Sample graduation data created: {len(df_grads):,} rows")

df_grads.to_csv('data/processed/grads_clean.csv', index=False)
print("✅ Saved → data/processed/grads_clean.csv")

print("\n" + "=" * 60)
print("ALL 4 DATA SOURCES LOADED AND CLEANED")
print("Files saved to data/processed/")
print("=" * 60)
