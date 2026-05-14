"""
analysis.py
Customer Shopping Behavior Analytics — full EDA & KPI computation.
Generates charts saved to /outputs/charts/ and prints a KPI summary.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os, warnings

warnings.filterwarnings("ignore")

# ── PATHS ────────────────────────────────────────────────────────────────────
BASE        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR    = os.path.join(BASE, "data")
OUTPUT_DIR  = os.path.join(BASE, "outputs", "charts")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── STYLE ─────────────────────────────────────────────────────────────────────
PALETTE  = ["#2563EB","#10B981","#F59E0B","#EF4444","#8B5CF6","#EC4899","#14B8A6","#F97316"]
BG       = "#0F172A"
CARD     = "#1E293B"
TEXT     = "#F1F5F9"
GRID     = "#334155"

def set_dark_style():
    plt.rcParams.update({
        "figure.facecolor":  BG,
        "axes.facecolor":    CARD,
        "axes.edgecolor":    GRID,
        "axes.labelcolor":   TEXT,
        "xtick.color":       TEXT,
        "ytick.color":       TEXT,
        "text.color":        TEXT,
        "grid.color":        GRID,
        "grid.linewidth":    0.5,
        "axes.grid":         True,
        "font.family":       "DejaVu Sans",
        "axes.titlesize":    13,
        "axes.labelsize":    11,
    })

# ── LOAD DATA ─────────────────────────────────────────────────────────────────
def load_data():
    customers   = pd.read_csv(f"{DATA_DIR}/customers.csv", parse_dates=["registration_date"])
    products    = pd.read_csv(f"{DATA_DIR}/products.csv")
    orders      = pd.read_csv(f"{DATA_DIR}/orders.csv",    parse_dates=["order_date"])
    order_items = pd.read_csv(f"{DATA_DIR}/order_items.csv")
    return customers, products, orders, order_items

# ── KPIs ──────────────────────────────────────────────────────────────────────
def compute_kpis(orders, order_items, customers):
    completed = orders[orders["status"] == "Completed"]

    total_revenue    = completed["total_amount"].sum()
    total_orders     = len(completed)
    unique_customers = completed["customer_id"].nunique()
    aov              = total_revenue / total_orders
    avg_items_order  = order_items[order_items["order_id"].isin(completed["order_id"])]["quantity"].mean()

    # Repeat purchase rate
    orders_per_cust  = completed.groupby("customer_id")["order_id"].nunique()
    repeat_rate      = (orders_per_cust > 1).mean() * 100

    # Churn estimate (no order in last 90 days)
    last_order       = completed.groupby("customer_id")["order_date"].max()
    cutoff           = completed["order_date"].max() - pd.Timedelta(days=90)
    churn_rate       = (last_order < cutoff).mean() * 100

    print("\n" + "="*55)
    print("  📊  CUSTOMER SHOPPING ANALYTICS — KPI SUMMARY")
    print("="*55)
    print(f"  Total Revenue         : ${total_revenue:>12,.2f}")
    print(f"  Total Orders          : {total_orders:>12,}")
    print(f"  Unique Customers      : {unique_customers:>12,}")
    print(f"  Average Order Value   : ${aov:>12,.2f}")
    print(f"  Avg Items / Order     : {avg_items_order:>12.2f}")
    print(f"  Repeat Purchase Rate  : {repeat_rate:>11.1f}%")
    print(f"  Estimated Churn Rate  : {churn_rate:>11.1f}%")
    print("="*55 + "\n")
    return {"total_revenue": total_revenue, "total_orders": total_orders,
            "unique_customers": unique_customers, "aov": aov,
            "repeat_rate": repeat_rate, "churn_rate": churn_rate}

# ── CHART 1 — Monthly Revenue Trend ──────────────────────────────────────────
def chart_monthly_revenue(orders):
    set_dark_style()
    completed = orders[orders["status"] == "Completed"].copy()
    completed["ym"] = completed["order_date"].dt.to_period("M").astype(str)
    monthly  = completed.groupby("ym")["total_amount"].sum().reset_index()
    monthly["rolling_3"] = monthly["total_amount"].rolling(3, min_periods=1).mean()

    fig, ax = plt.subplots(figsize=(14, 5))
    ax.fill_between(range(len(monthly)), monthly["total_amount"], alpha=0.25, color=PALETTE[0])
    ax.plot(range(len(monthly)), monthly["total_amount"], color=PALETTE[0], lw=2, label="Monthly Revenue")
    ax.plot(range(len(monthly)), monthly["rolling_3"],   color=PALETTE[1], lw=2, ls="--", label="3-Month Rolling Avg")
    ax.set_xticks(range(len(monthly)))
    ax.set_xticklabels(monthly["ym"], rotation=45, ha="right", fontsize=8)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Monthly Revenue Trend (Completed Orders)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/01_monthly_revenue_trend.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✔ Saved: 01_monthly_revenue_trend.png")

# ── CHART 2 — Revenue by Category ────────────────────────────────────────────
def chart_category_revenue(orders, order_items):
    set_dark_style()
    comp_ids = orders[orders["status"] == "Completed"]["order_id"]
    df       = order_items[order_items["order_id"].isin(comp_ids)]
    cat_rev  = df.groupby("category")["line_total"].sum().sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(cat_rev.index, cat_rev.values, color=PALETTE[:len(cat_rev)], edgecolor="none", height=0.6)
    for bar, val in zip(bars, cat_rev.values):
        ax.text(val + cat_rev.max() * 0.01, bar.get_y() + bar.get_height()/2,
                f"${val:,.0f}", va="center", fontsize=9)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Total Revenue by Product Category")
    ax.set_xlabel("Revenue")
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/02_revenue_by_category.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✔ Saved: 02_revenue_by_category.png")

# ── CHART 3 — Customer Segments ───────────────────────────────────────────────
def chart_customer_segments(customers, orders):
    set_dark_style()
    comp    = orders[orders["status"] == "Completed"]
    merged  = comp.merge(customers[["customer_id","segment"]], on="customer_id")
    seg_rev = merged.groupby("segment")["total_amount"].sum().sort_values(ascending=False)

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Pie
    wedges, texts, autotexts = axes[0].pie(
        seg_rev.values, labels=seg_rev.index, autopct="%1.1f%%",
        colors=PALETTE[:len(seg_rev)], startangle=140,
        wedgeprops={"edgecolor": BG, "linewidth": 2}
    )
    for at in autotexts: at.set_color(BG); at.set_fontsize(9)
    axes[0].set_title("Revenue Share by Segment")

    # Bar
    axes[1].bar(seg_rev.index, seg_rev.values, color=PALETTE[:len(seg_rev)], edgecolor="none")
    axes[1].set_xticklabels(seg_rev.index, rotation=30, ha="right")
    axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    axes[1].set_title("Revenue by Segment")

    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/03_customer_segments.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✔ Saved: 03_customer_segments.png")

# ── CHART 4 — AOV by Channel ──────────────────────────────────────────────────
def chart_aov_channel(orders):
    set_dark_style()
    comp   = orders[orders["status"] == "Completed"]
    aov_ch = comp.groupby("channel")["total_amount"].agg(["mean","count"]).reset_index()
    aov_ch.columns = ["channel","aov","order_count"]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(aov_ch["channel"], aov_ch["aov"], color=PALETTE[:3], edgecolor="none", width=0.5)
    for bar, row in zip(bars, aov_ch.itertuples()):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                f"${row.aov:.2f}\n({row.order_count:,} orders)",
                ha="center", va="bottom", fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:.0f}"))
    ax.set_title("Average Order Value by Sales Channel")
    ax.set_ylabel("AOV ($)")
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/04_aov_by_channel.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✔ Saved: 04_aov_by_channel.png")

# ── CHART 5 — Repeat Purchase Heatmap ─────────────────────────────────────────
def chart_repeat_heatmap(orders):
    set_dark_style()
    comp = orders[orders["status"] == "Completed"].copy()
    comp["month"]   = comp["order_date"].dt.month
    comp["weekday"] = comp["order_date"].dt.day_name()

    WD_ORDER = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    heat = comp.groupby(["weekday","month"])["order_id"].count().unstack(fill_value=0)
    heat = heat.reindex(WD_ORDER)

    fig, ax = plt.subplots(figsize=(14, 6))
    sns.heatmap(heat, ax=ax, cmap="YlOrRd", linewidths=0.3, linecolor=BG,
                annot=True, fmt="d", annot_kws={"size": 8},
                cbar_kws={"label": "Order Count"})
    ax.set_title("Order Volume Heatmap (Day × Month)")
    ax.set_xlabel("Month")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/05_order_heatmap.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✔ Saved: 05_order_heatmap.png")

# ── CHART 6 — RFM Distribution ───────────────────────────────────────────────
def chart_rfm(orders, customers):
    set_dark_style()
    comp       = orders[orders["status"] == "Completed"].copy()
    max_date   = comp["order_date"].max() + pd.Timedelta(days=1)

    rfm = comp.groupby("customer_id").agg(
        recency   = ("order_date",    lambda x: (max_date - x.max()).days),
        frequency = ("order_id",      "nunique"),
        monetary  = ("total_amount",  "sum"),
    ).reset_index()

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    for ax, col, color, label in zip(
        axes,
        ["recency","frequency","monetary"],
        [PALETTE[0], PALETTE[1], PALETTE[2]],
        ["Recency (days since last order)",
         "Frequency (# orders)",
         "Monetary Value ($)"],
    ):
        ax.hist(rfm[col], bins=30, color=color, edgecolor="none", alpha=0.85)
        ax.set_title(f"RFM: {col.capitalize()} Distribution")
        ax.set_xlabel(label)
        ax.set_ylabel("Customers")
        if col == "monetary":
            ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/06_rfm_distribution.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✔ Saved: 06_rfm_distribution.png")

# ── CHART 7 — Top 10 Products ─────────────────────────────────────────────────
def chart_top_products(orders, order_items):
    set_dark_style()
    comp_ids = orders[orders["status"] == "Completed"]["order_id"]
    df       = order_items[order_items["order_id"].isin(comp_ids)]
    top10    = df.groupby("product_name")["line_total"].sum().nlargest(10).sort_values()

    fig, ax = plt.subplots(figsize=(10, 6))
    colors  = [PALETTE[i % len(PALETTE)] for i in range(len(top10))]
    bars    = ax.barh(top10.index, top10.values, color=colors, edgecolor="none", height=0.6)
    for bar, val in zip(bars, top10.values):
        ax.text(val + top10.max() * 0.01, bar.get_y() + bar.get_height()/2,
                f"${val:,.0f}", va="center", fontsize=9)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_title("Top 10 Products by Revenue")
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/07_top_products.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✔ Saved: 07_top_products.png")

# ── CHART 8 — Quarterly Revenue ──────────────────────────────────────────────
def chart_quarterly(orders):
    set_dark_style()
    comp   = orders[orders["status"] == "Completed"].copy()
    qrev   = comp.groupby(["order_year","quarter"])["total_amount"].sum().reset_index()
    qrev["label"] = qrev["order_year"].astype(str) + " " + qrev["quarter"]

    fig, ax = plt.subplots(figsize=(12, 5))
    c_map   = {2023: PALETTE[0], 2024: PALETTE[1]}
    for year, grp in qrev.groupby("order_year"):
        ax.bar(grp["label"], grp["total_amount"], label=str(year),
               color=c_map.get(year, PALETTE[2]), edgecolor="none", width=0.5)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    ax.set_xticklabels(qrev["label"], rotation=30, ha="right")
    ax.set_title("Quarterly Revenue Comparison")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{OUTPUT_DIR}/08_quarterly_revenue.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("  ✔ Saved: 08_quarterly_revenue.png")

# ── MAIN ──────────────────────────────────────────────────────────────────────
def main():
    print("Loading data…")
    customers, products, orders, order_items = load_data()
    compute_kpis(orders, order_items, customers)

    print("Generating charts…")
    chart_monthly_revenue(orders)
    chart_category_revenue(orders, order_items)
    chart_customer_segments(customers, orders)
    chart_aov_channel(orders)
    chart_repeat_heatmap(orders)
    chart_rfm(orders, customers)
    chart_top_products(orders, order_items)
    chart_quarterly(orders)

    print(f"\n✅  All charts saved to {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
