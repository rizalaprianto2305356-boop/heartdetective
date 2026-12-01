import streamlit as st

from styles.loader import load_design_system

load_design_system()

st.title("Loader Test")
st.write("Jika font, warna, dan CSS sudah aktif, maka loader bekerja dengan baik.")