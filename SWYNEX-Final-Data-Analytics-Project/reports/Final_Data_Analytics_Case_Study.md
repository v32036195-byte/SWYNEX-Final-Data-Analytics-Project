# Google Play Store Data Analytics – End-to-End Case Study

**SWYNEX Technologies · Data Analytics Internship · Task 4 (Final Project)**
**Dataset:** Google Play Store Apps (Kaggle, lava18) · **Tools:** Microsoft Excel, Power Query, Python (Pandas, NumPy, Matplotlib, Seaborn), HTML/Plotly.js interactive dashboard, GitHub

> All figures in this report are calculated in [`notebooks/SWYNEX_Final_Analysis.ipynb`](../notebooks/SWYNEX_Final_Analysis.ipynb) from [`data/cleaned_googleplaystore.csv`](../data/cleaned_googleplaystore.csv). Cleaning figures come from the Task 1 Excel workbook.

---

## 1. Project overview

### Introduction
This case study follows one dataset through the full analytics lifecycle: **clean → explore → visualise → recommend**. It brings together the three earlier internship tasks:

| Stage | Task | Tools | Output |
|---|---|---|---|
| Data cleaning and preparation | Task 1 | Excel, Power Query | [SWYNEX-Data-Cleaning-Preparation](https://github.com/v32036195-byte/SWYNEX-Data-Cleaning-Preparation) |
| Exploratory data analysis | Task 2 | Python, Pandas, NumPy, Matplotlib, Seaborn | [SWYNEX-Exploratory-Data-Analysis](https://github.com/v32036195-byte/SWYNEX-Exploratory-Data-Analysis) |
| Interactive dashboard | Task 3 | HTML, JavaScript, Plotly.js | [SWYNEX-Interactive-Dashboard](https://github.com/v32036195-byte/SWYNEX-Interactive-Dashboard) |
| Final case study | Task 4 | All of the above | This repository |

### Business problem
The Google Play Store holds millions of apps, and most never gain traction. An app publisher, product manager or investor needs evidence-based answers to:
*Which categories are worth entering? How should an app be priced? What does "success" look like, and which signals predict it?*

### Objectives
1. Prepare a reliable, analysis-ready dataset from raw scraped data.
2. Measure category performance, ratings, installs, pricing and content ratings.
3. Build an interactive dashboard that lets non-technical users explore the data.
4. Turn the findings into practical business recommendations.

## 2. Problem statement

Using a 2018 snapshot of 9,744 Google Play listings, this analysis aims to identify:
- **Category opportunity:** which categories are crowded and which deliver the most installs per app.
- **Market structure:** how concentrated installs are among the top apps.
- **Monetisation:** how free and paid apps differ in reach and ratings, and which price points are common.
- **Quality signals:** whether ratings, reviews, size or update recency relate to popularity.

## 3. Dataset information

| Item | Value |
|---|---|
| Source | https://www.kaggle.com/datasets/lava18/google-play-store-apps (web-scraped from Google Play) |
| Time coverage | Last-updated dates up to August 2018 |
| Raw file | `googleplaystore.csv`: **10,841 rows × 13 columns** |
| Cleaned file | `cleaned_googleplaystore.csv`: **9,744 rows × 16 columns** |
| Categories | 33 |
| Distinct app names | 9,659 (85 names appear in two categories) |

| Column | Type (cleaned) | Description |
|---|---|---|
| App | text | App name |
| Category | text | Store category, relabelled from codes (e.g. `ART_AND_DESIGN` → *Art & Design*) |
| Rating | decimal (blank allowed) | Average user rating, 1–5 |
| Reviews | whole number | Number of user reviews |
| Size_MB | decimal (blank allowed) | App size in MB (blank = varies with device) |
| Size_Varies_With_Device | text (Yes/No) | Explains blank sizes |
| Installs | whole number | Minimum installs from the store band ("10,000+" → 10,000) |
| Type | text | Free / Paid |
| Price_USD | decimal | Price in US dollars |
| Content_Rating | text | Everyone, Teen, Mature 17+, Everyone 10+, Adults only 18+, Unrated |
| Genres, Primary_Genre, Secondary_Genre | text | Genre text, split on ";" |
| Last_Updated | date | Date of the last update |
| Current_Ver, Android_Ver | text | App version / minimum Android version ("Unknown" if missing) |

**Most important fields for the analysis:** Category, Rating, Reviews, Installs, Type, Price_USD, Content_Rating, Size_MB and Last_Updated.

## 4. Data cleaning and preparation (Task 1)

Cleaning was done in **Microsoft Excel and Power Query**. The original data is kept untouched in a `Raw_Data` sheet, and every step is a refreshable Power Query step (script: [`documentation/PowerQuery_Clean_GooglePlay.m`](../documentation/PowerQuery_Clean_GooglePlay.m)). Full details are in [`documentation/data_cleaning.md`](../documentation/data_cleaning.md).

| Issue found | Treatment | Result |
|---|---|---|
| **1,484 cells holding the text "NaN"**, plus 3 empty cells (1,487 missing in total) | Converted to real blanks | COUNTBLANK and AVERAGE now treat them correctly |
| **483 exact duplicate rows** | Removed | 10,358 rows |
| **1 corrupted row** (values shifted one column: Rating = 19, Installs = "Free") | Removed: the true category can't be recovered | 10,357 rows |
| **613 repeat snapshots** (same App + Category, scraped at different times) | Kept the row with the most reviews | 9,744 rows |
| Numbers stored as text: `"10,000+"`, `"$4.99"`, `"19M"`, `"201k"`, `"January 7, 2018"` | Converted to whole numbers, currency, MB (kB ÷ 1024) and dates | Correct data types |
| Missing ratings (1,464 after de-duplication) | **Kept blank**: filling 15% of apps with an average would invent data | Excluded from averages |
| Missing Type (1), Current/Android version (10) | Type from price (= Free); versions → "Unknown" | 0 blanks |
| Inconsistent text: category codes, `Education;Education`, a trailing space | Relabelled, de-duplicated, TRIM/CLEAN | Consistent labels |

| Metric | Before | After |
|---|---|---|
| Rows | 10,841 | 9,744 |
| Columns | 13 | 16 (added a size flag and Primary/Secondary genre) |
| Missing cells | 1,487 | 1,464 (deliberate: unrated apps) |
| Duplicate records | 1,096 | 0 |
| Invalid / inconsistent cells | 59 | 0 |

The final notebook **re-verifies** the cleaned file (section 4 of the notebook): 0 duplicate rows, 0 duplicate App + Category pairs, 0 ratings outside 1–5, 0 negative prices, 0 Free/Paid–price conflicts. The only blanks are the 1,464 unrated apps and the 1,250 apps whose size varies with device.

## 5. Exploratory data analysis

### 5.1 Headline KPIs
| KPI | Value |
|---|---|
| Total apps (listings) | 9,744 |
| Average rating (rated apps) | 4.17 (median 4.3) |
| Total installs (minimum) | 79,987,738,427 ≈ **80.0bn** |
| Total reviews | 2,320,536,057 ≈ **2.32bn** |
| Free / Paid apps | 8,987 / 757 (7.8% paid) |
| Median price of paid apps | $2.99 (mean $14.02) |

### 5.2 Category analysis: supply vs demand
![Category supply vs demand](../visualizations/charts/01_category_supply_vs_demand.png)

- **Family** is the most crowded category (1,909 apps, 19.6%) but takes only 11.1% of installs (4.7M installs per app).
- **Game** leads total installs (17.5% of installs from 9.9% of apps).
- **Communication** has the highest installs per app: **34.9M**, from only 316 apps (3.2% of apps, 13.8% of installs). It is followed by Video Players (24.0M), Social (23.0M) and Entertainment (20.7M).

### 5.3 Ratings and reviews
![Rating distribution](../visualizations/charts/02_rating_distribution.png)

- 8,280 apps are rated. The median is **4.3**, **76.9%** score 4.0 or more, 31.2% score 4.5 or more, and only 3.4% are below 3.0.
- 1,464 apps (15.0%) are unrated, including all 593 apps with zero reviews.
- Category averages fall in a narrow band, from **3.97 (Dating)** to **4.44 (Events)**:

![Average rating by category](../visualizations/charts/07_avg_rating_by_category.png)

### 5.4 Install distribution
![Install concentration](../visualizations/charts/04_install_concentration.png)

| Install group | Share of apps | Share of installs |
|---|---|---|
| Under 1M installs | 64.4% | 0.5% |
| 1M–99M installs | 33.0% | 30.9% |
| 100M+ installs (252 apps) | 2.6% | **68.6%** |

### 5.5 Free vs paid applications
![Free vs paid](../visualizations/charts/03_free_vs_paid.png)

- 92.2% of apps are free, and they capture **99.93% of installs**.
- Median installs are 100,000 for a free app vs 1,000 for a paid app.
- Paid apps are rated slightly higher on average (4.26 vs 4.17).

### 5.6 Pricing patterns (757 paid apps)
![Paid price bands](../visualizations/charts/05_paid_price_bands.png)

| Price band | Apps | Share of paid | Avg rating | Median installs |
|---|---|---|---|---|
| Under $1 | 145 | 19.2% | 4.30 | 500 |
| $1–1.99 | 135 | 17.8% | 4.29 | 1,000 |
| **$2–4.99** | **317** | **41.9%** | 4.27 | **5,000** |
| $5–9.99 | 85 | 11.2% | 4.22 | 1,000 |
| $10–19.99 | 36 | 4.8% | 4.27 | 1,000 |
| $20–99.99 | 19 | 2.5% | 4.17 | 100 |
| $100+ | 20 | 2.6% | 3.87 | 3,000 |

16 of the 20 apps priced above $100 have "rich" or "rico" in their name ("I am rich"-style novelty apps). They are genuine records, but outliers.

### 5.7 Content ratings
![Content rating](../visualizations/charts/06_content_rating.png)

Everyone 81.6% · Teen 10.8% (average rating 4.23) · Mature 17+ 4.0% · Everyone 10+ 3.4% · Adults only 18+ and Unrated: 5 apps in total.

### 5.8 App size and update recency
![Size vs installs](../visualizations/charts/08_size_vs_installs.png)

- Median installs rise with size: 5,000 (under 5 MB) → 100,000 (20–50 MB) → 1,000,000 (50–100 MB). The 100 MB+ band has only 14 apps, so treat it with care.
- **"Varies with device" apps** (typically large publishers shipping device-specific builds) are 12.8% of apps but **57.4% of installs**.
- **65.3%** of apps were last updated in 2018 (the collection year) and average 4.23, vs 4.09 for 2017 and 4.04 for 2016.

### 5.9 Correlation
![Correlation heatmap](../visualizations/charts/09_correlation_heatmap.png)

Spearman (rank) correlation is used because the data is extremely skewed. Reviews and installs move together almost perfectly (**0.97**; Pearson only 0.61 because of outliers). Rating barely relates to installs (**0.03**). Price is negatively related to installs (−0.23).

## 6. Interactive dashboard (Task 3)

**File:** [`dashboard/Google_Play_Store_Dashboard.html`](../dashboard/Google_Play_Store_Dashboard.html). This is a self-contained HTML dashboard built with Plotly.js; it is **not a Power BI .pbix file**.

**How to open:** download the file and double-click it, or use the GitHub Pages link in the README once Pages is enabled. It needs no installation and no internet.

| Element | Details |
|---|---|
| Pages | **Overview** · **Ratings & Category Analysis** |
| KPI cards | Total Apps, Average Rating, Total Installs, Total Reviews, Free Apps, Paid Apps · Rated Apps, Paid Apps %, Median Price (Paid) |
| Charts | Top 10 categories by apps; Free vs Paid (donut); Content rating (donut); Top 10 apps by installs; Rating distribution; Average rating by category; Installs by category; Paid apps by price band; App size distribution; Average rating by content rating; Average rating Free vs Paid |
| Table | Category Performance (apps, average rating, installs, install share, median installs, paid %), sortable |
| Filters | Category (multi-select), Free/Paid, Content Rating, Rating range, Min Android Version, plus a Reset button |
| Interactions | Click a bar or donut slice to filter the whole dashboard. Hover tooltips on every chart |

Tested filter results: Paid → 757 apps / 4.26; Game → 960 apps / 4.25 / 14.0bn installs; Communication → 316 apps / 4.12 / 11.0bn installs.

| Overview | Ratings & Category Analysis |
|---|---|
| ![](../dashboard/screenshots/01_overview.png) | ![](../dashboard/screenshots/02_ratings_category_analysis.png) |

## 7. Key business insights

### Insight 1: The market is free-first
- **Discovered:** 92.2% of apps are free and they take **99.93%** of installs. A typical free app reaches 100,000+ installs vs 1,000+ for paid (100×), yet paid apps rate slightly higher (4.26 vs 4.17).
- **Evidence:** section 5.5; dashboard *Free vs Paid* donut and Free/Paid filter.
- **Why it matters:** an upfront price is the biggest barrier to reach, regardless of quality. Revenue models should lean on ads, subscriptions or in-app purchases.

### Insight 2: Popularity is winner-takes-most
- **Discovered:** 252 apps (2.6%) with 100M+ installs take **68.6%** of all installs, while 64.4% of apps (under 1M installs) share just **0.5%**.
- **Evidence:** section 5.4.
- **Why it matters:** averages are misleading in this market. Forecasts and budgets should use medians, and new entrants must plan for a long tail.

### Insight 3: Crowded categories are not the most valuable
- **Discovered:** Family holds 19.6% of apps but 11.1% of installs (4.7M installs per app). Communication holds 3.2% of apps but 13.8% of installs (**34.9M per app**, the highest). Video Players, Social and Entertainment follow.
- **Evidence:** section 5.2; dashboard *Installs by Category* and *Category Performance* table.
- **Why it matters:** this guides category selection and ad spend towards high demand per app, and away from saturation.

### Insight 4: Ratings don't separate winners; reviews do
- **Discovered:** the median rating is 4.3 and 76.9% of rated apps score 4.0 or more. Categories span only 3.97–4.44. Rating vs installs correlation is **0.03**, while reviews vs installs is **0.97**.
- **Evidence:** sections 5.3 and 5.9.
- **Why it matters:** a 4.0 rating is below the typical app. Benchmark ratings within the category, and use review volume (engagement) as the KPI that tracks growth.

### Insight 5: Paid pricing clusters at $2–4.99
- **Discovered:** 41.9% of paid apps cost $2–4.99, the band with the highest median installs (5,000). The median price is $2.99. The $100+ band has the lowest average rating (3.87) and consists mostly of novelty apps.
- **Evidence:** section 5.6; dashboard *Pricing Analysis* chart.
- **Why it matters:** it gives a realistic, data-backed price range for paid apps and shows why extreme prices must be excluded from pricing models.

### Insight 6: Feature-rich apps reach more users
- **Discovered:** median installs rise from 5,000 (under 5 MB) to 1,000,000 (50–100 MB). "Varies with device" apps are 12.8% of apps but 57.4% of installs.
- **Evidence:** section 5.8; dashboard *App Size Distribution*.
- **Why it matters:** the most installed apps are substantial products from large publishers. Small utility apps are numerous but mostly niche.

### Insight 7: A general audience, and maintenance goes with quality
- **Discovered:** 81.6% of apps are rated *Everyone*. 65.3% were updated in 2018 and average 4.23, vs 4.09 (2017) and 4.04 (2016).
- **Evidence:** sections 5.7 and 5.8.
- **Why it matters:** the store serves a broad audience, and actively maintained apps are rated higher. This is an association, not proof of cause.

## 8. Business recommendations

| # | Recommendation | Based on |
|---|---|---|
| 1 | **Launch free and monetise later** (ads, subscriptions, in-app purchases). Reserve upfront pricing for niche professional tools. | Insight 1 |
| 2 | **If charging upfront, price at $0.99–$4.99**, and test $2–4.99 first. Avoid premium pricing without clear proof of value. | Insight 5 |
| 3 | **Prioritise high-demand-per-app categories** (Communication, Video Players, Social, Entertainment). Enter crowded ones (Family, Tools) only with clear differentiation. | Insight 3 |
| 4 | **Measure success by engagement:** track review volume and installs, and benchmark ratings against the category average rather than a fixed "4.0 is good" rule. | Insight 4 |
| 5 | **Budget for the long tail:** plan with median outcomes (most apps stay under 1M installs), not averages inflated by a few giants. | Insight 2 |
| 6 | **Ship regular updates** and treat maintenance as part of the product roadmap. | Insight 7 |
| 7 | **Target a broad audience** (an *Everyone* rating) unless the product is deliberately niche. | Insight 7 |

## 9. Conclusion

The project took a raw, messy scraped file through cleaning (Excel and Power Query), statistical exploration (Python), an interactive dashboard (HTML/Plotly.js) and business recommendations. The 2018 Play Store was **free-first, highly concentrated and ratings-saturated**. The clearest opportunities are categories with high demand per app, low price points and sustained user engagement.

**Learning outcomes**
- Data quality comes first: hidden "NaN" text, column-shifted rows and repeat snapshots would have distorted every later number.
- A repeated name is not always a duplicate; decisions need evidence (App + Category snapshots vs different apps).
- Skewed data needs medians, log scales and rank (Spearman) correlation.
- Dashboards are only as good as their measures: tie-breaking in Top N, filter behaviour and blank handling all matter.
- Insights must be translated into decisions, with honest caveats.

## 10. Limitations and assumptions

1. **Snapshot from 2018**: the market has changed since. Findings describe that period.
2. **Installs are lower-bound bands** ("1,000,000+"), so totals, medians and shares are approximate.
3. **No unique app ID**: 85 app names appear in two categories. Totals are at listing level (80.0bn installs; 75.3bn if each name is counted once).
4. **Unrated apps (15.0%)** are excluded from rating averages rather than imputed.
5. **Near-duplicates** were resolved by keeping the most-reviewed snapshot per App + Category. This assumes that snapshot is the latest.
6. **Correlation ≠ causation**: associations such as update recency and rating cannot prove cause and effect.
7. **Scraped data** may contain errors that validation rules could not detect. Small groups (e.g. 14 apps over 100 MB, 5 Adults-only/Unrated apps) should not be over-interpreted.
