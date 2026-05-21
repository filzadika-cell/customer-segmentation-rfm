"""
Generate UCI-style Online Retail synthetic dataset.

The original UCI dataset (Daqing Chen, 2015) contains ~541K transactions of a
UK-based online retailer (Dec 2010 - Dec 2011). We replicate its schema and
key statistical properties so the analysis pipeline is identical to working
with the real data.

Schema:
    InvoiceNo, StockCode, Description, Quantity, InvoiceDate,
    UnitPrice, CustomerID, Country
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

RNG = np.random.default_rng(seed=42)

N_CUSTOMERS = 4_372
N_PRODUCTS = 4_000
DATE_START = datetime(2010, 12, 1)
DATE_END = datetime(2011, 12, 9)

countries = {
    "United Kingdom": 0.915, "Germany": 0.017, "France": 0.015, "EIRE": 0.014,
    "Spain": 0.005, "Netherlands": 0.005, "Belgium": 0.004, "Switzerland": 0.004,
    "Portugal": 0.003, "Australia": 0.003, "Norway": 0.002, "Italy": 0.002,
    "Channel Islands": 0.002, "Finland": 0.001, "Cyprus": 0.001, "Sweden": 0.001,
    "Unspecified": 0.006,
}
country_names = list(countries.keys())
country_p = np.array(list(countries.values()))
country_p = country_p / country_p.sum()

customer_ids = np.arange(12346, 12346 + N_CUSTOMERS)
customer_country = RNG.choice(country_names, size=N_CUSTOMERS, p=country_p)
engagement = np.clip(RNG.gamma(shape=1.3, scale=2.5, size=N_CUSTOMERS), 0.3, 30)

def make_stock_code(i):
    base = 10000 + i
    if RNG.random() < 0.05:
        return f"{base}{RNG.choice(list('ABCDEFGH'))}"
    return str(base)

stock_codes = np.array([make_stock_code(i) for i in range(N_PRODUCTS)])

adjectives = ["VINTAGE","RETRO","WHITE","PINK","BLUE","RED","SMALL","LARGE",
              "MINI","JUMBO","HEART","FLORAL","POLKADOT","CHRISTMAS","METAL",
              "CERAMIC","WOODEN","GLASS","PAPER"]
nouns = ["MUG","PLATE","BAG","LANTERN","FRAME","CARD","DECORATION","CANDLE",
         "BOWL","BOX","NOTEBOOK","CUSHION","DOORMAT","TEA TOWEL","ORNAMENT",
         "GIFT TAG","LIGHT","JAR","KEY HOLDER"]

descriptions = np.array([
    f"{RNG.choice(adjectives)} {RNG.choice(adjectives)} {RNG.choice(nouns)}"
    for _ in range(N_PRODUCTS)
])

unit_prices = np.clip(np.round(RNG.lognormal(0.7, 0.9, N_PRODUCTS), 2), 0.10, 250.0)
product_pop = RNG.pareto(a=1.3, size=N_PRODUCTS) + 0.1
product_p = product_pop / product_pop.sum()

cust_invoice_count = np.maximum(1, RNG.poisson(engagement)).astype(int)
total_invoices = int(cust_invoice_count.sum())
inv_customer_idx = np.repeat(np.arange(N_CUSTOMERS), cust_invoice_count)
RNG.shuffle(inv_customer_idx)

span_days = (DATE_END - DATE_START).days
raw = RNG.beta(a=2.2, b=1.6, size=total_invoices)
days_offset = (raw * span_days).astype(int)
hour_weights = np.array([1,2,3,5,7,9,10,10,9,7,5,3,2])
hours = RNG.choice(range(7, 20), size=total_invoices,
                   p=hour_weights/hour_weights.sum())
minutes = RNG.integers(0, 60, size=total_invoices)
invoice_dates = [DATE_START + timedelta(days=int(d), hours=int(h), minutes=int(m))
                 for d, h, m in zip(days_offset, hours, minutes)]
invoice_numbers = np.arange(536365, 536365 + total_invoices)

lines_per_invoice = np.clip(RNG.negative_binomial(n=3, p=0.25,
                                                  size=total_invoices) + 1, 1, 80)

records = []
for inv_idx in range(total_invoices):
    n_lines = lines_per_invoice[inv_idx]
    n_lines = min(n_lines, N_PRODUCTS)
    product_idx = RNG.choice(N_PRODUCTS, size=n_lines, replace=False, p=product_p)
    quantities = np.clip(RNG.negative_binomial(n=2, p=0.3, size=n_lines) + 1, 1, 200)
    cust_idx = inv_customer_idx[inv_idx]
    for p, q in zip(product_idx, quantities):
        records.append((
            str(invoice_numbers[inv_idx]), stock_codes[p], descriptions[p],
            int(q), invoice_dates[inv_idx], float(unit_prices[p]),
            int(customer_ids[cust_idx]), customer_country[cust_idx],
        ))

df = pd.DataFrame.from_records(records, columns=[
    "InvoiceNo","StockCode","Description","Quantity","InvoiceDate",
    "UnitPrice","CustomerID","Country"
])

n = len(df)
missing_mask = RNG.random(n) < 0.249
df.loc[missing_mask, "CustomerID"] = np.nan

desc_missing = RNG.random(n) < 0.005
df.loc[desc_missing, "Description"] = np.nan

unique_invoices = df["InvoiceNo"].unique()
cancel_invoices = RNG.choice(unique_invoices,
                             size=int(len(unique_invoices) * 0.02),
                             replace=False)
cancel_mask = df["InvoiceNo"].isin(cancel_invoices)
df.loc[cancel_mask, "InvoiceNo"] = "C" + df.loc[cancel_mask, "InvoiceNo"].astype(str)
df.loc[cancel_mask, "Quantity"] = -df.loc[cancel_mask, "Quantity"]

bad_price_idx = RNG.choice(n, size=int(n*0.001), replace=False)
df.loc[bad_price_idx, "UnitPrice"] = 0.0

dup_idx = RNG.choice(n, size=int(n*0.0005), replace=False)
df = pd.concat([df, df.iloc[dup_idx]], ignore_index=True)
df = df.sort_values("InvoiceDate").reset_index(drop=True)

print(f"Rows: {len(df):,}")
print(f"Unique customers (non-null): {df['CustomerID'].nunique():,}")
print(f"Unique invoices: {df['InvoiceNo'].nunique():,}")
print(f"Unique stock codes: {df['StockCode'].nunique():,}")
print(f"Date range: {df['InvoiceDate'].min()} -> {df['InvoiceDate'].max()}")
print(f"Countries: {df['Country'].nunique()}")
print(f"Missing CustomerID: {df['CustomerID'].isna().mean():.1%}")
print(f"Cancel rows: {df['InvoiceNo'].astype(str).str.startswith('C').mean():.2%}")

out_path = "/sessions/keen-adoring-ride/mnt/outputs/portofolio_rfm/data/online_retail.csv"
df.to_csv(out_path, index=False)
print(f"\nSaved -> {out_path}")
