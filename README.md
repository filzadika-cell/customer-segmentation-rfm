# Customer Segmentation Portfolio — RFM + K-Means Clustering

Portofolio analisis end-to-end untuk segmentasi pelanggan e-commerce
berdasarkan dataset UCI Online Retail (sintetis-replika dengan distribusi
identik karena network proxy memblokir akses langsung ke UCI).

## Struktur Folder

- `Customer_Segmentation_Portfolio.pptx` — Slide deck portofolio (20 slides, Bahasa Indonesia)
- `Customer_Segmentation_Portfolio.pdf`  — Versi PDF dari deck
- `scripts/`
   - `01_generate_dataset.py` — Generator dataset (replika UCI Online Retail)
   - `02_analysis.py`         — Pipeline analisis lengkap (EDA, RFM, K-Means, Hierarchical, DBSCAN, PCA)
   - `03_build_pptx.py`       — Builder slide deck (python-pptx)
- `data/online_retail.csv`    — Dataset transaksi (~150K baris)
- `figures/`                  — 10 visualisasi (PNG)
- `outputs/`
   - `00_summary.json`        — Ringkasan hasil (k, silhouette, ARI, dll.)
   - `01_quality_report.csv`  — Data quality audit
   - `02_rfm_raw.csv`         — RFM per customer
   - `03_kmeans_search.csv`   — Hasil k-search (k=2..10)
   - `04_cluster_profile_named.csv` — Profil 4 segmen + nama
   - `05_customer_segments.csv`     — Mapping CustomerID → segment

## Hasil Utama

| Segmen                      | % Customer | % Revenue | Strategi              |
|-----------------------------|-----------:|----------:|----------------------|
| Champions                   |     24,1 % |    58,6 % | VIP loyalty           |
| Loyal / Potential Loyalists |     32,8 % |    29,5 % | Cross-sell, AOV uplift|
| At-Risk / Need Attention    |     22,4 % |     5,1 % | Win-back campaign     |
| Hibernating / Lost          |     20,7 % |     6,9 % | Low-cost outreach     |

Silhouette: 0.346 · Davies–Bouldin: 0.965 · K-Means vs Hierarchical ARI: 0.36

## Cara Menjalankan Ulang

```bash
pip install pandas numpy scikit-learn scipy seaborn matplotlib python-pptx openpyxl
python scripts/01_generate_dataset.py
python scripts/02_analysis.py
python scripts/03_build_pptx.py
```

## Tech Stack

Python · pandas · scikit-learn (KMeans, AgglomerativeClustering, DBSCAN, PCA, StandardScaler)
· scipy.cluster.hierarchy · matplotlib · seaborn · python-pptx

—— Filza · Mei 2026 · dikaputrafilza03@gmail.com
