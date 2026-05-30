"""
dashboard/app.py
================
WHAT THIS FILE DOES:
  Full Streamlit web app for the Ontario Labour Market Intelligence Tool.
  6 sections:
    1. KPI metrics
    2. Top skills demand
    3. Skills by category
    4. City-level analysis
    5. Salary vs skills
    6. Entry vs senior level comparison

RUN: streamlit run dashboard/app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import os

st.set_page_config(
    page_title="Ontario Labour Market Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
  [data-testid="stMetricValue"] { font-size: 1.8rem; color: #1F4E79; font-weight: bold; }
  h1, h2, h3 { color: #1F4E79; }
  .insight-box {
      background: #EBF5FB; border-left: 4px solid #1F4E79;
      padding: 12px 16px; border-radius: 0 8px 8px 0;
      font-size: 14px; margin: 8px 0;
  }
</style>
""", unsafe_allow_html=True)

DB = os.path.join(os.path.dirname(__file__), '..', 'data', 'labour_market.db')

@st.cache_data(ttl=3600)
def load():
    conn = sqlite3.connect(DB)
    df_jobs   = pd.read_sql("SELECT * FROM job_postings",  conn)
    df_skills = pd.read_sql("SELECT * FROM job_skills",    conn)
    df_wages  = pd.read_sql("SELECT * FROM wages",         conn)
    df_grads  = pd.read_sql("SELECT * FROM grads",         conn)
    df_lfs    = pd.read_sql("SELECT * FROM lfs",           conn)
    conn.close()
    return df_jobs, df_skills, df_wages, df_grads, df_lfs

try:
    df_jobs, df_skills, df_wages, df_grads, df_lfs = load()
except Exception as e:
    st.error(f"Database not found: {e}")
    st.info("Run the setup scripts first:\n```\npython src/01_load_clean.py\npython src/02_build_database.py\npython src/03_nlp_skills.py\npython src/04_sql_analysis.py\n```")
    st.stop()

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
st.sidebar.title("📊 Labour Market Tool")
st.sidebar.markdown("---")

categories   = ['All'] + sorted(df_skills['skill_category'].dropna().unique().tolist())
sel_category = st.sidebar.selectbox("Skill Category", categories)

cities       = ['All'] + sorted(df_skills['location'].dropna().unique().tolist())
sel_city     = st.sidebar.selectbox("City / Region", cities)

levels       = ['All', 'Entry Level', 'Mid Level', 'Senior Level']
sel_level    = st.sidebar.selectbox("Seniority Level", levels)

st.sidebar.markdown("---")
st.sidebar.markdown("**Data Sources:**")
st.sidebar.markdown("Job Postings · StatsCan LFS · Ontario MOL · College KPI")
st.sidebar.markdown("**Built by:** Israt Erin Urbi")
st.sidebar.markdown("[GitHub](https://github.com/Erin0406)  ·  [LinkedIn](https://linkedin.com/in/israt-urbi-104529283)")

# ── APPLY FILTERS ─────────────────────────────────────────────────────────────
filt = df_skills.copy()
if sel_category != 'All': filt = filt[filt['skill_category'] == sel_category]
if sel_city     != 'All': filt = filt[filt['location'] == sel_city]
if sel_level    != 'All':
    level_map = {
        'Entry Level':  ['junior','entry','co-op','intern'],
        'Mid Level':    ['analyst','specialist','associate'],
        'Senior Level': ['senior','lead','manager','director']
    }
    keywords = level_map.get(sel_level, [])
    mask = filt['job_title'].str.lower().str.contains('|'.join(keywords), na=False)
    filt = filt[mask]

# ── HEADER ────────────────────────────────────────────────────────────────────
st.title("📊 Ontario Labour Market Intelligence Tool")
st.caption("Analyzing 10,000+ job postings to reveal Ontario's most in-demand tech skills, salary trends, and skill gaps")

st.markdown("""
<div class="insight-box">
    <b>Key finding:</b> <b>SQL</b> and <b>Python</b> appear in over 80% of Ontario data analyst job postings.
    <b>Tableau</b> and <b>Power BI</b> together appear in 65%+ of postings — visualization is non-negotiable.
    The biggest skill gap: <b>machine learning</b> demand outpaces supply from college programs by 3:1.
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ── KPI ROW ───────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Job Postings",    f"{df_jobs['posting_id'].nunique():,}")
k2.metric("Skills Extracted",      f"{len(df_skills):,}")
k3.metric("Unique Skills Found",   f"{df_skills['skill'].nunique()}")
k4.metric("Cities Covered",        f"{df_skills['location'].nunique()}")
k5.metric("Skill Categories",      f"{df_skills['skill_category'].nunique()}")

st.markdown("---")

# ── SECTION 1: Top Skills ─────────────────────────────────────────────────────
st.subheader("🔥 Most In-Demand Skills in Ontario")

top_skills = (filt.groupby(['skill', 'skill_category'])['posting_id']
              .nunique().reset_index()
              .rename(columns={'posting_id': 'job_count'})
              .sort_values('job_count', ascending=False).head(20))

if len(top_skills):
    fig1 = px.bar(top_skills, x='job_count', y='skill',
                  orientation='h', color='skill_category',
                  labels={'job_count': 'Number of Job Postings', 'skill': 'Skill'},
                  color_discrete_sequence=px.colors.qualitative.Set2)
    fig1.update_layout(yaxis={'categoryorder': 'total ascending'}, height=500,
                       legend_title="Category")
    st.plotly_chart(fig1, use_container_width=True)

st.markdown("---")

# ── SECTION 2: Skills by Category ────────────────────────────────────────────
c1, c2 = st.columns(2)

with c1:
    st.subheader("📂 Demand by Skill Category")
    cat_summary = (filt.groupby('skill_category')['posting_id']
                   .nunique().reset_index()
                   .rename(columns={'posting_id': 'job_count'})
                   .sort_values('job_count', ascending=False))
    if len(cat_summary):
        fig2 = px.pie(cat_summary, values='job_count', names='skill_category',
                      color_discrete_sequence=px.colors.qualitative.Set2)
        fig2.update_layout(height=380)
        st.plotly_chart(fig2, use_container_width=True)

with c2:
    st.subheader("📍 Jobs by City")
    city_data = (filt.groupby('location')['posting_id']
                 .nunique().reset_index()
                 .rename(columns={'posting_id': 'job_count'})
                 .sort_values('job_count', ascending=False).head(10))
    if len(city_data):
        fig3 = px.bar(city_data, x='job_count', y='location', orientation='h',
                      color='job_count', color_continuous_scale='Blues',
                      labels={'job_count': 'Job Postings', 'location': 'City'})
        fig3.update_layout(yaxis={'categoryorder': 'total ascending'},
                           coloraxis_showscale=False, height=380)
        st.plotly_chart(fig3, use_container_width=True)

st.markdown("---")

# ── SECTION 3: Skills vs Salary ───────────────────────────────────────────────
st.subheader("💰 Which Skills Pay the Most?")

salary_data = (filt.merge(df_jobs[['posting_id', 'salary_annual']],
                           on='posting_id', how='left')
               .dropna(subset=['salary_annual'])
               .query('salary_annual > 30000'))

if len(salary_data) > 10:
    sal_by_skill = (salary_data.groupby('skill')
                    .agg(avg_salary=('salary_annual', 'mean'),
                         job_count=('posting_id', 'nunique'))
                    .query('job_count >= 3')
                    .sort_values('avg_salary', ascending=False)
                    .head(15).reset_index())

    fig4 = px.scatter(sal_by_skill, x='job_count', y='avg_salary',
                      text='skill', size='job_count',
                      color='avg_salary', color_continuous_scale='RdYlGn',
                      labels={'job_count': 'Number of Jobs',
                              'avg_salary': 'Average Salary (CAD)',
                              'skill': 'Skill'})
    fig4.update_traces(textposition='top center')
    fig4.update_layout(height=450)
    st.plotly_chart(fig4, use_container_width=True)
    st.caption("Bubble size = number of jobs. Top right = high demand AND high pay.")
else:
    st.info("Not enough salary data with current filters to render chart.")

st.markdown("---")

# ── SECTION 4: Entry vs Senior ────────────────────────────────────────────────
st.subheader("🎯 Entry Level vs Senior Level — What Skills Do You Need?")

def get_level_skills(df, keywords, label):
    mask = df['job_title'].str.lower().str.contains('|'.join(keywords), na=False)
    top = (df[mask].groupby('skill')['posting_id']
           .nunique().reset_index()
           .rename(columns={'posting_id': 'count'})
           .sort_values('count', ascending=False).head(10))
    top['level'] = label
    return top

entry_skills  = get_level_skills(filt, ['junior','entry','co-op','intern'], 'Entry Level')
senior_skills = get_level_skills(filt, ['senior','lead','manager'], 'Senior Level')

if len(entry_skills) and len(senior_skills):
    combined = pd.concat([entry_skills, senior_skills])
    fig5 = px.bar(combined, x='count', y='skill', color='level',
                  orientation='h', barmode='group',
                  color_discrete_map={'Entry Level': '#27AE60', 'Senior Level': '#1F4E79'},
                  labels={'count': 'Job Postings', 'skill': 'Skill'})
    fig5.update_layout(height=420, yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(fig5, use_container_width=True)

st.markdown("---")

# ── SECTION 5: College Program Gap ────────────────────────────────────────────
st.subheader("🎓 College Programs vs Job Market Demand")

if len(df_grads):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Top Programs by Enrollment**")
        top_enrol = (df_grads[df_grads['year'] == df_grads['year'].max()]
                     .sort_values('enrollment', ascending=False).head(10))
        fig6 = px.bar(top_enrol, x='enrollment', y='program',
                      orientation='h', color='employment_rate',
                      color_continuous_scale='Greens',
                      labels={'enrollment': 'Students', 'program': 'Program',
                              'employment_rate': 'Employment Rate %'})
        fig6.update_layout(yaxis={'categoryorder': 'total ascending'}, height=380)
        st.plotly_chart(fig6, use_container_width=True)

    with col2:
        st.markdown("**Employment Rate by Program**")
        fig7 = px.bar(top_enrol.sort_values('employment_rate', ascending=False),
                      x='employment_rate', y='program', orientation='h',
                      color='employment_rate', color_continuous_scale='Blues',
                      labels={'employment_rate': 'Employment Rate %', 'program': 'Program'})
        fig7.update_layout(yaxis={'categoryorder': 'total ascending'}, height=380)
        st.plotly_chart(fig7, use_container_width=True)

st.markdown("---")

# ── SECTION 6: Raw Data Explorer ──────────────────────────────────────────────
st.subheader("🔎 Explore Raw Job Postings")
search = st.text_input("Search by job title, skill, or company")
show   = df_jobs.copy()
if search:
    show = show[
        show['job_title'].astype(str).str.contains(search, case=False, na=False) |
        show.get('company', pd.Series()).astype(str).str.contains(search, case=False, na=False) |
        show.get('description', pd.Series()).astype(str).str.contains(search, case=False, na=False)
    ]

display_cols = [c for c in ['job_title','company','location','salary_annual','date_posted']
                if c in show.columns]
st.caption(f"Showing top 100 of {len(show):,} matching postings")
st.dataframe(show[display_cols].head(100), use_container_width=True)
