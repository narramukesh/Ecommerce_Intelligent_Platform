
from pathlib import Path
import pandas as pd
import streamlit as st

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Processed data directory
DATA_DIR = BASE_DIR / "data" / "processed"


@st.cache_data
def load_sales_data():
    file_path = DATA_DIR / "cleaned_sales.parquet"
    return pd.read_parquet(file_path)


@st.cache_data
def load_customer_data():
    file_path = DATA_DIR / "cleaned_customer.parquet"
    return pd.read_parquet(file_path)


@st.cache_data
def load_returns_data():
    file_path = DATA_DIR / "returns_cancellations.parquet"
    return pd.read_parquet(file_path)


def load_all_data():
    sales = load_sales_data()
    customers = load_customer_data()
    returns = load_returns_data()

    return sales, customers, returns
