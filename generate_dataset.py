import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

# ============================================================
# CONFIGURATION
# ============================================================
NUM_RECORDS = 10000

# Geographic hierarchy: Region -> Country
GEOGRAPHY = {
    "North America": ["United States", "Canada", "Mexico"],
    "Europe": ["United Kingdom", "Germany", "France", "Italy", "Spain"],
    "Asia Pacific": ["Japan", "China", "Australia", "India", "South Korea"],
    "Latin America": ["Brazil", "Argentina", "Chile", "Colombia"]
}

# Product hierarchy: Category -> Subcategory
PRODUCTS = {
    "Electronics": ["Phones", "Laptops", "Tablets", "Accessories"],
    "Furniture": ["Chairs", "Desks", "Tables", "Storage"],
    "Office Supplies": ["Paper", "Pens", "Binders", "Envelopes"],
    "Clothing": ["Shirts", "Pants", "Shoes", "Outerwear"]
}

# Customer segments
SEGMENTS = ["Consumer", "Corporate", "Home Office"]

# Price ranges by category (min, max)
PRICE_RANGES = {
    "Electronics": (50, 1500),
    "Furniture": (30, 800),
    "Office Supplies": (2, 50),
    "Clothing": (15, 200)
}

# Cost multiplier (cost as percentage of price)
COST_MULTIPLIERS = {
    "Electronics": (0.55, 0.75),
    "Furniture": (0.45, 0.65),
    "Office Supplies": (0.30, 0.55),
    "Clothing": (0.35, 0.60)
}

# Region weight (some regions sell more)
REGION_WEIGHTS = {
    "North America": 0.35,
    "Europe": 0.30,
    "Asia Pacific": 0.25,
    "Latin America": 0.10
}

# ============================================================
# GENERATE DATA
# ============================================================

print("Generating dataset...")

# Date range: Jan 2022 - Dec 2024
start_date = datetime(2022, 1, 1)
end_date = datetime(2024, 12, 31)
date_range = (end_date - start_date).days

records = []

for i in range(NUM_RECORDS):
    # --- Date ---
    random_days = random.randint(0, date_range)
    order_date = start_date + timedelta(days=random_days)
    year = order_date.year
    quarter = f"Q{(order_date.month - 1) // 3 + 1}"
    month = order_date.month
    month_name = order_date.strftime("%B")

    # --- Geography (weighted) ---
    region = random.choices(
        list(REGION_WEIGHTS.keys()),
        weights=list(REGION_WEIGHTS.values())
    )[0]
    country = random.choice(GEOGRAPHY[region])

    # --- Product ---
    category = random.choice(list(PRODUCTS.keys()))
    subcategory = random.choice(PRODUCTS[category])

    # --- Customer ---
    customer_segment = random.choice(SEGMENTS)

    # --- Measures ---
    price_min, price_max = PRICE_RANGES[category]
    unit_price = round(random.uniform(price_min, price_max), 2)

    quantity = random.randint(1, 10)

    revenue = round(unit_price * quantity, 2)

    cost_min, cost_max = COST_MULTIPLIERS[category]
    cost_ratio = random.uniform(cost_min, cost_max)
    cost = round(revenue * cost_ratio, 2)

    profit = round(revenue - cost, 2)
    profit_margin = round((profit / revenue) * 100, 2) if revenue > 0 else 0

    records.append({
        "order_date": order_date.strftime("%Y-%m-%d"),
        "year": year,
        "quarter": quarter,
        "month": month,
        "month_name": month_name,
        "region": region,
        "country": country,
        "category": category,
        "subcategory": subcategory,
        "customer_segment": customer_segment,
        "quantity": quantity,
        "unit_price": unit_price,
        "revenue": revenue,
        "cost": cost,
        "profit": profit,
        "profit_margin": profit_margin
    })

# ============================================================
# CREATE DATAFRAME AND SAVE
# ============================================================

df = pd.DataFrame(records)

# Sort by date
df = df.sort_values("order_date").reset_index(drop=True)

# Save to CSV
output_path = "data/global_retail_sales.csv"
df.to_csv(output_path, index=False)

# ============================================================
# PRINT SUMMARY
# ============================================================

print(f"\n{'='*50}")
print(f"Dataset generated successfully!")
print(f"{'='*50}")
print(f"Records:    {len(df):,}")
print(f"Date range: {df['order_date'].min()} to {df['order_date'].max()}")
print(f"\nRegions:    {df['region'].nunique()} — {', '.join(df['region'].unique())}")
print(f"Categories: {df['category'].nunique()} — {', '.join(df['category'].unique())}")
print(f"Segments:   {df['customer_segment'].nunique()} — {', '.join(df['customer_segment'].unique())}")
print(f"\nTotal Revenue: ${df['revenue'].sum():,.2f}")
print(f"Total Profit:  ${df['profit'].sum():,.2f}")
print(f"Avg Margin:    {df['profit_margin'].mean():.1f}%")
print(f"\nSaved to: {output_path}")
print(f"{'='*50}")