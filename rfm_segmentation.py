"""
rfm_segmentation.py
Computes RFM scores, assigns customer segments, and exports
rfm_segments.csv + rfm_segment_chart.png
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os, warnings
warnings.filterwarnings("ignore")

BASE       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR   = os.path.join(BASE, "data")
OUT_DIR    = os.path.join(BASE, "outputs")
CHART_DIR  = os.path.join(OUT_DIR, "charts")
os.makedirs(CHART_DIR, exist_ok=True)

PALETTE = ["#2563EB","#10B981","#F59E0B","#EF4444","#8B5CF6","#EC4899","#14B8A6","#F97316","#64748B","#DC2626"]

def load():
    orders    = pd.read_csv(f"{DATA_DIR}/orders.csv", parse_dates=["order_date"])
    customers = pd.read_csv(f"{DATA_DIR}/customers.csv")
    return orders, customers

def compute_rfm(orders):
    comp     = orders[orders["status"] == "Completed"].copy()
    max_date = comp["order_date"].max() + pd.Timedelta(days=1)

    rfm = comp.groupby("customer_id").agg(
        recency   = ("order_date",   lambda x: (max_date - x.max()).days),
        frequency = ("order_id",     "nunique"),
        monetary  = ("total_amount", "sum"),
    ).reset_index()

    # Score 1-5 (5 = best)
    rfm["R"] = pd.qcut(rfm["recency"],   q=5, labels=[5,4,3,2,1], duplicates="drop").astype(int)
    rfm["F"] = pd.qcut(rfm["frequency"].rank(method="first"), q=5, labels=[1,2,3,4,5]).astype(int)
    rfm["M"] = pd.qcut(rfm["monetary"],  q=5, labels=[1,2,3,4,5], duplicates="drop").astype(int)
    rfm["RFM_Score"] = rfm["R"] * 100 + rfm["F"] * 10 + rfm["M"]
    rfm["RFM_Sum"]   = rfm["R"] + rfm["F"] + rfm["M"]
    return rfm

def assign_segment(row):
    r, f, m = row["R"], row["F"], row["M"]
    if   r >= 4 and f >= 4 and m >= 4: return "Champions"
    elif r >= 3 and f >= 3:             return "Loyal Customers"
    elif r >= 4 and f <= 2:             return "New Customers"
    elif r >= 3 and f >= 1 and m >= 3: return "Potential Loyalists"
    elif r <= 2 and f >= 3:             return "At Risk"
    elif r <= 2 and f >= 4:             return "Can't Lose Them"
    elif r <= 1 and f <= 2:             return "Lost"
    else:                               return "Hibernating"

def plot_segments(rfm):
    seg_counts = rfm["segment"].value_counts()
    seg_value  = rfm.groupby("segment")["monetary"].sum().loc[seg_counts.index]

    fig, axes = plt.subplots(1, 2, figsize=(14, 6),
                             facecolor="#0F172A")
    for ax in axes:
        ax.set_facecolor("#1E293B")
        ax.tick_params(colors="#F1F5F9")
        ax.title.set_color("#F1F5F9")

    # Count
    colors = PALETTE[:len(seg_counts)]
    axes[0].barh(seg_counts.index, seg_counts.values, color=colors, edgecolor="none")
    for i, (idx, val) in enumerate(seg_counts.items()):
        axes[0].text(val + seg_counts.max() * 0.01, i, str(val), va="center",
                     color="#F1F5F9", fontsize=9)
    axes[0].set_title("Customer Count by RFM Segment", color="#F1F5F9")
    axes[0].set_xlabel("# Customers", color="#F1F5F9")
    axes[0].xaxis.label.set_color("#F1F5F9")

    # Value
    axes[1].barh(seg_value.index, seg_value.values, color=colors, edgecolor="none")
    axes[1].xaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"${x:,.0f}"))
    axes[1].set_title("Revenue by RFM Segment", color="#F1F5F9")
    axes[1].set_xlabel("Total Revenue ($)", color="#F1F5F9")
    axes[1].tick_params(axis="x", colors="#F1F5F9")
    axes[1].tick_params(axis="y", colors="#F1F5F9")

    fig.tight_layout()
    out = f"{CHART_DIR}/09_rfm_segments.png"
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    print(f"  ✔ Saved: 09_rfm_segments.png")

def main():
    print("Loading data…")
    orders, customers = load()

    print("Computing RFM…")
    rfm = compute_rfm(orders)
    rfm["segment"] = rfm.apply(assign_segment, axis=1)

    print("\nRFM Segment Summary:")
    summary = rfm.groupby("segment").agg(
        count    = ("customer_id", "count"),
        avg_rec  = ("recency",     "mean"),
        avg_freq = ("frequency",   "mean"),
        avg_mon  = ("monetary",    "mean"),
        total_rev= ("monetary",    "sum"),
    ).round(2)
    print(summary.to_string())

    # Export
    rfm.to_csv(f"{OUT_DIR}/rfm_segments.csv", index=False)
    print(f"\n  ✔ Saved: rfm_segments.csv")

    plot_segments(rfm)
    print("\n✅  RFM analysis complete.")

if __name__ == "__main__":
    main()
