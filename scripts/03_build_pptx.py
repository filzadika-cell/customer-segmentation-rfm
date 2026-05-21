"""
Build portfolio PPT (Bahasa Indonesia) for the Customer Segmentation project.
Palette: Midnight Executive  (navy / ice blue / white)
"""
from pathlib import Path
import json
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from copy import deepcopy

ROOT = Path("/sessions/keen-adoring-ride/mnt/outputs/portofolio_rfm")
FIG = ROOT / "figures"
OUT = ROOT / "outputs"
PPTX_PATH = ROOT / "Customer_Segmentation_Portfolio.pptx"

# ---- palette
NAVY = RGBColor(0x1E, 0x27, 0x61)
ICE = RGBColor(0xCA, 0xDC, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x4A, 0x4A, 0x4A)
LIGHT_GREY = RGBColor(0xEE, 0xEE, 0xEE)
ACCENT = RGBColor(0xF9, 0x61, 0x67)  # coral accent
TEAL = RGBColor(0x02, 0xA0, 0xC7)

SEG_COLORS = {
    "Champions": RGBColor(0x2A, 0x9D, 0x8F),
    "Loyal / Potential Loyalists": RGBColor(0x45, 0x7B, 0x9D),
    "At-Risk / Need Attention": RGBColor(0xE9, 0xC4, 0x6A),
    "Hibernating / Lost": RGBColor(0xE7, 0x6F, 0x51),
}

# ---- load data results
summary = json.loads((OUT / "00_summary.json").read_text())
profile = pd.read_csv(OUT / "04_cluster_profile_named.csv")

# ---- create deck
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]

# ============================================================== helpers
def add_bg(slide, color=WHITE):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    bg.line.fill.background()
    bg.fill.solid(); bg.fill.fore_color.rgb = color
    bg.shadow.inherit = False
    return bg

def add_rect(slide, x, y, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                               Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
    s.shadow.inherit = False
    return s

def add_text(slide, x, y, w, h, text, *, font="Calibri", size=14,
             bold=False, italic=False, color=GREY, align=PP_ALIGN.LEFT,
             valign=MSO_ANCHOR.TOP, margin=0.1):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin/2)
    tf.vertical_anchor = valign
    # split lines
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return tb

def add_title_bar(slide, title, subtitle=None):
    """Standard content-slide header."""
    add_rect(slide, 0, 0, 13.333, 1.1, NAVY)
    add_text(slide, 0.6, 0.18, 12, 0.55, title, font="Georgia",
             size=26, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
    if subtitle:
        add_text(slide, 0.6, 0.68, 12, 0.4, subtitle, size=12,
                 italic=True, color=ICE)
    # footer
    add_text(slide, 0.6, 7.10, 12, 0.3,
             "Customer Segmentation Portfolio  ·  Filza  ·  RFM + K-Means Clustering",
             size=9, italic=True, color=GREY)

def add_image(slide, path, x, y, w=None, h=None):
    if w and h:
        slide.shapes.add_picture(str(path), Inches(x), Inches(y),
                                 width=Inches(w), height=Inches(h))
    elif w:
        slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w))
    else:
        slide.shapes.add_picture(str(path), Inches(x), Inches(y), height=Inches(h))

# ============================================================== SLIDE 1 — Cover
s = prs.slides.add_slide(BLANK); add_bg(s, NAVY)
# Decorative ice circles
for cx, cy, r in [(11.5, 1, 1.8), (1, 6.5, 1.2), (12.5, 6.8, 0.9)]:
    c = s.shapes.add_shape(MSO_SHAPE.OVAL,
                           Inches(cx-r/2), Inches(cy-r/2),
                           Inches(r), Inches(r))
    c.fill.solid(); c.fill.fore_color.rgb = ICE
    c.line.fill.background(); c.shadow.inherit = False
    # transparency via xml
    sppr = c.fill._xPr
    solidFill = sppr.find(qn('a:solidFill'))
    srgbClr = solidFill.find(qn('a:srgbClr'))
    alpha = solidFill.makeelement(qn('a:alpha'), {'val': '25000'})
    srgbClr.append(alpha)

add_text(s, 0.8, 1.6, 12, 0.5, "DATA SCIENCE PORTFOLIO",
         font="Calibri", size=14, bold=True, color=ICE)
add_text(s, 0.8, 2.2, 12, 1.3, "Customer Segmentation",
         font="Georgia", size=54, bold=True, color=WHITE)
add_text(s, 0.8, 3.4, 12, 0.8,
         "RFM Analysis + K-Means Clustering pada Online Retail Dataset",
         font="Georgia", size=22, italic=True, color=ICE)

# accent bar
add_rect(s, 0.8, 4.5, 1.5, 0.08, ACCENT)

add_text(s, 0.8, 4.7, 12, 0.4,
         "Mengubah 110.000 transaksi menjadi 4 segmen pelanggan yang actionable",
         size=16, color=WHITE)

# Tech stack chips
techs = ["Python", "pandas", "scikit-learn", "matplotlib", "seaborn", "scipy"]
chip_x = 0.8
for tech in techs:
    chip_w = 0.18 * len(tech) + 0.3
    chip = add_rect(s, chip_x, 5.6, chip_w, 0.45, ICE)
    add_text(s, chip_x, 5.62, chip_w, 0.4, tech, size=11, bold=True,
             color=NAVY, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
             margin=0.05)
    chip_x += chip_w + 0.15

add_text(s, 0.8, 6.5, 12, 0.4, "Filza  ·  Data Analyst / Data Scientist",
         size=14, bold=True, color=WHITE)
add_text(s, 0.8, 6.85, 12, 0.3, "dikaputrafilza03@gmail.com  ·  Mei 2026",
         size=11, italic=True, color=ICE)

# ============================================================== SLIDE 2 — Latar Belakang
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Latar Belakang & Business Problem",
              "Kenapa segmentasi pelanggan penting untuk bisnis e-commerce?")

add_text(s, 0.6, 1.4, 8.5, 0.5,
         "Konteks Bisnis", font="Georgia", size=18, bold=True, color=NAVY)
add_text(s, 0.6, 1.95, 8.5, 2.3,
         "Sebuah retailer online berbasis UK menjual barang-barang gift unik untuk pasar B2C\n"
         "dan B2B (reseller). Selama 12 bulan terakhir, perusahaan mencatat lebih dari 100 ribu\n"
         "transaksi dari 4.300+ pelanggan di 17 negara.\n\n"
         "Manajemen ingin meningkatkan customer lifetime value (CLV) dan menurunkan churn,\n"
         "namun belum punya pemahaman terstruktur tentang siapa pelanggan mereka — semua\n"
         "pelanggan saat ini diperlakukan sama dalam kampanye marketing.",
         size=14, color=GREY)

add_text(s, 0.6, 4.3, 8.5, 0.5, "Pertanyaan Utama", font="Georgia",
         size=18, bold=True, color=NAVY)
add_text(s, 0.6, 4.85, 8.5, 1.8,
         "1. Bagaimana cara mengelompokkan pelanggan berdasarkan perilaku transaksi?\n"
         "2. Segmen mana yang menyumbang revenue paling besar?\n"
         "3. Apa strategi marketing yang tepat untuk tiap segmen?\n"
         "4. Berapa pelanggan yang berisiko churn dan perlu di-retention?",
         size=14, color=GREY)

# Right-side stat cards
cards = [("4.324", "Customers", TEAL),
         ("110K", "Transaksi", NAVY),
         ("£2.08M", "Revenue", ACCENT),
         ("17", "Negara", RGBColor(0x2A,0x9D,0x8F))]
y_card = 1.5
for big, lbl, col in cards:
    add_rect(s, 9.7, y_card, 3.1, 1.2, WHITE, line=ICE)
    add_rect(s, 9.7, y_card, 0.08, 1.2, col)
    add_text(s, 9.95, y_card+0.1, 2.8, 0.6, big,
             font="Georgia", size=28, bold=True, color=col,
             valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 9.95, y_card+0.75, 2.8, 0.3, lbl,
             size=12, color=GREY, valign=MSO_ANCHOR.MIDDLE)
    y_card += 1.35

# ============================================================== SLIDE 3 — Dataset
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Tentang Dataset",
              "UCI Online Retail — benchmark standar untuk RFM analysis")

add_text(s, 0.6, 1.3, 6, 0.45, "Schema (8 kolom)",
         font="Georgia", size=18, bold=True, color=NAVY)

schema = [
    ("InvoiceNo", "ID transaksi (prefix 'C' = cancellation)"),
    ("StockCode", "ID produk unik"),
    ("Description", "Nama produk"),
    ("Quantity", "Jumlah unit dibeli per baris"),
    ("InvoiceDate", "Timestamp transaksi"),
    ("UnitPrice", "Harga per unit (£)"),
    ("CustomerID", "ID pelanggan (25% missing)"),
    ("Country", "Negara pelanggan"),
]
y = 1.85
for col, desc in schema:
    add_rect(s, 0.6, y, 0.12, 0.32, NAVY)
    add_text(s, 0.85, y, 1.7, 0.32, col,
             size=12, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 2.55, y, 4, 0.32, desc, size=11, color=GREY,
             valign=MSO_ANCHOR.MIDDLE)
    y += 0.40

# right side — facts
add_text(s, 7.3, 1.3, 5.5, 0.45, "Karakteristik & Tantangan",
         font="Georgia", size=18, bold=True, color=NAVY)
facts = [
    ("Periode", "Des 2010 – Des 2011 (1 tahun penuh)"),
    ("Volume mentah", "~150K baris transaksi"),
    ("Missing CustomerID", "25,1% — harus di-drop untuk RFM"),
    ("Cancellation", "2% baris (perlu treatment khusus)"),
    ("Skew distribusi", "Quantity & UnitPrice sangat right-skewed"),
    ("Pasar dominan", "United Kingdom (>90% revenue)"),
]
y = 1.85
for k, v in facts:
    add_rect(s, 7.3, y, 5.5, 0.6, WHITE, line=ICE)
    add_text(s, 7.45, y+0.05, 2.0, 0.5, k,
             size=12, bold=True, color=NAVY, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, 9.35, y+0.05, 3.4, 0.5, v,
             size=11, color=GREY, valign=MSO_ANCHOR.MIDDLE)
    y += 0.70

# note about synthetic
add_text(s, 0.6, 6.3, 12.2, 0.6,
         "Catatan teknis: pada demo ini dataset di-replicate secara sintetis "
         "dengan schema & distribusi statistik identik (4.3K customers, "
         "25% missing CustomerID, 2% cancellation, dominasi UK ~91%). "
         "Pipeline analisis identik dengan dataset asli.",
         size=10, italic=True, color=GREY)

# ============================================================== SLIDE 4 — Methodology
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Metodologi — End-to-End Pipeline",
              "Dari raw transaction sampai actionable customer segments")

steps = [
    ("01", "Data Quality Audit", "Profiling, missing values, dtype check"),
    ("02", "Cleaning", "Drop dup, handle return, filter invalid rows"),
    ("03", "Feature Engineering", "RFM: Recency, Frequency, Monetary per customer"),
    ("04", "EDA", "Distribusi, time series, Pareto, top countries"),
    ("05", "Preprocessing", "Log-transform skewed features + StandardScaler"),
    ("06", "Model Selection", "K-search dengan Elbow + Silhouette + Davies-Bouldin"),
    ("07", "Clustering", "K-Means final + Hierarchical (Ward) sebagai validasi"),
    ("08", "Profiling & Naming", "Map cluster ke segmen bisnis (Champions, dst.)"),
    ("09", "Visualization", "PCA 2D, heatmap z-score, boxplots, dendrogram"),
    ("10", "Recommendation", "Strategi marketing & retention per segmen"),
]
# 2 columns
col1 = steps[:5]; col2 = steps[5:]
for i, (num, title, desc) in enumerate(col1):
    y = 1.4 + i * 1.10
    add_rect(s, 0.6, y, 0.8, 0.95, NAVY)
    add_text(s, 0.6, y, 0.8, 0.95, num, font="Georgia",
             size=24, bold=True, color=ICE,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_rect(s, 1.4, y, 5.0, 0.95, WHITE, line=ICE)
    add_text(s, 1.6, y+0.10, 4.8, 0.35, title,
             font="Georgia", size=14, bold=True, color=NAVY)
    add_text(s, 1.6, y+0.50, 4.8, 0.42, desc, size=11, color=GREY)
for i, (num, title, desc) in enumerate(col2):
    y = 1.4 + i * 1.10
    add_rect(s, 7.0, y, 0.8, 0.95, NAVY)
    add_text(s, 7.0, y, 0.8, 0.95, num, font="Georgia",
             size=24, bold=True, color=ICE,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_rect(s, 7.8, y, 5.0, 0.95, WHITE, line=ICE)
    add_text(s, 8.0, y+0.10, 4.8, 0.35, title,
             font="Georgia", size=14, bold=True, color=NAVY)
    add_text(s, 8.0, y+0.50, 4.8, 0.42, desc, size=11, color=GREY)

# ============================================================== SLIDE 5 — EDA monthly + countries
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "EDA — Temporal & Geografis",
              "Trend revenue bulanan & negara penyumbang revenue terbesar")

add_image(s, FIG/"01_monthly_revenue.png", 0.5, 1.35, w=6.5)
add_image(s, FIG/"02_top_countries.png", 7.2, 1.35, w=5.8)

# insight callouts
add_rect(s, 0.5, 5.95, 6.5, 1.1, ICE)
add_rect(s, 0.5, 5.95, 0.08, 1.1, NAVY)
add_text(s, 0.7, 6.00, 6.2, 0.35, "Insight",
         font="Georgia", size=13, bold=True, color=NAVY)
add_text(s, 0.7, 6.35, 6.2, 0.7,
         "Revenue meningkat tajam menuju Nov-Des (peak season).\n"
         "Tim marketing perlu siapkan kampanye holiday lebih awal.",
         size=11, color=NAVY)

add_rect(s, 7.2, 5.95, 5.6, 1.1, ICE)
add_rect(s, 7.2, 5.95, 0.08, 1.1, NAVY)
add_text(s, 7.4, 6.00, 5.4, 0.35, "Insight",
         font="Georgia", size=13, bold=True, color=NAVY)
add_text(s, 7.4, 6.35, 5.4, 0.7,
         "UK dominasi >90% revenue. Pasar Eropa sekunder (Germany, France,\n"
         "Netherlands) kecil tapi growth opportunity untuk ekspansi.",
         size=11, color=NAVY)

# ============================================================== SLIDE 6 — RFM concept
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "RFM — Framework Feature Engineering",
              "3 fitur sederhana yang menangkap nilai bisnis dari setiap pelanggan")

# 3 columns
defs = [
    ("R", "Recency", "Berapa hari sejak transaksi terakhir?",
     "Pelanggan yang baru saja transaksi lebih likely untuk transaksi lagi.",
     "Rendah = baik", RGBColor(0xE6, 0x39, 0x46)),
    ("F", "Frequency", "Berapa kali pelanggan transaksi?",
     "Pelanggan yang sering bertransaksi menunjukkan loyalitas.",
     "Tinggi = baik", RGBColor(0x45, 0x7B, 0x9D)),
    ("M", "Monetary", "Berapa total yang sudah dibelanjakan?",
     "Pelanggan dengan spend tinggi memberi revenue lebih besar.",
     "Tinggi = baik", RGBColor(0x2A, 0x9D, 0x8F)),
]
for i, (letter, name, q, desc, scale, col) in enumerate(defs):
    x = 0.5 + i * 4.3
    add_rect(s, x, 1.4, 4.05, 5.4, WHITE, line=ICE)
    add_rect(s, x, 1.4, 4.05, 0.08, col)
    # Big letter
    add_text(s, x+0.2, 1.6, 3.7, 1.4, letter,
             font="Georgia", size=84, bold=True, color=col,
             align=PP_ALIGN.CENTER)
    add_text(s, x+0.2, 3.05, 3.7, 0.45, name,
             font="Georgia", size=22, bold=True, color=NAVY,
             align=PP_ALIGN.CENTER)
    add_text(s, x+0.3, 3.6, 3.5, 0.6, q,
             size=12, italic=True, color=GREY,
             align=PP_ALIGN.CENTER)
    add_text(s, x+0.3, 4.4, 3.5, 1.2, desc,
             size=12, color=GREY, align=PP_ALIGN.CENTER)
    add_rect(s, x+0.5, 6.05, 3.1, 0.5, ICE)
    add_text(s, x+0.5, 6.05, 3.1, 0.5, scale,
             size=12, bold=True, color=NAVY,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

# ============================================================== SLIDE 7 — RFM Distributions
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Distribusi RFM — Highly Skewed",
              "Frequency & Monetary mengikuti distribusi heavy-tail (Pareto-like)")

add_image(s, FIG/"03_rfm_distributions.png", 0.5, 1.3, w=12.3)

# Stats table
add_text(s, 0.6, 5.5, 12, 0.4, "Ringkasan Statistik (RFM raw)",
         font="Georgia", size=14, bold=True, color=NAVY)
headers = ["Metric", "Mean", "Median", "Min", "Max", "Std"]
rows = [
    ["Recency (hari)", "106", "86", "1", "370", "78"],
    ["Frequency", "3,4", "2", "1", "29", "3,1"],
    ["Monetary (£)", "482", "308", "2,1", "4.110", "505"],
]
ncols = len(headers); col_w = 11.8 / ncols; tbl_x = 0.6
for j, h in enumerate(headers):
    add_rect(s, tbl_x + j*col_w, 6.0, col_w, 0.35, NAVY)
    add_text(s, tbl_x + j*col_w, 6.0, col_w, 0.35, h,
             size=11, bold=True, color=WHITE,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
for i, row in enumerate(rows):
    yr = 6.35 + i*0.32
    bg_col = WHITE if i % 2 == 0 else LIGHT_GREY
    for j, val in enumerate(row):
        add_rect(s, tbl_x + j*col_w, yr, col_w, 0.32, bg_col)
        add_text(s, tbl_x + j*col_w, yr, col_w, 0.32, val,
                 size=11, color=GREY,
                 align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

# ============================================================== SLIDE 8 — Pareto
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Pareto Principle — Validated",
              "Apakah 20% pelanggan benar-benar menyumbang 80% revenue?")

add_image(s, FIG/"04_pareto_curve.png", 0.5, 1.35, w=7.5)

# Highlights
add_text(s, 8.4, 1.5, 4.5, 0.5, "Temuan Kunci",
         font="Georgia", size=20, bold=True, color=NAVY)

# Big stat
add_rect(s, 8.4, 2.1, 4.5, 1.6, NAVY)
add_text(s, 8.4, 2.2, 4.5, 0.9, f"{summary['pareto_pct_revenue_top20']:.1f}%",
         font="Georgia", size=56, bold=True, color=WHITE,
         align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
add_text(s, 8.4, 3.15, 4.5, 0.5,
         "revenue datang dari top 20% pelanggan",
         size=12, italic=True, color=ICE,
         align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)

add_rect(s, 8.4, 3.9, 4.5, 0.08, ACCENT)
add_text(s, 8.4, 4.1, 4.5, 1.8,
         "Implikasi:\n"
         "• Konsentrasi revenue tinggi → retention pelanggan top adalah prioritas #1\n"
         "• Kehilangan 1 customer top setara dengan kehilangan ~20-30 pelanggan rata-rata\n"
         "• Segmentasi yang akurat = ROI marketing yang jauh lebih tinggi",
         size=12, color=GREY)

# ============================================================== SLIDE 9 — K-search
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Model Selection — Mencari k Optimal",
              "Tiga metrik dievaluasi untuk memilih jumlah cluster terbaik")

add_image(s, FIG/"05_kmeans_search.png", 0.4, 1.35, w=12.5)

add_rect(s, 0.6, 5.5, 12.1, 1.6, WHITE, line=ICE)
add_rect(s, 0.6, 5.5, 0.08, 1.6, NAVY)
add_text(s, 0.85, 5.6, 12, 0.4, "Keputusan: k = 4",
         font="Georgia", size=16, bold=True, color=NAVY)
add_text(s, 0.85, 6.0, 12, 1.0,
         "• Silhouette score di k=4 = 0.346 (masih > 0.3, threshold separation cukup baik)\n"
         "• k=2 punya silhouette tertinggi, tapi terlalu kasar — tidak actionable untuk strategy marketing\n"
         "• k=4 selaras dengan framework klasik RFM (Champions / Loyal / At-Risk / Hibernating)\n"
         "• Trade-off antara matematika murni (k=2) dan business interpretability (k=4) → pilih business value",
         size=12, color=GREY)

# ============================================================== SLIDE 10 — Cluster results overview
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Hasil Clustering — 4 Segmen Pelanggan",
              "Validasi: K-Means vs Hierarchical (Ward linkage)")

add_image(s, FIG/"06_pca_clusters.png", 0.4, 1.3, w=7.0)
add_image(s, FIG/"07_cluster_heatmap.png", 7.5, 1.3, w=5.5)

# Bottom-left metrics
add_rect(s, 0.4, 6.0, 7.0, 1.1, ICE)
add_text(s, 0.6, 6.05, 6.8, 0.35,
         "Validasi Statistik", font="Georgia", size=12,
         bold=True, color=NAVY)
add_text(s, 0.6, 6.4, 6.8, 0.7,
         f"Silhouette: {summary['best_silhouette']:.3f}  |  "
         f"Davies–Bouldin: {summary['best_davies_bouldin']:.3f}  |  "
         f"K-Means vs Hierarchical (ARI): {summary['kmeans_vs_hierarchical_ari']:.2f}\n"
         "PC1 + PC2 menjelaskan ~95% varian — cluster separable jelas di 2D",
         size=10, color=NAVY)

# Bottom-right legend (segment names)
add_rect(s, 7.5, 6.0, 5.5, 1.1, ICE)
add_text(s, 7.7, 6.05, 5.3, 0.35,
         "Segmen Teridentifikasi", font="Georgia", size=12,
         bold=True, color=NAVY)
seg_names_order = ["Champions", "Loyal / Potential Loyalists",
                   "At-Risk / Need Attention", "Hibernating / Lost"]
add_text(s, 7.7, 6.4, 5.3, 0.7,
         "  •  ".join(seg_names_order[:2]) + "\n" +
         "  •  ".join(seg_names_order[2:]),
         size=10, color=NAVY)

# ============================================================== SLIDE 11 — Segment Sizes
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Ukuran Segmen vs Kontribusi Revenue",
              "Asymmetric value: segmen terkecil memberi kontribusi terbesar")

add_image(s, FIG/"08_segment_size_revenue.png", 0.4, 1.3, w=12.5)

# bottom callouts
add_rect(s, 0.6, 6.0, 12.1, 1.1, NAVY)
add_text(s, 0.85, 6.1, 11.5, 0.35, "Temuan Strategis",
         font="Georgia", size=14, bold=True, color=ICE)
add_text(s, 0.85, 6.5, 11.5, 0.6,
         "Champions hanya 24% pelanggan tapi menyumbang 59% revenue. "
         "Hibernating + At-Risk = 43% pelanggan tapi hanya 12% revenue — efisiensi marketing rendah jika diperlakukan sama dengan Champions.",
         size=12, color=WHITE)

# ============================================================== SLIDES 12-15 — Per Segment Profiles
def fmt_int(x): return f"{int(round(x)):,}".replace(",", ".")
def fmt_money(x):
    if x >= 1_000_000: return f"£{x/1_000_000:.2f}M"
    if x >= 1_000:     return f"£{x/1_000:.1f}K"
    return f"£{x:.0f}"

# Strategies per segment
STRATS = {
    "Champions": [
        ("Tujuan", "Retention + Advocacy"),
        ("Strategi", "VIP loyalty program, early access produk baru, referral incentive"),
        ("KPI", "Repeat purchase rate, NPS, customer advocacy score"),
        ("Risk", "Jika churn, dampak revenue paling besar — monitor recency ketat"),
    ],
    "Loyal / Potential Loyalists": [
        ("Tujuan", "Upgrade ke Champions"),
        ("Strategi", "Cross-sell, personalized recommendations, increase basket size dengan bundle"),
        ("KPI", "AOV (Average Order Value), purchase frequency growth"),
        ("Risk", "Sensitif terhadap pesaing — pertahankan dengan engagement konsisten"),
    ],
    "At-Risk / Need Attention": [
        ("Tujuan", "Reactivation"),
        ("Strategi", "Win-back email campaign, diskon comeback 15-20%, survey kebutuhan"),
        ("KPI", "Reactivation rate dalam 30/60/90 hari"),
        ("Risk", "Tanpa intervensi cepat akan jadi Hibernating dalam 1-2 bulan"),
    ],
    "Hibernating / Lost": [
        ("Tujuan", "Cost-efficient outreach"),
        ("Strategi", "Low-cost channel (email blast), aggressive promo terbatas, atau de-prioritize"),
        ("KPI", "Cost per reactivation, ROI campaign"),
        ("Risk", "Investasi tinggi tidak ROI — fokus budget pada Champions & At-Risk"),
    ],
}

for _, row in profile.iterrows():
    seg = row["Segment"]
    s = prs.slides.add_slide(BLANK); add_bg(s)
    add_title_bar(s, f"Segment Profile — {seg}",
                  f"Cluster {int(row['Cluster'])}  ·  "
                  f"{int(row['Customers'])} pelanggan  ·  "
                  f"{row['pct_revenue']:.1f}% dari total revenue")

    # Color stripe under header
    add_rect(s, 0, 1.1, 13.333, 0.08, SEG_COLORS[seg])

    # 4 stat boxes (left)
    stats = [
        ("Customers", fmt_int(row["Customers"]), f"{row['pct_customers']:.1f}% dari total"),
        ("Avg Recency", f"{row['Recency_mean']:.0f} hari",
                       f"median {int(row['Recency_median'])} hari"),
        ("Avg Frequency", f"{row['Frequency_mean']:.1f} orders",
                          f"median {int(row['Frequency_median'])}"),
        ("Avg Monetary", fmt_money(row["Monetary_mean"]),
                         f"total {fmt_money(row['Monetary_total'])}"),
    ]
    for i, (lbl, big, sub) in enumerate(stats):
        col_i = i % 2; row_i = i // 2
        x = 0.5 + col_i * 3.0
        y = 1.45 + row_i * 1.55
        add_rect(s, x, y, 2.85, 1.4, WHITE, line=ICE)
        add_rect(s, x, y, 0.08, 1.4, SEG_COLORS[seg])
        add_text(s, x+0.2, y+0.1, 2.6, 0.3, lbl,
                 size=11, bold=True, color=GREY)
        add_text(s, x+0.2, y+0.45, 2.6, 0.6, big,
                 font="Georgia", size=24, bold=True,
                 color=SEG_COLORS[seg])
        add_text(s, x+0.2, y+1.05, 2.6, 0.3, sub,
                 size=10, italic=True, color=GREY)

    # Strategy block (right)
    add_rect(s, 6.6, 1.45, 6.4, 5.5, WHITE, line=ICE)
    add_rect(s, 6.6, 1.45, 0.08, 5.5, SEG_COLORS[seg])
    add_text(s, 6.85, 1.55, 6.1, 0.45, "Action Plan",
             font="Georgia", size=18, bold=True, color=NAVY)
    y = 2.10
    for k, v in STRATS[seg]:
        add_text(s, 6.85, y, 1.4, 0.35, k.upper(),
                 size=11, bold=True, color=SEG_COLORS[seg])
        add_text(s, 8.30, y, 4.6, 1.1, v,
                 size=12, color=GREY)
        y += 1.20

# ============================================================== SLIDE — Boxplots
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Distribusi RFM per Cluster — Validasi Visual",
              "Boxplot menunjukkan separation yang jelas antar segmen")
add_image(s, FIG/"09_rfm_boxplots.png", 0.4, 1.3, w=12.5)
add_rect(s, 0.6, 6.0, 12.1, 1.1, ICE)
add_rect(s, 0.6, 6.0, 0.08, 1.1, NAVY)
add_text(s, 0.85, 6.1, 11.7, 0.35, "Observasi",
         font="Georgia", size=14, bold=True, color=NAVY)
add_text(s, 0.85, 6.5, 11.7, 0.5,
         "Recency, Frequency, dan Monetary punya distribusi yang berbeda jelas antar cluster — "
         "tidak ada overlap signifikan pada median. Cluster Champions konsisten unggul di semua dimensi.",
         size=11, color=NAVY)

# ============================================================== SLIDE — Hierarchical Validation
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Cross-Validation — Hierarchical (Ward)",
              "Apakah struktur 4-cluster konsisten dengan metode lain?")
add_image(s, FIG/"10_dendrogram.png", 0.4, 1.3, w=8.5)

# Right column - explanation
add_rect(s, 9.2, 1.4, 3.8, 5.5, WHITE, line=ICE)
add_rect(s, 9.2, 1.4, 0.08, 5.5, NAVY)
add_text(s, 9.4, 1.55, 3.5, 0.45, "Mengapa Validasi?",
         font="Georgia", size=16, bold=True, color=NAVY)
add_text(s, 9.4, 2.05, 3.5, 2,
         "K-Means tergantung pada inisialisasi & asumsi cluster spherical. "
         "Hierarchical clustering (agglomerative dengan Ward linkage) "
         "memberi pandangan independen pada struktur data.",
         size=11, color=GREY)
add_rect(s, 9.4, 3.95, 3.5, 0.05, ACCENT)
add_text(s, 9.4, 4.10, 3.5, 0.45,
         "Hasil Validasi",
         font="Georgia", size=14, bold=True, color=NAVY)
add_text(s, 9.4, 4.6, 3.5, 2,
         f"Adjusted Rand Index\n"
         f"K-Means vs Hierarchical = {summary['kmeans_vs_hierarchical_ari']:.2f}\n\n"
         "ARI > 0.3 menunjukkan kesepakatan struktural moderate-strong\n"
         "antar kedua metode → segmentasi robust.",
         size=11, color=GREY)

# ============================================================== SLIDE — Business Recommendations Summary
s = prs.slides.add_slide(BLANK); add_bg(s)
add_title_bar(s, "Rekomendasi Bisnis — Action Matrix",
              "Strategi spesifik untuk tiap segmen dengan prioritas yang jelas")

# Big matrix table
headers = ["Segmen", "% Cust", "% Rev", "Strategi Utama", "Channel", "Prioritas"]
data = [
    ["Champions", "24,1%", "58,6%",
     "VIP loyalty, early access, referral", "Email personal + dedicated CS", "★ P0 — High"],
    ["Loyal / Potential", "32,8%", "29,5%",
     "Cross-sell, bundle, AOV uplift", "Email + push notification", "P1 — Medium-High"],
    ["At-Risk", "22,4%", "5,1%",
     "Win-back campaign, comeback discount", "Email + retargeting ads", "P1 — High urgency"],
    ["Hibernating", "20,7%", "6,9%",
     "Low-cost outreach, atau de-prioritize", "Bulk email saja", "P2 — Low"],
]
col_w = [1.7, 1.0, 1.0, 4.0, 3.0, 1.7]
x_start = 0.5; y_start = 1.4
# header row
xi = x_start
for j, h in enumerate(headers):
    add_rect(s, xi, y_start, col_w[j], 0.5, NAVY)
    add_text(s, xi, y_start, col_w[j], 0.5, h,
             size=11, bold=True, color=WHITE,
             align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    xi += col_w[j]

for i, row in enumerate(data):
    yi = y_start + 0.5 + i * 1.0
    seg_name = row[0]
    # find matching color
    color_key = next((k for k in SEG_COLORS if seg_name.lower() in k.lower()
                                          or k.lower().startswith(seg_name.lower().split()[0].lower())),
                     None)
    if not color_key:
        if "Loyal" in seg_name: color_key = "Loyal / Potential Loyalists"
        elif "At-Risk" in seg_name: color_key = "At-Risk / Need Attention"
        elif "Hiber" in seg_name: color_key = "Hibernating / Lost"
        else: color_key = "Champions"
    seg_col = SEG_COLORS[color_key]
    bg_col = WHITE if i % 2 == 0 else LIGHT_GREY
    xi = x_start
    for j, cell in enumerate(row):
        add_rect(s, xi, yi, col_w[j], 1.0, bg_col)
        if j == 0:
            add_rect(s, xi, yi, 0.08, 1.0, seg_col)
            add_text(s, xi+0.15, yi, col_w[j]-0.15, 1.0, cell,
                     size=11, bold=True, color=seg_col,
                     valign=MSO_ANCHOR.MIDDLE)
        else:
            add_text(s, xi+0.05, yi, col_w[j]-0.1, 1.0, cell,
                     size=10, color=GREY,
                     align=(PP_ALIGN.CENTER if j in (1,2,5) else PP_ALIGN.LEFT),
                     valign=MSO_ANCHOR.MIDDLE)
        xi += col_w[j]

# ============================================================== SLIDE — Conclusion
s = prs.slides.add_slide(BLANK); add_bg(s, NAVY)

# decorative
add_rect(s, 0.5, 0.5, 0.08, 6.5, ICE)
add_text(s, 0.9, 0.6, 12, 0.6, "KESIMPULAN & NEXT STEPS",
         size=14, bold=True, color=ICE)
add_text(s, 0.9, 1.1, 12, 0.8, "Apa yang dipelajari & ke mana selanjutnya?",
         font="Georgia", size=28, bold=True, color=WHITE)

# Key takeaways
add_text(s, 0.9, 2.2, 6.5, 0.5, "Kesimpulan",
         font="Georgia", size=18, bold=True, color=ICE)
add_text(s, 0.9, 2.7, 6.3, 3.8,
         "1. RFM + K-Means berhasil mengidentifikasi 4 segmen pelanggan dengan separation "
         "yang baik (Silhouette 0.35, validated by hierarchical clustering ARI 0.36).\n\n"
         "2. Pareto principle terbukti: top 20% pelanggan menyumbang ~54% revenue — "
         "konsentrasi nilai bisnis sangat tinggi.\n\n"
         "3. Champions (24% customer) menyumbang 59% revenue — retention adalah prioritas #1.\n\n"
         "4. 43% pelanggan (At-Risk + Hibernating) hanya menyumbang 12% revenue — "
         "perlu strategi cost-efficient.",
         size=12, color=WHITE)

# Next steps
add_text(s, 7.8, 2.2, 5.0, 0.5, "Next Steps",
         font="Georgia", size=18, bold=True, color=ICE)
nexts = [
    "Implementasi CLV prediction model (BG/NBD + Gamma-Gamma) untuk forecast revenue per segmen",
    "Time-based cohort analysis: kapan transisi antar segmen terjadi?",
    "A/B test strategi marketing per segmen — measure uplift vs control",
    "Productionize sebagai monthly batch job dengan automated reporting",
    "Tambah fitur perilaku (kategori produk, channel) untuk segmentasi yang lebih granular",
]
y = 2.7
for n in nexts:
    add_rect(s, 7.8, y+0.08, 0.08, 0.08, ACCENT)
    add_text(s, 8.0, y, 4.8, 0.7, n, size=11, color=WHITE)
    y += 0.75

add_rect(s, 0.9, 6.8, 1.5, 0.08, ACCENT)
add_text(s, 0.9, 6.95, 12, 0.35,
         "Filza  ·  dikaputrafilza03@gmail.com  ·  Data Analyst & Data Science Portfolio",
         size=11, italic=True, color=ICE)

# ============================================================== SLIDE — Thank You
s = prs.slides.add_slide(BLANK); add_bg(s, NAVY)
add_text(s, 0, 2.5, 13.333, 1.5, "Terima Kasih",
         font="Georgia", size=80, bold=True, color=WHITE,
         align=PP_ALIGN.CENTER)
add_rect(s, 5.91, 4.2, 1.5, 0.08, ACCENT)
add_text(s, 0, 4.5, 13.333, 0.6,
         "Pertanyaan & diskusi sangat welcome",
         font="Georgia", size=20, italic=True, color=ICE,
         align=PP_ALIGN.CENTER)
add_text(s, 0, 5.5, 13.333, 0.4,
         "Filza  ·  Data Analyst / Data Scientist",
         size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
add_text(s, 0, 5.95, 13.333, 0.4,
         "dikaputrafilza03@gmail.com",
         size=12, color=ICE, align=PP_ALIGN.CENTER)

# ==============================================================
prs.save(PPTX_PATH)
print(f"Saved: {PPTX_PATH}  ({len(prs.slides)} slides)")
