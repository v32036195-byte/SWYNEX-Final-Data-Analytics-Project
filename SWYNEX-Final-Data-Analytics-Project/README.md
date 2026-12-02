# Google Play Store Data Analytics – End-to-End Case Study

**SWYNEX Technologies · Data Analytics Internship · Task 4 – Final Data Analytics Project**

`Excel` · `Power Query` · `Python` · `Pandas` · `NumPy` · `Matplotlib` · `Seaborn` · `Plotly.js dashboard` · `GitHub`

An end-to-end analytics project on **9,744 Google Play Store apps**: cleaning raw scraped data, exploring it with Python, presenting it in an interactive dashboard, and turning the findings into business recommendations.

| 📄 Case study report | 📓 Notebook | 📊 Interactive dashboard |
|---|---|---|
| [Final_Data_Analytics_Case_Study.md](reports/Final_Data_Analytics_Case_Study.md) | [SWYNEX_Final_Analysis.ipynb](notebooks/SWYNEX_Final_Analysis.ipynb) | [Google_Play_Store_Dashboard.html](dashboard/Google_Play_Store_Dashboard.html) · [live link](https://v32036195-byte.github.io/SWYNEX-Final-Data-Analytics-Project/) |

![Dashboard overview](dashboard/screenshots/01_overview.png)

---

## 1. Project overview

**Business problem:** most apps never gain traction. Publishers and investors need evidence on *which categories to enter, how to price, and which signals indicate success*.

**Objectives**
1. Turn a raw, messy scraped file into a reliable dataset.
2. Analyse categories, ratings, installs, pricing and content ratings.
3. Build an interactive dashboard for non-technical users.
4. Deliver insights and recommendations backed by data.

This project combines the three earlier internship tasks:

| Stage | Task | Tools | Repository |
|---|---|---|---|
| Cleaning and preparation | Task 1 | Excel, Power Query | [SWYNEX-Data-Cleaning-Preparation](https://github.com/v32036195-byte/SWYNEX-Data-Cleaning-Preparation) |
| Exploratory analysis | Task 2 | Python, Pandas, NumPy, Matplotlib, Seaborn | [SWYNEX-Exploratory-Data-Analysis](https://github.com/v32036195-byte/SWYNEX-Exploratory-Data-Analysis) |
| Interactive dashboard | Task 3 | HTML, JavaScript, Plotly.js | [SWYNEX-Interactive-Dashboard](https://github.com/v32036195-byte/SWYNEX-Interactive-Dashboard) |
| Final case study | Task 4 | All | this repository |

## 2. Dataset

- **Source:** [Google Play Store Apps – Kaggle (lava18)](https://www.kaggle.com/datasets/lava18/google-play-store-apps), scraped from Google Play, data to August 2018. See [`DATA_SOURCE.md`](DATA_SOURCE.md).
- **Raw:** 10,841 rows × 13 columns → **cleaned:** 9,744 rows × 16 columns, 33 categories.
- **Key fields:** Category, Rating, Reviews, Installs (minimum installs), Type, Price_USD, Content_Rating, Size_MB, Last_Updated.

## 3. Data cleaning (Task 1, Excel and Power Query)

| Metric | Before | After |
|---|---|---|
| Rows | 10,841 | 9,744 |
| Missing cells | 1,487 (mostly hidden "NaN" text) | 1,464 (unrated apps, kept on purpose) |
| Duplicate records | 1,096 (483 exact + 613 repeat snapshots) | 0 |
| Invalid / inconsistent cells | 59 | 0 |

Text numbers such as `"10,000+"`, `"$4.99"` and `"19M"` became proper numbers and dates, and a corrupted column-shifted row was removed. Details: [`documentation/data_cleaning.md`](documentation/data_cleaning.md).

## 4. Analysis highlights

| | |
|---|---|
| ![](visualizations/charts/01_category_supply_vs_demand.png) | ![](visualizations/charts/04_install_concentration.png) |
| ![](visualizations/charts/03_free_vs_paid.png) | ![](visualizations/charts/05_paid_price_bands.png) |

All 9 charts are in [`visualizations/charts/`](visualizations/charts/).

## 5. Interactive dashboard

[`dashboard/Google_Play_Store_Dashboard.html`](dashboard/Google_Play_Store_Dashboard.html) is a self-contained **HTML/Plotly.js** dashboard (not a Power BI file).
- **2 pages:** Overview · Ratings & Category Analysis
- **KPI cards:** Total Apps (9,744) · Average Rating (4.17) · Total Installs (80.0bn) · Total Reviews (2.32bn) · Free (8,987) · Paid (757) · Rated Apps · Paid % · Median Paid Price
- **11 charts and a sortable category table**
- **Filters:** Category, Free/Paid, Content Rating, Rating range, Min Android Version, Reset. Click any bar or donut slice to filter

| Ratings & Category Analysis | Filtered: Paid apps |
|---|---|
| ![](dashboard/screenshots/02_ratings_category_analysis.png) | ![](dashboard/screenshots/03_filtered_paid_apps.png) |

## 6. Key business insights

1. **Free-first market:** 92.2% of apps are free, and they take **99.93%** of installs. Paid apps rate slightly higher (4.26 vs 4.17).
2. **Winner-takes-most:** 2.6% of apps (100M+ installs) take **68.6%** of installs. 64.4% of apps share just 0.5%.
3. **Crowded ≠ valuable:** Family has 19.6% of apps but 11.1% of installs. Communication has **34.9M installs per app** from 3.2% of apps.
4. **Reviews, not ratings, track popularity:** 76.9% of rated apps score ≥ 4.0. Spearman correlation is 0.97 for reviews vs installs and 0.03 for rating vs installs.
5. **Paid pricing sweet spot:** 41.9% of paid apps cost $2–4.99 (median price $2.99), the band with the highest median installs.
6. **Bigger apps reach more users:** median installs go from 5,000 (under 5 MB) to 1,000,000 (50–100 MB).
7. **Maintenance and quality:** 65.3% of apps were updated in 2018 and average 4.23 vs 4.04 for 2016.

Recommendations, conclusion and limitations are in the [case study report](reports/Final_Data_Analytics_Case_Study.md). There is also a one-page summary: [`documentation/business_insights.md`](documentation/business_insights.md).

## 7. Project structure

```
SWYNEX-Final-Data-Analytics-Project/
├── README.md
├── DATA_SOURCE.md
├── requirements.txt
├── index.html                          # opens the dashboard (GitHub Pages)
├── data/
│   └── cleaned_googleplaystore.csv     # Task 1 output
├── notebooks/
│   └── SWYNEX_Final_Analysis.ipynb     # executed, outputs visible
├── scripts/
│   └── data_analysis.py                # all calculations + chart functions
├── visualizations/
│   └── charts/                         # 9 PNG charts
├── dashboard/
│   ├── Google_Play_Store_Dashboard.html
│   └── screenshots/                    # 4 dashboard screenshots
├── reports/
│   └── Final_Data_Analytics_Case_Study.md
└── documentation/
    ├── data_cleaning.md
    ├── methodology.md
    ├── business_insights.md
    └── PowerQuery_Clean_GooglePlay.m   # Task 1 cleaning query
```

## 8. How to run

**Open the dashboard:** use the [live link](https://v32036195-byte.github.io/SWYNEX-Final-Data-Analytics-Project/), or download `dashboard/Google_Play_Store_Dashboard.html` and double-click it. It works offline.

**Run the notebook locally**
```bash
git clone https://github.com/v32036195-byte/SWYNEX-Final-Data-Analytics-Project.git
cd SWYNEX-Final-Data-Analytics-Project
pip install -r requirements.txt
jupyter notebook notebooks/SWYNEX_Final_Analysis.ipynb      # then Kernel > Restart & Run All
```

**Run the script** (prints the quality checks and KPIs and regenerates the charts): `python scripts/data_analysis.py`

**Google Colab:** choose File > Open notebook > GitHub, paste this repository's URL, open the notebook and click Runtime > Run all. The first cell clones the repository automatically.

## 9. Learning outcomes

Data quality first (hidden "NaN" text and shifted rows) · duplicates vs repeated names · medians, log scales and Spearman correlation for skewed data · correct dashboard measures and filters · turning analysis into business decisions with honest limitations.

---
*Data Analyst Intern, SWYNEX Technologies – Task 4 Final Project*
