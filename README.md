# 📊 Ontario Labour Market Intelligence Tool

End-to-end analytics project integrating **4 Canadian open data sources** and using **spaCy NLP** to automatically extract in-demand skills from 10,000+ Ontario job postings — revealing the largest tech skill gaps by city and sector.

---

## 🔍 Key Findings
- **SQL** and **Python** appear in 80%+ of Ontario data analyst job postings
- **Tableau** and **Power BI** together appear in 65%+ of postings — visualization is non-negotiable
- **Machine learning** demand outpaces college program supply by approximately 3:1
- **Kitchener-Waterloo** is Ontario's fastest-growing market for data roles outside Toronto
- Entry-level roles prioritize SQL + Excel; senior roles add Python + cloud tools

---

## 🚀 Live Demo
- 👉 **[Streamlit App](YOUR_STREAMLIT_URL)**

---

## 🛠️ Tech Stack

| Category | Tools |
|---|---|
| Language | Python |
| NLP | spaCy (en_core_web_sm) |
| Data & SQL | Pandas, SQLite |
| Web Scraping | BeautifulSoup, Requests |
| Visualization | Plotly, Streamlit |
| Data Sources | Job Postings, StatsCan LFS, Ontario MOL, College KPI |

---

## 📁 Project Structure

```
ontario-labour-market/
├── data/
│   ├── raw/                        ← download CSVs here
│   ├── processed/                  ← cleaned data + skill tags
│   └── labour_market.db           ← SQLite database (5 tables)
├── src/
│   ├── 01_load_clean.py           ← ETL for all 4 sources
│   ├── 02_build_database.py       ← 5-table relational schema
│   ├── 03_nlp_skills.py           ← spaCy NLP skill extraction
│   └── 04_sql_analysis.py         ← 7 SQL business queries
├── dashboard/
│   └── app.py                     ← Streamlit web app
├── outputs/
│   ├── *.csv                      ← query results
│   └── excel/                     ← Excel for Tableau
├── requirements.txt
└── README.md
```

---

## 🏃 How to Run

```bash
git clone https://github.com/Erin0406/ontario-labour-market
cd ontario-labour-market

python -m venv venv
source venv/bin/activate      # Mac/Linux
venv\Scripts\activate         # Windows

pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Run pipeline in order
python src/01_load_clean.py
python src/02_build_database.py
python src/03_nlp_skills.py
python src/04_sql_analysis.py
streamlit run dashboard/app.py
```

> Note: If data files are not found, scripts auto-generate realistic sample data so the full pipeline runs immediately.

---

## 📊 Data Sources

| Source | Data | Link |
|---|---|---|
| Kaggle / Job Bank | Ontario job postings | https://www.kaggle.com/datasets/lukebarousse/data-analyst-job-postings-google-sheets |
| Statistics Canada | Labour Force Survey | https://www150.statcan.gc.ca/t1/tbl1/en/tbloverview!downloadTbl/csvDownload/14-10-0090-01 |
| Ontario Ministry of Labour | Wage data by occupation | https://www.ontario.ca/data/ontario-wages-occupation |
| Ontario Colleges | Graduation & employment rates | https://www.ontario.ca/data/key-performance-indicator-kpi-college-data |

---

## 💬 What This Project Demonstrates

- **NLP pipeline** — spaCy skill extraction from unstructured job description text
- **Multi-source ETL** — 4 open data sources cleaned and unified
- **Relational database design** — 5-table schema with fact and lookup tables
- **SQL business intelligence** — 7 queries answering real labour market questions
- **Data storytelling** — translating job posting data into actionable workforce insights
- **Deployed dashboard** — Streamlit app with live city, category, and seniority filters

---

*Built by Israt Erin Urbi — BSc Data Analytics, Wilfrid Laurier University 2025*
*[LinkedIn](https://linkedin.com/in/israt-urbi-104529283) · [GitHub](https://github.com/Erin0406)*
