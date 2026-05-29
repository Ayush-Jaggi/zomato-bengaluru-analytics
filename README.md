# 🍽️ Zomato Bengaluru Restaurant Analytics

End-to-end analytics on **9,284 unique restaurants** across 90+ Bengaluru neighborhoods. Python data cleaning → MySQL warehouse → SQL analysis → interactive Streamlit dashboard.

**🔥 [Live Dashboard](https://zomato-bengaluru-analytics-9qjz8uvrpboyezwyxbnxty.streamlit.app/)

## Stack
- **Python** · pandas, NumPy, SQLAlchemy
- **MySQL 8** · schema + 20 SQL queries (window functions, CTEs)
- **Streamlit + Plotly** · interactive 5-tab dashboard
- **GitHub** · version control

## Project structure
​
zomato-bengaluru-analytics/
├── data/
│   └── clean/zomato_clean.csv
├── notebooks/
│   └── 01_data_cleaning.ipynb
├── sql/
│   ├── 01_schema.sql
│   ├── 02_kpi_queries.sql
│   └── 03_advanced_queries.sql
├── dashboard/
│   └── app.py
├── images/
├── requirements.txt
└── README.md

## Key insights
- Koramangala, BTM, Whitefield are the most saturated neighborhoods
- South Indian + Continental cuisines over-index on rating by ~+0.3 vs city average
- Restaurants offering both online order **and** table booking rate significantly higher
- ~20% of Premium/Luxury restaurants rate below 3.5 — value-perception gap

## Run locally
​
pip install -r requirements.txt
streamlit run dashboard/app.py

---
Built by **Ayush Jaggi** · [GitHub](https://github.com/Ayush-Jaggi) · [Portfolio](https://ayyush.me)