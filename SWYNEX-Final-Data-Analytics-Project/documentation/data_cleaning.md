# Data Cleaning & Preparation (Task 1)

**Tools:** Microsoft Excel and Power Query (no code).
**Full Task 1 project:** https://github.com/v32036195-byte/SWYNEX-Data-Cleaning-Preparation (workbook `SWYNEX_Data_Cleaning.xlsx` with sheets Raw_Data, Cleaned_Data, Data_Quality and Cleaning_Summary)
**Power Query script:** [`PowerQuery_Clean_GooglePlay.m`](PowerQuery_Clean_GooglePlay.m). It reads the Excel table `tbl_Raw`, so it is refreshable with **Data > Refresh All**.

## 1. Raw data profile

`googleplaystore.csv`: 10,841 rows × 13 columns, with every value imported as text so nothing changed silently.

| Problem | Count | Example |
|---|---|---|
| Missing values hidden as the text "NaN" | 1,484 cells | Rating = `NaN` (COUNTBLANK cannot see it) |
| Genuinely empty cells | 3 | Content Rating, Current Ver, Android Ver |
| Exact duplicate rows | 483 | Same 13 values twice |
| Repeat snapshots of the same App + Category | 613 (after exact duplicates were removed) | Same app scraped twice with different review counts |
| Corrupted, column-shifted row | 1 | *Life Made WI-Fi Touchscreen Photo Frame*: Category `1.9`, Rating `19`, Installs `Free` |
| Numbers / dates stored as text | 6 columns | `10,000+`, `$4.99`, `19M`, `201k`, `January 7, 2018` |
| Inconsistent text | 33 category codes, 50 `Education;Education` genres, 1 trailing space | `ART_AND_DESIGN` |

## 2. Cleaning steps (in order)

| # | Step | Excel / Power Query feature | Why |
|---|---|---|---|
| 1 | Import CSV as text into `tbl_Raw` (kept unchanged) | Get Data > From Text/CSV, Format as Table | Audit trail |
| 2 | Profile all columns | View > Column quality / distribution / profile | Find hidden "NaN" and odd values |
| 3 | Remove 483 exact duplicates | Remove Duplicates (`Table.Distinct`) | Same record twice adds nothing |
| 4 | Remove 1 corrupted row | Row filter | Its true category can't be recovered |
| 5 | "NaN" and empty → null | Replace Values | Real blanks for COUNTBLANK and AVERAGE |
| 6 | TRIM + CLEAN all text | Format > Trim / Clean | Remove stray spaces and characters |
| 7 | Relabel categories (`ART_AND_DESIGN` → *Art & Design*) | Replace Values + Capitalize Each Word | Readable, consistent labels |
| 8 | Fix `Education;Education` → `Education` | Replace Values | Repeated genre token |
| 9 | Fill 1 missing Type as *Free* (its price is 0) | Conditional Column | Derived from another column |
| 10 | Convert Rating, Reviews, Installs, Price, Size, Last Updated | Change Type (Using Locale: English US), SUBSTITUTE/Replace | Correct numeric and date types |
| 11 | Size → `Size_MB` (kB ÷ 1024) + `Size_Varies_With_Device` flag | Custom Column | One unit, with no information lost |
| 12 | Missing versions → "Unknown" (10 cells) | Replace Values | Can't be inferred |
| 13 | Keep the most-reviewed row per App + Category (613 removed) | Group By | Latest snapshot of the same listing |
| 14 | Split Genres → Primary / Secondary genre | Split Column by Delimiter | Easier analysis |

## 3. Decisions not taken (and why)

- **Rows with a missing rating were not deleted** (that would drop 15% of apps) **and not filled with an average** (that would invent data). They stay blank and are ignored by AVERAGE.
- **Apps with the same name in different categories were kept** (85 names). There is no unique app ID to prove they are the same app, and some are clearly different apps (for example, two unrelated "Calculator" apps).

## 4. Results

| Metric | Before | After |
|---|---|---|
| Rows | 10,841 | 9,744 |
| Columns | 13 | 16 |
| Missing cells | 1,487 | 1,464 (unrated apps, deliberate) |
| Duplicate records | 1,096 | 0 |
| Invalid / inconsistent cells | 59 | 0 |

The final notebook (`notebooks/SWYNEX_Final_Analysis.ipynb`, section 4) re-checks the cleaned file independently, and every validity check returns 0.
