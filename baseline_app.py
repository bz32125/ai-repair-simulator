"""Baseline pa IA (për krahasim me asistentin).  Run: streamlit run baseline_app.py"""
import streamlit as st

from baseline import baseline

st.set_page_config(page_title="Baseline pa IA", page_icon="📋")
st.title("📋 Baseline pa IA")
st.caption("Zgjidh objektin nga lista dhe ndiq checklist-ën fikse. Pa foto, pa pyetje, pa planifikues.")

data = baseline.load()["objects"]
obj = st.selectbox("Cili objekt ka problem?", list(data), format_func=lambda o: data[o]["name"])
st.subheader(data[obj]["name"])
done = [st.checkbox(f"{i + 1}. {s}", key=f"{obj}_{i}") for i, s in enumerate(data[obj]["steps"])]
st.progress(sum(done) / len(done), text=f"{sum(done)}/{len(done)} hapa")
if all(done):
    st.success("Checklist-a u plotësua.")
