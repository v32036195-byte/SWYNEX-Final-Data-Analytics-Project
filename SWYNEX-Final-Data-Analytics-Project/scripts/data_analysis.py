"""
SWYNEX Final Data Analytics Project – reusable analysis functions.

Used by notebooks/SWYNEX_Final_Analysis.ipynb, and can also be run on its own:

    python scripts/data_analysis.py

Running it prints the key metrics and regenerates every chart in visualizations/charts/.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

if __name__ == "__main__":
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "cleaned_googleplaystore.csv"
CHART_DIR = ROOT / "visualizations" / "charts"

# Colour-blind-safe palette (validated): blue for the main series, orange for the comparison series
BLUE, ORANGE, GREY, INK = "#257de0", "#f47230", "#9c9c9c", "#191919"


# --------------------------------------------------------------------------- data
def load_data(path=DATA_PATH):
    """Load the cleaned Task 1 dataset and add the helper columns used in the analysis."""
    df = pd.read_csv(path, parse_dates=["Last_Updated"])
    df["Size_Band"] = pd.cut(
        df["Size_MB"], [0, 5, 10, 20, 50, 100, np.inf], right=False,
        labels=["Under 5 MB", "5-10 MB", "10-20 MB", "20-50 MB", "50-100 MB", "100 MB+"],
    ).astype(object)
    df.loc[df["Size_MB"].isna(), "Size_Band"] = "Varies with device"
    p = df["Price_USD"]
    df["Price_Band"] = np.select(
        [df["Type"] == "Free", p < 1, p < 2, p < 5, p < 10, p < 20, p < 100],
        ["Free", "Under $1", "$1-1.99", "$2-4.99", "$5-9.99", "$10-19.99", "$20-99.99"], "$100+")
    df["Install_Group"] = np.select(
        [df["Installs"] >= 100_000_000, df["Installs"] >= 1_000_000],
        ["100M+ installs", "1M-99M installs"], "Under 1M installs")
    return df


SIZE_ORDER = ["Under 5 MB", "5-10 MB", "10-20 MB", "20-50 MB", "50-100 MB", "100 MB+", "Varies with device"]
PRICE_ORDER = ["Under $1", "$1-1.99", "$2-4.99", "$5-9.99", "$10-19.99", "$20-99.99", "$100+"]
GROUP_ORDER = ["Under 1M installs", "1M-99M installs", "100M+ installs"]


def quality_checks(df):
    """Re-verify the Task 1 cleaning: every value should be 0 except the expected blanks."""
    return pd.Series({
        "Rows": len(df),
        "Columns (incl. helper columns)": df.shape[1],
        "Exact duplicate rows": int(df.duplicated().sum()),
        "Duplicate App + Category pairs": int(df.duplicated(["App", "Category"]).sum()),
        "Missing Rating (unrated apps, kept)": int(df["Rating"].isna().sum()),
        "Missing Size_MB (size varies with device)": int(df["Size_MB"].isna().sum()),
        "Missing values in other columns": int(df.drop(columns=["Rating", "Size_MB"]).isna().sum().sum()),
        "Rating outside 1-5": int(((df["Rating"] < 1) | (df["Rating"] > 5)).sum()),
        "Negative price": int((df["Price_USD"] < 0).sum()),
        "Type not Free/Paid": int((~df["Type"].isin(["Free", "Paid"])).sum()),
        "Free with price > 0 or Paid with price 0": int((((df["Type"] == "Free") & (df["Price_USD"] > 0)) |
                                                       ((df["Type"] == "Paid") & (df["Price_USD"] == 0))).sum()),
    })


def kpis(df):
    """Headline KPIs – the same definitions as the dashboard cards."""
    paid = df[df["Type"] == "Paid"]
    return pd.Series({
        "Total Apps": len(df),
        "Distinct App Names": df["App"].nunique(),
        "Categories": df["Category"].nunique(),
        "Average Rating": round(df["Rating"].mean(), 2),
        "Median Rating": df["Rating"].median(),
        "Rated Apps": int(df["Rating"].notna().sum()),
        "Total Installs": int(df["Installs"].sum()),
        "Total Reviews": int(df["Reviews"].sum()),
        "Free Apps": int((df["Type"] == "Free").sum()),
        "Paid Apps": len(paid),
        "Paid Apps %": round(len(paid) / len(df) * 100, 1),
        "Median Price (Paid)": paid["Price_USD"].median(),
        "Mean Price (Paid)": round(paid["Price_USD"].mean(), 2),
    }, dtype=object)


def category_summary(df):
    g = df.groupby("Category").agg(
        apps=("App", "size"), avg_rating=("Rating", "mean"), total_installs=("Installs", "sum"),
        median_installs=("Installs", "median"), total_reviews=("Reviews", "sum"),
        paid_apps=("Type", lambda s: (s == "Paid").sum()))
    g["share_of_apps_%"] = g["apps"] / g["apps"].sum() * 100
    g["share_of_installs_%"] = g["total_installs"] / g["total_installs"].sum() * 100
    g["installs_per_app"] = g["total_installs"] / g["apps"]
    return g.sort_values("total_installs", ascending=False)


def type_summary(df):
    g = df.groupby("Type").agg(apps=("App", "size"), avg_rating=("Rating", "mean"),
                               median_installs=("Installs", "median"), total_installs=("Installs", "sum"))
    g["share_of_apps_%"] = g["apps"] / len(df) * 100
    g["share_of_installs_%"] = g["total_installs"] / df["Installs"].sum() * 100
    return g


def concentration(df):
    g = df.groupby("Install_Group").agg(apps=("App", "size"), installs=("Installs", "sum")).reindex(GROUP_ORDER)
    g["share_of_apps_%"] = g["apps"] / len(df) * 100
    g["share_of_installs_%"] = g["installs"] / df["Installs"].sum() * 100
    return g


def content_rating_summary(df):
    g = df.groupby("Content_Rating").agg(apps=("App", "size"), avg_rating=("Rating", "mean"))
    g["share_%"] = g["apps"] / len(df) * 100
    return g.sort_values("apps", ascending=False)


def size_summary(df):
    g = df.groupby("Size_Band").agg(apps=("App", "size"), median_installs=("Installs", "median"),
                                    total_installs=("Installs", "sum"), avg_rating=("Rating", "mean")).reindex(SIZE_ORDER)
    g["share_of_apps_%"] = g["apps"] / len(df) * 100
    g["share_of_installs_%"] = g["total_installs"] / df["Installs"].sum() * 100
    return g


def price_summary(df):
    paid = df[df["Type"] == "Paid"]
    g = paid.groupby("Price_Band").agg(apps=("App", "size"), avg_rating=("Rating", "mean"),
                                       median_installs=("Installs", "median")).reindex(PRICE_ORDER)
    g["share_of_paid_%"] = g["apps"] / len(paid) * 100
    return g


def rating_summary(df):
    r = df["Rating"].dropna()
    return pd.Series({
        "Rated apps": len(r), "Mean": round(r.mean(), 2), "Median": r.median(),
        "Share rated >= 4.0 (%)": round((r >= 4).mean() * 100, 1),
        "Share rated >= 4.5 (%)": round((r >= 4.5).mean() * 100, 1),
        "Share rated < 3.0 (%)": round((r < 3).mean() * 100, 1),
        "Unrated apps": int(df["Rating"].isna().sum()),
        "Unrated apps with 0 reviews": int((df["Rating"].isna() & (df["Reviews"] == 0)).sum()),
    }, dtype=object)


def recency_summary(df):
    g = df.groupby(df["Last_Updated"].dt.year).agg(apps=("App", "size"), avg_rating=("Rating", "mean"))
    g.index.name = "Update_Year"
    g["share_%"] = g["apps"] / len(df) * 100
    return g


def correlations(df, method="spearman"):
    return df[["Rating", "Reviews", "Installs", "Size_MB", "Price_USD"]].corr(method=method)


# --------------------------------------------------------------------------- charts
def _style():
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 150, "savefig.bbox": "tight",
                         "axes.titleweight": "bold", "axes.titlesize": 13, "axes.edgecolor": "#cccccc",
                         "grid.color": "#ececec", "axes.spines.top": False, "axes.spines.right": False})


def _save(fig, name, out_dir, show):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / name)
    if show:
        plt.show()
    else:
        plt.close(fig)
    return out_dir / name


def chart_category_supply_vs_demand(df, out_dir=CHART_DIR, show=False):
    c = category_summary(df).head(10).iloc[::-1]
    y = np.arange(len(c))
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(y + 0.2, c["share_of_installs_%"], height=0.38, color=BLUE, label="Share of installs")
    ax.barh(y - 0.2, c["share_of_apps_%"], height=0.38, color=ORANGE, label="Share of apps")
    for yi, (a, i) in enumerate(zip(c["share_of_apps_%"], c["share_of_installs_%"])):
        ax.text(i + 0.3, yi + 0.2, f"{i:.1f}%", va="center", fontsize=9)
        ax.text(a + 0.3, yi - 0.2, f"{a:.1f}%", va="center", fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels(c.index)
    ax.set_xlabel("% of all apps / % of all installs")
    ax.set_title("Top 10 categories by installs: share of installs vs share of apps")
    ax.legend(loc="lower right", frameon=False)
    ax.grid(axis="y", visible=False)
    return _save(fig, "01_category_supply_vs_demand.png", out_dir, show)


def chart_rating_distribution(df, out_dir=CHART_DIR, show=False):
    r = df["Rating"].dropna()
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.hist(r, bins=np.arange(1, 5.1, 0.1), color=BLUE, edgecolor="white")
    ax.axvline(r.median(), color=INK, ls="--", lw=1.5)
    ax.text(r.median() - 0.05, ax.get_ylim()[1] * 0.92, f"median {r.median():.1f}", ha="right")
    ax.set(title=f"Distribution of app ratings ({len(r):,} rated apps)", xlabel="Rating", ylabel="Number of apps")
    return _save(fig, "02_rating_distribution.png", out_dir, show)


def chart_free_vs_paid(df, out_dir=CHART_DIR, show=False):
    t = type_summary(df)
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.2))
    for ax, (col, title, fmt) in zip(axes, [("share_of_apps_%", "Share of apps (%)", "{:.1f}%"),
                                           ("share_of_installs_%", "Share of installs (%)", "{:.2f}%"),
                                           ("avg_rating", "Average rating", "{:.2f}")]):
        bars = ax.bar(t.index, t[col], color=[BLUE, ORANGE], width=0.6)
        ax.bar_label(bars, labels=[fmt.format(v) for v in t[col]], padding=3)
        ax.set_title(title)
        ax.set_ylim(0, (5.4 if col == "avg_rating" else t[col].max() * 1.18))
    fig.suptitle("Free vs paid apps", fontweight="bold", fontsize=14)
    fig.tight_layout()
    return _save(fig, "03_free_vs_paid.png", out_dir, show)


def chart_install_concentration(df, out_dir=CHART_DIR, show=False):
    c = concentration(df)
    x = np.arange(len(c))
    fig, ax = plt.subplots(figsize=(9, 4.8))
    b1 = ax.bar(x - 0.2, c["share_of_apps_%"], width=0.38, color=ORANGE, label="Share of apps")
    b2 = ax.bar(x + 0.2, c["share_of_installs_%"], width=0.38, color=BLUE, label="Share of installs")
    ax.bar_label(b1, labels=[f"{v:.1f}%" for v in c["share_of_apps_%"]], padding=3)
    ax.bar_label(b2, labels=[f"{v:.1f}%" for v in c["share_of_installs_%"]], padding=3)
    ax.set_xticks(x)
    ax.set_xticklabels(c.index)
    ax.set_ylim(0, 105)
    ax.set_ylabel("%")
    ax.set_title("Popularity is concentrated: share of apps vs share of installs")
    ax.legend(frameon=False)
    return _save(fig, "04_install_concentration.png", out_dir, show)


def chart_price_bands(df, out_dir=CHART_DIR, show=False):
    p = price_summary(df)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    bars = ax.bar(p.index, p["apps"], color=ORANGE, edgecolor="white")
    ax.bar_label(bars, labels=[f"{a} ({s:.0f}%)" for a, s in zip(p["apps"], p["share_of_paid_%"])], padding=3)
    ax.set_ylim(0, p["apps"].max() * 1.18)
    ax.set(title=f"Paid apps by price band ({int(p['apps'].sum())} paid apps)", xlabel="Price band (USD)", ylabel="Number of apps")
    return _save(fig, "05_paid_price_bands.png", out_dir, show)


def chart_content_rating(df, out_dir=CHART_DIR, show=False):
    c = content_rating_summary(df).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    bars = ax.barh(c.index, c["apps"], color=BLUE, height=0.65)
    ax.bar_label(bars, labels=[f"{a:,} ({s:.1f}%) · avg rating {r:.2f}" if s >= 1 else f"{a:,} ({s:.2f}%) · avg rating {r:.2f}" for a, s, r in zip(c["apps"], c["share_%"], c["avg_rating"])], padding=4)
    ax.set_xlim(0, c["apps"].max() * 1.6)
    ax.set(title="Apps by content rating", xlabel="Number of apps", ylabel="")
    ax.grid(axis="y", visible=False)
    return _save(fig, "06_content_rating.png", out_dir, show)


def chart_avg_rating_by_category(df, out_dir=CHART_DIR, show=False):
    c = category_summary(df).sort_values("avg_rating")
    overall = df["Rating"].mean()
    fig, ax = plt.subplots(figsize=(9, 9))
    ax.barh(c.index, c["avg_rating"], color=BLUE, height=0.7)
    ax.axvline(overall, color=ORANGE, lw=2, ls="--")
    ax.text(overall + 0.01, -1.3, f"all apps {overall:.2f}")
    ax.set_xlim(3.8, 4.5)
    ax.set(title="Average rating by category (axis starts at 3.8)", xlabel="Average rating", ylabel="")
    ax.grid(axis="y", visible=False)
    return _save(fig, "07_avg_rating_by_category.png", out_dir, show)


def chart_size_vs_installs(df, out_dir=CHART_DIR, show=False):
    s = size_summary(df)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    labels = [l.replace(" with device", "") for l in s.index]
    b = axes[0].bar(labels, s["median_installs"], color=[BLUE] * 6 + [GREY])
    axes[0].bar_label(b, labels=[f"{v:,.0f}" for v in s["median_installs"]], padding=3, fontsize=8)
    axes[0].set_yscale("log")
    axes[0].set(title="Median installs by app size (log scale)", ylabel="Median installs")
    axes[0].tick_params(axis="x", rotation=30)
    b = axes[1].bar(labels, s["share_of_installs_%"], color=[BLUE] * 6 + [GREY])
    axes[1].bar_label(b, labels=[f"{v:.1f}%" for v in s["share_of_installs_%"]], padding=3, fontsize=8)
    axes[1].set(title="Share of all installs by app size", ylabel="% of installs")
    axes[1].set_ylim(0, s["share_of_installs_%"].max() * 1.18)
    axes[1].tick_params(axis="x", rotation=30)
    fig.tight_layout()
    return _save(fig, "08_size_vs_installs.png", out_dir, show)


def chart_correlation(df, out_dir=CHART_DIR, show=False):
    cmap = sns.blend_palette([ORANGE, "#efefef", BLUE], as_cmap=True)
    fig, ax = plt.subplots(figsize=(7, 5.5))
    sns.heatmap(correlations(df), annot=True, fmt=".2f", cmap=cmap, vmin=-1, vmax=1, center=0,
                linewidths=2, linecolor="white", square=True, cbar_kws={"label": "Spearman correlation"}, ax=ax)
    ax.set_title("Correlation between numeric columns (Spearman)")
    return _save(fig, "09_correlation_heatmap.png", out_dir, show)


ALL_CHARTS = [chart_category_supply_vs_demand, chart_rating_distribution, chart_free_vs_paid,
              chart_install_concentration, chart_price_bands, chart_content_rating,
              chart_avg_rating_by_category, chart_size_vs_installs, chart_correlation]


def make_all_charts(df, out_dir=CHART_DIR, show=False):
    _style()
    return [f(df, out_dir, show) for f in ALL_CHARTS]


if __name__ == "__main__":
    data = load_data()
    pd.set_option("display.width", 140)
    print("=== Data quality checks ===\n", quality_checks(data).to_string(), sep="")
    print("\n=== KPIs ===\n", kpis(data).to_string(), sep="")
    print("\n=== Rating summary ===\n", rating_summary(data).to_string(), sep="")
    print("\n=== Install concentration ===\n", concentration(data).round(1).to_string(), sep="")
    for path in make_all_charts(data):
        print("Saved", path.relative_to(ROOT))
