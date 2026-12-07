import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Analytics by Bryce",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #091629;
    color: white;
}
h1, h2, h3 {
    color: #39FF14 !important;
}
</style>
""", unsafe_allow_html=True)

st.title("ANALYTICS BY BRYCE")
st.subheader("Beyond the Box Score")
st.write("Original metrics. Advanced analytics. A deeper look at the game.")

st.divider()

st.header("NFL | Receiver Efficiency Rating (RER)")

st.write("""
Receiver Efficiency Rating (RER) evaluates wide receiver
performance across six weighted statistical categories.
""")

if Path("RER_Top15.png").exists():
    st.image("RER_Top15.png", width=800)

    st.download_button(
        "Download Leaderboard",
        data=Path("RER_Top15.png").read_bytes(),
        file_name="RER_Top15.png",
        mime="image/png"
    )
else:
    st.info("Rankings will appear after the first data update.")

with st.expander("RER Methodology"):
    st.write("""
    - Yards per target: 25%
    - YAC per reception: 25%
    - Catch rate: 15%
    - Yards per reception: 15%
    - First downs per target: 10%
    - Touchdowns per reception: 10%

    Minimum qualification: 4 targets per NFL week, with a minimum of 15 total targets.    Data source: NFLverse.
    """)

st.divider()
st.caption("Analytics by Bryce | Original Sports Analytics")
