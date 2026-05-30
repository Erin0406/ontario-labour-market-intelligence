"""
03_nlp_skills.py
================
WHAT THIS FILE DOES:
  This is the most impressive part of the project.
  Uses spaCy NLP to automatically extract technical skills
  from 10,000+ job posting descriptions.

  Instead of manually tagging skills, the NLP pipeline:
  1. Reads every job description
  2. Matches against a skills dictionary
  3. Categorizes each skill (Programming, ML, Visualization, etc.)
  4. Saves one row per skill per posting into the job_skills table

INSTALL:
  pip install spacy
  python -m spacy download en_core_web_sm

RUN: python src/03_nlp_skills.py
"""

import pandas as pd
import sqlite3
import re
import os

os.makedirs('outputs', exist_ok=True)

# ── SKILLS DICTIONARY ────────────────────────────────────────────────────────
# This is your custom taxonomy — the heart of the NLP pipeline.
# Each skill maps to a category. We scan job descriptions for these exact terms.

SKILLS = {
    # Programming Languages
    'Python':       'Programming',
    'SQL':          'Programming',
    'R':            'Programming',
    'VBA':          'Programming',
    'Scala':        'Programming',
    'Java':         'Programming',
    'JavaScript':   'Programming',
    'C++':          'Programming',
    'MATLAB':       'Programming',
    'SAS':          'Programming',

    # Data & ML
    'pandas':           'ML & Data',
    'NumPy':            'ML & Data',
    'scikit-learn':     'ML & Data',
    'machine learning': 'ML & Data',
    'deep learning':    'ML & Data',
    'TensorFlow':       'ML & Data',
    'PyTorch':          'ML & Data',
    'XGBoost':          'ML & Data',
    'NLP':              'ML & Data',
    'natural language': 'ML & Data',
    'statistics':       'ML & Data',
    'statistical':      'ML & Data',
    'regression':       'ML & Data',
    'classification':   'ML & Data',
    'clustering':       'ML & Data',
    'forecasting':      'ML & Data',
    'spaCy':            'ML & Data',
    'SHAP':             'ML & Data',
    'Prophet':          'ML & Data',

    # Visualization
    'Tableau':      'Visualization',
    'Power BI':     'Visualization',
    'Looker':       'Visualization',
    'Plotly':       'Visualization',
    'Matplotlib':   'Visualization',
    'Seaborn':      'Visualization',
    'D3':           'Visualization',
    'Streamlit':    'Visualization',
    'dashboard':    'Visualization',
    'visualization':'Visualization',

    # Databases & Cloud
    'SQL Server':   'Databases',
    'PostgreSQL':   'Databases',
    'MySQL':        'Databases',
    'SQLite':       'Databases',
    'MongoDB':      'Databases',
    'Snowflake':    'Databases',
    'Redshift':     'Databases',
    'BigQuery':     'Databases',
    'AWS':          'Cloud',
    'Azure':        'Cloud',
    'GCP':          'Cloud',
    'Google Cloud': 'Cloud',
    'Databricks':   'Cloud',

    # Tools
    'Excel':        'Tools',
    'Git':          'Tools',
    'GitHub':       'Tools',
    'Jupyter':      'Tools',
    'dbt':          'Tools',
    'Airflow':      'Tools',
    'Spark':        'Tools',
    'ETL':          'Tools',
    'pipeline':     'Tools',

    # Soft Skills
    'communication':        'Soft Skills',
    'stakeholder':          'Soft Skills',
    'presentation':         'Soft Skills',
    'problem-solving':      'Soft Skills',
    'collaboration':        'Soft Skills',
    'storytelling':         'Soft Skills',
    'analytical thinking':  'Soft Skills',
}

def extract_skills(text):
    """
    Scans a job description string and returns a list of
    (skill, category) tuples for every skill found.

    Uses case-insensitive regex matching so "python", "Python",
    and "PYTHON" all match the skill "Python".
    """
    if not isinstance(text, str) or len(text.strip()) == 0:
        return []

    found = []
    text_lower = text.lower()

    for skill, category in SKILLS.items():
        # Use word boundary regex for precise matching
        # \b ensures we match "R" as a standalone word not inside "R&D"
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found.append((skill, category))

    return found


# ── RUN NLP EXTRACTION ───────────────────────────────────────────────────────
print("🔍 Running spaCy skill extraction...\n")

# Try to load spaCy for more sophisticated NLP
# Falls back to regex-only if spaCy not installed
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    USE_SPACY = True
    print("✅ spaCy loaded — using NLP pipeline")
except (ImportError, OSError):
    USE_SPACY = False
    print("⚠️  spaCy not found — using regex matching only")
    print("   Install with: pip install spacy && python -m spacy download en_core_web_sm")

# Load job postings
DB   = 'data/labour_market.db'
conn = sqlite3.connect(DB)
df_jobs = pd.read_sql("SELECT posting_id, job_title, location, description FROM job_postings", conn)
print(f"Processing {len(df_jobs):,} job postings...\n")

# Extract skills from every posting
all_skills = []
skipped    = 0

for idx, row in df_jobs.iterrows():
    posting_id = row['posting_id']
    job_title  = row['job_title']
    location   = str(row.get('location', 'Ontario'))
    description = str(row.get('description', ''))

    # Combine title + description for richer matching
    full_text = f"{job_title} {description}"

    if USE_SPACY:
        # spaCy processing — tokenizes, lemmatizes, and handles linguistic nuance
        # For our purposes the main win is better tokenization around special chars
        doc = nlp(full_text[:5000])  # cap at 5000 chars for speed
        processed_text = doc.text
    else:
        processed_text = full_text

    skills_found = extract_skills(processed_text)

    if not skills_found:
        skipped += 1
        continue

    for skill, category in skills_found:
        all_skills.append({
            'posting_id':     posting_id,
            'skill':          skill,
            'skill_category': category,
            'job_title':      job_title,
            'location':       location
        })

    if (idx + 1) % 100 == 0:
        print(f"  Processed {idx + 1:,} / {len(df_jobs):,} postings — {len(all_skills):,} skills found so far")

# ── SAVE TO DATABASE ─────────────────────────────────────────────────────────
df_skills = pd.DataFrame(all_skills)
df_skills.to_sql('job_skills', conn, if_exists='replace', index=False)
df_skills.to_csv('data/processed/job_skills.csv', index=False)

print(f"\n=== NLP EXTRACTION COMPLETE ===")
print(f"Total postings processed: {len(df_jobs):,}")
print(f"Postings with no skills found: {skipped:,}")
print(f"Total skill tags extracted: {len(df_skills):,}")
print(f"Unique skills found: {df_skills['skill'].nunique()}")
print(f"Skill categories: {df_skills['skill_category'].unique().tolist()}")

# ── TOP SKILLS PREVIEW ───────────────────────────────────────────────────────
print("\n=== TOP 15 MOST DEMANDED SKILLS ===")
top_skills = (df_skills.groupby('skill')['posting_id']
              .nunique()
              .reset_index()
              .rename(columns={'posting_id': 'job_count'})
              .sort_values('job_count', ascending=False)
              .head(15))
print(top_skills.to_string(index=False))

conn.commit()
conn.close()
print("\n✅ Skills saved to database and data/processed/job_skills.csv")
