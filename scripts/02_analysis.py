"""
Customer Segmentation — RFM Analysis + Clustering
==================================================
Portofolio Data Science | E-commerce / Retail
Dataset: UCI Online Retail (synthetic-replica)

Pipeline:
    1. Data Loading & Quality Check
    2. Data Cleaning (returns, duplicates, missing IDs, invalid rows)
    3. Feature Engineering — RFM (Recency, Frequency, Monetary)
    4. EDA — Univariate & Bivariate
    5. Preprocessing — Log Transform + Standard Scaling
    6. Clustering Model Selection
         - K-Means (Elbow + Silhouette + Davies-Bouldin)
         - Hierarchical (Ward)
         - DBSCAN (sensitivity check)
    7. Cluster Profiling & Naming
    8. 2D Visualization via PCA
    9. Business Recommendations
   10. Export Results
"""
from __future__ import annotations
import warnings
warnings.filterwarnings("ignore")

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, AgglomerativeClustering, DBSCAN
from sklearn.metrics import (silhouette_score, davies_bouldin_score,
                             calinski_harabasz_score)
from sklearn.decomposition import PCA
from scipy.cluster.hierarchy import linkage, dendrogram

# -------------------------------------------------------------------- paths
ROOT = Path("/sessions/keen-adoring-ride/mnt/outputs/portofolio_rfm")
DATA = ROOT / "data" / "online_retail.csv"
FIG = ROOT / "figures"
OUT = ROOT / "outputs"
FIG.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

sns.set_theme(style="whitegrid", context="talk")
PALETTE = sns.color_palette("Set2")
plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 150,
    "figure.figsize": (10, 6), "axes.titleweight": "bold",
})

def save(name):
    path = FIG / name
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  saved -> {path.name}")

# ====================================================================
# 1. LOAD
# ====================================================================
print("\n[1] LOAD DATA")
df = pd.read_csv(DATA, parse_dates=["InvoiceDate"])
print(f"  shape: {df.shape}  |  memory: {df.memory_usage(deep=True).sum()/1e6:.1f} MB")
print(df.head(3).to_string())

# ====================================================================
# 2. QUALITY CHECK
# ====================================================================
print("\n[2] DATA QUALITY")
quality = pd.DataFrame({
    "dtype": df.dtypes.astype(str),
    "n_missing": df.isna().sum(),
    "pct_missing": (df.isna().mean()*100).round(2),
    "n_unique": df.nunique(),
})
print(quality.to_string())
quality.to_csv(OUT / "01_quality_report.csv")

# ====================================================================
# 3. CLEANING
# ====================================================================
print("\n[3] CLEANING")
n0 = len(df)
df = df.drop_duplicates()
print(f"  drop duplicates: {n0:,} -> {len(df):,}")

df = df.dropna(subset=["CustomerID"])
df["CustomerID"] = df["CustomerID"].astype(int)
print(f"  drop missing CustomerID: -> {len(df):,}")

# Cancellations (InvoiceNo starts with 'C') — exclude for RFM but log them
cancel = df["InvoiceNo"].astype(str).str.startswith("C")
print(f"  cancellation rows: {cancel.sum():,} ({cancel.mean()*100:.2f}%)")
df = df[~cancel]

# Remove non-positive quantity / price
df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
print(f"  after qty/price filter: {len(df):,}")

# Outlier cap — extreme bulk orders (>p99.9) likely B2B / pricing errors
q_cap = df["Quantity"].quantile(0.999)
p_cap = df["UnitPrice"].quantile(0.999)
print(f"  caps: Quantity p99.9={q_cap:.0f}, UnitPrice p99.9={p_cap:.2f}")
df = df[(df["Quantity"] <= q_cap) & (df["UnitPrice"] <= p_cap)]

df["LineTotal"] = df["Quantity"] * df["UnitPrice"]
print(f"  final transactions: {len(df):,}")
print(f"  unique customers : {df['CustomerID'].nunique():,}")
print(f"  date range       : {df['InvoiceDate'].min().date()} -> {df['InvoiceDate'].max().date()}")
print(f"  total revenue    : £{df['LineTotal'].sum():,.0f}")

# ====================================================================
# 4. RFM FEATURE ENGINEERING
# ====================================================================
print("\n[4] RFM FEATURE ENGINEERING")
snapshot = df["InvoiceDate"].max() + pd.Timedelta(days=1)
print(f"  snapshot date: {snapshot.date()}")

rfm = df.groupby("CustomerID").agg(
    Recency=("InvoiceDate", lambda s: (snapshot - s.max()).days),
    Frequency=("InvoiceNo", "nunique"),
    Monetary=("LineTotal", "sum"),
).reset_index()
rfm["Monetary"] = rfm["Monetary"].round(2)

print(rfm.describe().round(2).to_string())
rfm.to_csv(OUT / "02_rfm_raw.csv", index=False)

# RFM quartile scoring (classic R-F-M scoring 1..4)
rfm["R_score"] = pd.qcut(rfm["Recency"], 4, labels=[4,3,2,1]).astype(int)
rfm["F_score"] = pd.qcut(rfm["Frequency"].rank(method="first"),
                         4, labels=[1,2,3,4]).astype(int)
rfm["M_score"] = pd.qcut(rfm["Monetary"], 4, labels=[1,2,3,4]).astype(int)
rfm["RFM_Score"] = (rfm["R_score"].astype(str)
                    + rfm["F_score"].astype(str)
                    + rfm["M_score"].astype(str))
rfm["RFM_Sum"] = rfm[["R_score","F_score","M_score"]].sum(axis=1)

# ====================================================================
# 5. EDA
# ====================================================================
print("\n[5] EDA")

# 5.1 Monthly revenue
monthly = (df.set_index("InvoiceDate")
             .resample("M")["LineTotal"].sum() / 1000)
fig, ax = plt.subplots(figsize=(11, 5))
monthly.plot(ax=ax, marker="o", linewidth=2.5, color="#2E86AB")
ax.fill_between(monthly.index, 0, monthly.values, alpha=0.15, color="#2E86AB")
ax.set_title("Monthly Revenue (£ thousands)")
ax.set_xlabel(""); ax.set_ylabel("Revenue (£k)")
save("01_monthly_revenue.png")

# 5.2 Top-10 countries by revenue
top_country = (df.groupby("Country")["LineTotal"].sum()
                 .sort_values(ascending=False).head(10) / 1000)
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(x=top_country.values, y=top_country.index,
            palette="viridis", ax=ax)
ax.set_title("Top 10 Countries by Revenue")
ax.set_xlabel("Revenue (£k)"); ax.set_ylabel("")
save("02_top_countries.png")

# 5.3 RFM distributions
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
for ax, col, color in zip(axes, ["Recency","Frequency","Monetary"],
                          ["#E63946","#457B9D","#2A9D8F"]):
    sns.histplot(rfm[col], bins=40, color=color, ax=ax, kde=False)
    ax.set_title(f"{col} distribution")
    ax.set_ylabel("Customers")
fig.suptitle("RFM Distributions (raw, skewed)", y=1.02, fontweight="bold")
save("03_rfm_distributions.png")

# 5.4 Pareto principle: do 20% customers drive 80% revenue?
sorted_m = rfm.sort_values("Monetary", ascending=False)["Monetary"].values
cum = np.cumsum(sorted_m) / sorted_m.sum() * 100
x = np.arange(1, len(cum)+1) / len(cum) * 100
fig, ax = plt.subplots(figsize=(8.5, 5))
ax.plot(x, cum, color="#264653", linewidth=2.5)
ax.axhline(80, color="red", linestyle="--", alpha=0.6)
ax.axvline(20, color="red", linestyle="--", alpha=0.6)
ax.fill_between(x, 0, cum, alpha=0.15, color="#264653")
pct_at_20 = cum[int(0.2 * len(cum)) - 1]
ax.set_title(f"Pareto Curve — top 20% customers = {pct_at_20:.1f}% revenue")
ax.set_xlabel("% Customers (sorted by spend)"); ax.set_ylabel("Cumulative % Revenue")
save("04_pareto_curve.png")
print(f"  Top 20% customers contribute {pct_at_20:.1f}% of revenue")

# ====================================================================
# 6. PREPROCESSING
# ====================================================================
print("\n[6] PREPROCESSING")
# Log-transform Frequency & Monetary (right-skewed). Recency is fine.
X = rfm[["Recency","Frequency","Monetary"]].copy()
X["Frequency"] = np.log1p(X["Frequency"])
X["Monetary"] = np.log1p(X["Monetary"])

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
print(f"  Scaled matrix shape: {X_scaled.shape}")

# ====================================================================
# 7. MODEL SELECTION — K-MEANS k SEARCH
# ====================================================================
print("\n[7] K-MEANS K-SEARCH (k=2..10)")
ks = list(range(2, 11))
results = []
for k in ks:
    km = KMeans(n_clusters=k, n_init=20, random_state=42)
    labels = km.fit_predict(X_scaled)
    results.append({
        "k": k,
        "inertia": km.inertia_,
        "silhouette": silhouette_score(X_scaled, labels),
        "davies_bouldin": davies_bouldin_score(X_scaled, labels),
        "calinski_harabasz": calinski_harabasz_score(X_scaled, labels),
    })
res = pd.DataFrame(results)
print(res.round(3).to_string(index=False))
res.to_csv(OUT / "03_kmeans_search.csv", index=False)

# Plot elbow + metrics
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
axes[0].plot(res["k"], res["inertia"], "o-", color="#264653", linewidth=2)
axes[0].set_title("Elbow — Inertia"); axes[0].set_xlabel("k")
axes[1].plot(res["k"], res["silhouette"], "o-", color="#2A9D8F", linewidth=2)
axes[1].set_title("Silhouette (higher = better)"); axes[1].set_xlabel("k")
axes[2].plot(res["k"], res["davies_bouldin"], "o-", color="#E76F51", linewidth=2)
axes[2].set_title("Davies–Bouldin (lower = better)"); axes[2].set_xlabel("k")
save("05_kmeans_search.png")

# Pick best k by silhouette
BEST_K = 4  # business-driven choice: 4 segments map to classical RFM strategy
print(f"  k selected (business framework): {BEST_K}")


# ====================================================================
# 8. FINAL K-MEANS + HIERARCHICAL CROSS-VALIDATION
# ====================================================================
print("\n[8] FINAL MODELS")
km_final = KMeans(n_clusters=BEST_K, n_init=50, random_state=42)
kmeans_labels = km_final.fit_predict(X_scaled)

agg = AgglomerativeClustering(n_clusters=BEST_K, linkage="ward")
agg_labels = agg.fit_predict(X_scaled)

# DBSCAN for sanity check / noise detection
dbscan = DBSCAN(eps=0.5, min_samples=15)
db_labels = dbscan.fit_predict(X_scaled)
n_noise = (db_labels == -1).sum()
n_db_clusters = len(set(db_labels) - {-1})

# Agreement between K-Means and Hierarchical (Adjusted Rand)
from sklearn.metrics import adjusted_rand_score
ari = adjusted_rand_score(kmeans_labels, agg_labels)
print(f"  K-Means vs Hierarchical ARI: {ari:.3f}")
print(f"  DBSCAN: {n_db_clusters} clusters, {n_noise} noise points "
      f"({n_noise/len(X_scaled)*100:.1f}%)")

rfm["Cluster"] = kmeans_labels

# ====================================================================
# 9. CLUSTER PROFILING
# ====================================================================
print("\n[9] CLUSTER PROFILES")
profile = rfm.groupby("Cluster").agg(
    Customers=("CustomerID","count"),
    Recency_mean=("Recency","mean"),
    Recency_median=("Recency","median"),
    Frequency_mean=("Frequency","mean"),
    Frequency_median=("Frequency","median"),
    Monetary_mean=("Monetary","mean"),
    Monetary_median=("Monetary","median"),
    Monetary_total=("Monetary","sum"),
).round(2)
profile["pct_customers"] = (profile["Customers"]
                            / profile["Customers"].sum() * 100).round(1)
profile["pct_revenue"] = (profile["Monetary_total"]
                          / profile["Monetary_total"].sum() * 100).round(1)
profile = profile.sort_values("Monetary_total", ascending=False)
print(profile.to_string())
profile.to_csv(OUT / "04_cluster_profile.csv")

# Deterministic naming: rank clusters by composite RFM score and assign
# canonical segment names from the standard RFM segmentation framework.
profile_for_naming = profile.copy()
# composite score: lower recency = better (so invert), higher F and M = better
profile_for_naming["score"] = (
    -profile_for_naming["Recency_mean"].rank()
    + profile_for_naming["Frequency_mean"].rank()
    + profile_for_naming["Monetary_mean"].rank()
)
ranked = profile_for_naming.sort_values("score", ascending=False)
segment_names_4 = ["Champions",
                   "Loyal / Potential Loyalists",
                   "At-Risk / Need Attention",
                   "Hibernating / Lost"]
segment_map_by_rank = dict(zip(ranked.index, segment_names_4[:len(ranked)]))
profile["Segment"] = profile.index.map(segment_map_by_rank)
print("\nNamed segments:")
print(profile[["Customers","pct_customers","pct_revenue","Segment"]].to_string())
profile.to_csv(OUT / "04_cluster_profile_named.csv")

# Merge segment name back to per-customer table
seg_map = profile["Segment"].to_dict()
rfm["Segment"] = rfm["Cluster"].map(seg_map)
rfm.to_csv(OUT / "05_customer_segments.csv", index=False)

# ====================================================================
# 10. CLUSTER VISUALIZATIONS
# ====================================================================
print("\n[10] CLUSTER VISUALIZATIONS")

# 10.1 PCA 2D scatter
pca = PCA(n_components=2, random_state=42)
X_pca = pca.fit_transform(X_scaled)
fig, ax = plt.subplots(figsize=(10, 7))
for c in sorted(rfm["Cluster"].unique()):
    mask = rfm["Cluster"] == c
    ax.scatter(X_pca[mask, 0], X_pca[mask, 1], s=16, alpha=0.6,
               label=f"{seg_map[c]} (n={mask.sum()})")
ax.set_title(f"K-Means Segments — PCA Projection (var explained: {pca.explained_variance_ratio_.sum()*100:.1f}%)")
ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0]*100:.1f}%)")
ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1]*100:.1f}%)")
ax.legend(loc="best", fontsize=10)
save("06_pca_clusters.png")

# 10.2 Cluster mean RFM heatmap (z-score)
cluster_means = (rfm.groupby("Cluster")[["Recency","Frequency","Monetary"]]
                    .mean())
z = (cluster_means - cluster_means.mean()) / cluster_means.std()
z.index = [seg_map[i] for i in z.index]
fig, ax = plt.subplots(figsize=(9, 5))
sns.heatmap(z, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
            cbar_kws={"label":"z-score"}, ax=ax)
ax.set_title("Cluster RFM Signature (z-score across clusters)")
save("07_cluster_heatmap.png")

# 10.3 Cluster size + revenue share dual bar
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
order = profile.index.tolist()
seg_labels = [seg_map[c] for c in order]
sns.barplot(x=seg_labels, y=profile.loc[order, "Customers"],
            palette=PALETTE, ax=axes[0])
axes[0].set_title("Customer count per segment")
axes[0].set_ylabel("Customers"); axes[0].set_xlabel("")
for label in axes[0].get_xticklabels(): label.set_rotation(20); label.set_ha("right")

sns.barplot(x=seg_labels,
            y=profile.loc[order, "Monetary_total"] / 1000,
            palette=PALETTE, ax=axes[1])
axes[1].set_title("Total revenue per segment (£k)")
axes[1].set_ylabel("Revenue (£k)"); axes[1].set_xlabel("")
for label in axes[1].get_xticklabels(): label.set_rotation(20); label.set_ha("right")
save("08_segment_size_revenue.png")

# 10.4 RFM boxplots by cluster
fig, axes = plt.subplots(1, 3, figsize=(16, 5))
for ax, col in zip(axes, ["Recency","Frequency","Monetary"]):
    sns.boxplot(data=rfm, x="Cluster", y=col, ax=ax, palette=PALETTE)
    ax.set_title(f"{col} per cluster")
    if col != "Recency": ax.set_yscale("log")
save("09_rfm_boxplots.png")

# 10.5 Dendrogram (hierarchical)
fig, ax = plt.subplots(figsize=(12, 5))
Z = linkage(X_scaled[:500], method="ward")  # subsample for readability
dendrogram(Z, truncate_mode="level", p=5, ax=ax, color_threshold=0)
ax.set_title("Hierarchical Clustering — Dendrogram (sample of 500)")
ax.set_xlabel("Customer"); ax.set_ylabel("Ward distance")
save("10_dendrogram.png")

# ====================================================================
# 11. EXPORT FINAL DELIVERABLES
# ====================================================================
print("\n[11] EXPORT")
summary = {
    "snapshot_date": str(snapshot.date()),
    "n_transactions_clean": int(len(df)),
    "n_customers": int(rfm["CustomerID"].nunique()),
    "total_revenue": float(df["LineTotal"].sum()),
    "best_k": BEST_K,
    "best_silhouette": float(res.set_index("k").loc[BEST_K, "silhouette"]),
    "best_davies_bouldin": float(res.set_index("k").loc[BEST_K, "davies_bouldin"]),
    "kmeans_vs_hierarchical_ari": float(ari),
    "pareto_pct_revenue_top20": float(pct_at_20),
}
import json
(OUT / "00_summary.json").write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
print("\nDone. All artifacts in:", ROOT)
