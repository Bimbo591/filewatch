import pandas as pd
import streamlit as st
from log_parser import parse_log

st.set_page_config(page_title="FileWatch Dashboard", layout="wide")
st.title("FileWatch: Integrity Dashboard")

df = parse_log()

if df.empty:
    st.warning("No change events found in filewatch.log yet.")
    st.stop()

# Counts by type
st.subheader("Counts by type")
counts = df["type"].value_counts()
c1, c2, c3 = st.columns(3)
c1.metric("Added", int(counts.get("ADDED", 0)))
c2.metric("Modified", int(counts.get("MODIFIED", 0)))
c3.metric("Deleted", int(counts.get("DELETED", 0)))

# Latest changes
st.subheader("Latest changes")
st.dataframe(df.sort_values("time", ascending=False), use_container_width=True)

# Timeline (events per minute, split by type)
st.subheader("Timeline")
timeline = (
    df.set_index("time")
    .groupby([pd.Grouper(freq="min"), "type"])
    .size()
    .unstack(fill_value=0)
)
st.bar_chart(timeline)
from report import generate_report

st.subheader("Report")
if st.button("Generate integrity report"):
    path = generate_report()
    st.success(f"Report saved as {path}")
    with open(path, encoding="utf-8") as f:
        st.download_button("Download report", f.read(), file_name=path)