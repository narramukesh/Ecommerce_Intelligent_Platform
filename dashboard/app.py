
import streamlit as st

from data_loader import load_all_data

st.title("Ecommerce Intelligence Platform")

sales, customers, returns = load_all_data()

st.success("All datasets loaded successfully!")

st.write("Sales Dataset:", sales.shape)
st.write("Customer Dataset:", customers.shape)
st.write("Returns Dataset:", returns.shape)

st.subheader("Sales Data Preview")
st.dataframe(sales.head())
