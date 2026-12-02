# Methodology

## Workflow

```
Raw Kaggle CSV (10,841 × 13)
   │  Task 1 – Excel + Power Query: profile → clean → validate
   ▼
cleaned_googleplaystore.csv (9,744 × 16)
   │  Task 2 / Task 4 – Python: quality re-check → descriptive stats → univariate,
   │                     bivariate, category, outlier and correlation analysis
   ▼
Charts (visualizations/charts) + insights
   │  Task 3 – HTML/Plotly.js dashboard: KPIs, 11 charts, table, 5 filters, click-to-filter
   ▼
Business insights and recommendations (reports/Final_Data_Analytics_Case_Study.md)
```

## Tools and why they were used

| Stage | Tool | Reason |
|---|---|---|
| Cleaning | Microsoft Excel, Power Query | Visual, auditable, refreshable steps; the raw data stays unchanged |
| Analysis | Python, Pandas, NumPy | Reproducible calculations on the full dataset |
| Charts | Matplotlib, Seaborn | Publication-quality static charts |
| Dashboard | HTML, JavaScript, Plotly.js | Interactive and self-contained; opens in any browser without a licence |
| Versioning and sharing | GitHub (+ GitHub Pages for the live dashboard) | Public, reviewable portfolio |

## Analytical choices

| Choice | Reason |
|---|---|
| **Median** alongside the mean | Installs, reviews and prices are extremely skewed (a few billion-install apps) |
| **Spearman (rank) correlation** | Robust to the extreme outliers; Pearson understates the reviews–installs relationship (0.61 vs 0.97) |
| **Log scales** for installs and reviews | Values span from 0 to billions |
| **Installs treated as lower bounds** | The store reports bands ("10,000+"), not exact counts |
| **Unrated apps excluded from rating averages** | Imputing 15% of ratings would invent data |
| **Listing-level totals** | Matches the dashboard and earlier tasks; 85 app names appear in two categories (de-duplicated total: 75.3bn installs) |
| **Outliers investigated, not deleted** | e.g. the 20 apps priced over $100 are real (mostly "I am rich" novelty apps) |
| **Top-N with tie-breaking** | 20 apps share the 1bn+ install band; ties are ranked by reviews |
| **Helper bands** (Size, Price, Install group) | Make skewed numeric fields readable in charts and filters |

## Reproducibility

- `scripts/data_analysis.py` holds every calculation and chart function. The notebook calls these functions, so the notebook, the script and the report all use the same logic.
- `python scripts/data_analysis.py` prints the quality checks and KPIs and regenerates all charts.
- The notebook was executed end to end without errors on pandas 3.0 and pandas 2.2, the version Google Colab uses.
- Dashboard numbers were tested in a browser against the same pandas calculations (for example, Paid → 757 apps, 4.26 average rating).
