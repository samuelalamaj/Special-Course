import pandas as pd
import streamlit as st

# ============================================================
# DATA LOADING (cached so it only loads once)
# ============================================================

@st.cache_data
def load_data():
    """Load the Global Retail Sales dataset and return a DataFrame."""
    df = pd.read_csv("data/global_retail_sales.csv")
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


# ============================================================
# DATASET SCHEMA (used by the LLM to understand the data)
# ============================================================

SCHEMA_INFO = """
DATASET: Global Retail Sales
RECORDS: 10,000 transactions
TIME PERIOD: January 2022 - December 2024

COLUMNS:
── Dimensions (for grouping & filtering) ──
  order_date       : datetime  — Full date of the transaction
  year             : int       — 2022, 2023, or 2024
  quarter          : str       — Q1, Q2, Q3, Q4
  month            : int       — 1 through 12
  month_name       : str       — January through December
  region           : str       — North America, Europe, Asia Pacific, Latin America
  country          : str       — 17 countries across 4 regions
  category         : str       — Electronics, Furniture, Office Supplies, Clothing
  subcategory      : str       — 4 subcategories per category (16 total)
  customer_segment : str       — Consumer, Corporate, Home Office

── Measures (numeric values to analyze) ──
  quantity         : int       — Number of units sold (1-10)
  unit_price       : float     — Price per unit in USD
  revenue          : float     — Total sale amount (quantity × unit_price)
  cost             : float     — Cost of goods sold
  profit           : float     — Revenue minus cost
  profit_margin    : float     — Profit as percentage of revenue

HIERARCHIES:
  Time:      Year → Quarter → Month
  Geography: Region → Country
  Product:   Category → Subcategory

REGIONS AND COUNTRIES:
  North America : United States, Canada, Mexico
  Europe        : United Kingdom, Germany, France, Italy, Spain
  Asia Pacific  : Japan, China, Australia, India, South Korea
  Latin America : Brazil, Argentina, Chile, Colombia

CATEGORIES AND SUBCATEGORIES:
  Electronics    : Phones, Laptops, Tablets, Accessories
  Furniture      : Chairs, Desks, Tables, Storage
  Office Supplies: Paper, Pens, Binders, Envelopes
  Clothing       : Shirts, Pants, Shoes, Outerwear

CUSTOMER SEGMENTS:
  Consumer, Corporate, Home Office
"""


# ============================================================
# DATASET OVERVIEW (for the Streamlit sidebar)
# ============================================================

def get_dataset_overview(df):
    """Return a dictionary with key stats about the dataset."""
    return {
        "Total Records": f"{len(df):,}",
        "Date Range": f"{df['order_date'].min().strftime('%Y-%m-%d')} to {df['order_date'].max().strftime('%Y-%m-%d')}",
        "Total Revenue": f"${df['revenue'].sum():,.2f}",
        "Total Profit": f"${df['profit'].sum():,.2f}",
        "Avg Profit Margin": f"{df['profit_margin'].mean():.1f}%",
        "Regions": f"{df['region'].nunique()}",
        "Countries": f"{df['country'].nunique()}",
        "Categories": f"{df['category'].nunique()}",
        "Customer Segments": f"{df['customer_segment'].nunique()}"
    }


def get_sample_rows(df, n=5):
    """Return a sample of n rows from the dataset."""
    return df.sample(n, random_state=42)


def get_column_info(df):
    """Return a summary of columns with types and unique counts."""
    info = []
    for col in df.columns:
        info.append({
            "Column": col,
            "Type": str(df[col].dtype),
            "Unique Values": df[col].nunique(),
            "Sample": str(df[col].iloc[0])
        })
    return pd.DataFrame(info)