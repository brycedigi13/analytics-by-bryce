
import streamlit as st
import pandas as pd
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
logo = BASE / "White Stadium Analytics Logo.png"

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Analytics by Bryce",
    page_icon=Image.open(BASE / "finalstadiumlogo.png"),
    layout="wide"
)

# WEBSITE STYLING
st.markdown("""
<style>
.stApp {
    background-color: #091629;
    color: white;
}

h1, h2, h3 {
    color: #39FF14 !important;
}

.stMarkdown p {
    color: #E2E8F0;
}

[data-testid="stHeader"] {
    background-color: #091629;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #152740;
    border-radius: 12px;
}

.stButton button, .stDownloadButton button {
    background-color: #152740;
    color: white;
    border: 1px solid #39FF14;
    border-radius: 8px;
}

.stButton button:hover, .stDownloadButton button:hover {
    background-color: #39FF14;
    color: #091629;
}

[data-baseweb="tab-list"] {
    gap: 20px;
}

[data-baseweb="tab"] {
    color: white;
}

[data-baseweb="tab-highlight"] {
    background-color: #39FF14;
}
</style>
""", unsafe_allow_html=True)

# NAVIGATION
if "page" not in st.session_state:
    st.session_state.page = "Home"

if "metric" not in st.session_state:
    st.session_state.metric = "RER"

def navigate(page, metric=None):
    st.session_state.page = page
    if metric:
        st.session_state.metric = metric

st.markdown("""
<style>
.st-key-main_navigation {
    position: fixed !important;
    top: 0 !important;
    left: 0;
    right: 0;
    width: 100%;
    z-index: 999999;
    background-color: #060F1D;
    padding: 12px 30px;
    border-bottom: 2px solid #39FF14;
    box-sizing: border-box;
}

[data-testid="stHeader"] {
    display: none;
}

[data-testid="stMainBlockContainer"] {
    padding-top: 40px !important;
}

.st-key-main_navigation button {
    background: transparent !important;
    border: none !important;
    border-radius: 0 !important;
    color: white !important;
    font-size: 16px;
    font-weight: 600;
}

.st-key-main_navigation button:hover {
    color: #39FF14 !important;
}

.st-key-main_navigation button[kind="primary"] {
    color: #39FF14 !important;
    border-bottom: 3px solid #39FF14 !important;
}
</style>
""", unsafe_allow_html=True)

with st.container(key="main_navigation"):
    nav = st.columns(5)

    for col, page in zip(nav, ["Home", "NFL", "NCAAB", "Media", "About"]):
        with col:
            st.button(
                page,
                use_container_width=True,
                type="primary" if st.session_state.page == page else "secondary",
                on_click=navigate,
                args=(page,),
                key=f"nav_{page}"
            )

st.divider()

# WEBSITE HEADER
logo_col, title_col = st.columns([1, 5])

with logo_col:
    if logo.exists():
        st.image(str(logo), width=180)

with title_col:
    st.title("ANALYTICS BY BRYCE")
    st.subheader("Beyond the Box Score")
    st.write("Original metrics. Advanced analytics. A deeper look at the game.")

st.divider()

# LEADERBOARD FUNCTION
def show_leaderboard(metric):
    image = BASE / f"{metric}_Top15.png"

    if image.exists():
        st.image(str(image), width=800)

        st.download_button(
            "Download Leaderboard",
            data=image.read_bytes(),
            file_name=image.name,
            mime="image/png",
            key=f"download_{metric}"
        )
    else:
        st.info("Rankings will appear after the first successful data update.")

# HOME PAGE
if st.session_state.page == "Home":

    st.header("A Deeper Look at the Game")

    st.write("""
    Analytics by Bryce is an independent sports analytics
    platform dedicated to evaluating performance through
    original statistical metrics and data-driven insights.
    """)

    st.header("Explore Sports")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.header("🏈 NFL")
            st.write("Advanced football analytics and player efficiency rankings.")
            st.button(
                "Explore NFL",
                use_container_width=True,
                on_click=navigate,
                args=("NFL",)
            )

    with col2:
        with st.container(border=True):
            st.header("🏀 College Basketball")
            st.write("Original college basketball metrics and team performance analysis.")
            st.button(
                "Explore NCAAB",
                use_container_width=True,
                on_click=navigate,
                args=("NCAAB",)
            )

    st.header("Featured Metrics")

    metrics = [
        ("RER", "Receiver Efficiency Rating",
         "Evaluating wide receiver efficiency."),
        ("RBER", "Running Back Efficiency Rating",
         "Evaluating running back efficiency."),
        ("QOD", "Quarterback Offensive Dependence",
         "Measuring quarterback contribution to team offense.")
    ]

    for i in range(0, len(metrics), 2):
        columns = st.columns(2)

        for col, (abbr, name, description) in zip(columns, metrics[i:i+2]):
            with col:
                with st.container(border=True):
                    st.header(abbr)
                    st.subheader(name)
                    st.write(description)

                    if abbr in ["RER", "RBER", "QOD"]:
                        st.button(
                            "View Rankings",
                            key=f"home_{abbr}",
                            use_container_width=True,
                            on_click=navigate,
                            args=("NFL", abbr)
                        )
                    else:
                        st.caption("Coming Soon")

# NFL PAGE
elif st.session_state.page == "NFL":

    st.header("NFL Analytics")
    st.caption("2026 NFL Season | RER and RBER scheduled to update every Wednesday")

    metric_columns = st.columns(3)

    for col, metric in zip(metric_columns, ["RER", "RBER", "QOD"]):
        with col:
            st.button(
                metric,
                key=f"metric_{metric}",
                use_container_width=True,
                type="primary" if st.session_state.metric == metric else "secondary",
                on_click=navigate,
                args=("NFL", metric)
            )

    st.divider()

    # RER
    if st.session_state.metric == "RER":

        st.header("Receiver Efficiency Rating (RER)")

        st.write("""
        RER evaluates wide receiver performance across
        six weighted statistical categories.
        """)

        show_leaderboard("RER")

        with st.expander("RER Methodology"):
            st.markdown("""
            - Yards per target: 25%
            - YAC per reception: 25%
            - Catch rate: 15%
            - Yards per reception: 15%
            - First downs per target: 10%
            - Touchdowns per reception: 10%

            **Minimum qualification:** Four targets per NFL week,
            with a minimum of 15 total targets.

            **Data source:** NFLverse.
            """)

    # RBER
    elif st.session_state.metric == "RBER":

        st.header("Running Back Efficiency Rating (RBER)")

        st.write("""
        RBER evaluates running back performance across
        five weighted statistical categories.
        """)

        show_leaderboard("RBER")

        with st.expander("RBER Methodology"):
            st.markdown("""
            - Yards per carry: 30%
            - Explosive run rate: 25%
            - First downs per carry: 15%
            - Yards per reception: 15%
            - Touchdowns per carry: 15%

            **Minimum qualification:** Six carries per NFL week,
            with a minimum of 15 total carries.

            **Data source:** NFLverse.
            """)

    # QOD
    elif st.session_state.metric == "QOD":

        st.header("Quarterback Offensive Dependence (QOD)")
        st.write("Measuring how heavily an offense relies on its quarterback.")
        qod_csv = BASE / "qod.csv"
        qod_image = BASE / "qod.png"

        if qod_csv.exists() and qod_image.exists():
            try:
                rankings = pd.read_csv(qod_csv)
                required = {"Rank", "Player", "Team", "QOD", "Yard Share",
                            "TD Share", "Pass Attempts", "QB Yards", "QB TDs",
                            "Team Yards", "Team TDs", "Season", "Through Week", "Status"}
                if not required.issubset(rankings.columns) or rankings.empty:
                    raise ValueError("Incomplete QOD file")
                if (rankings[list(required)].isna().any().any()
                        or not rankings["Status"].eq("Verified").all()
                        or rankings["Season"].nunique() != 1
                        or rankings["Through Week"].nunique() != 1):
                    raise ValueError("QOD publication requirements not met")
                season = int(rankings["Season"].iloc[0])
                week = int(rankings["Through Week"].iloc[0])
                st.caption(f"{season} NFL Season | Through Week {week}")
                st.image(str(qod_image), width=800)
                st.download_button("Download Graphic", qod_image.read_bytes(),
                                   file_name="qod.png", mime="image/png", key="qod_png")
                st.subheader("Full QOD Rankings")
                search = st.text_input("Search by player or team", key="qod_search")
                shown = rankings.copy()
                if search.strip():
                    shown = shown[shown["Player"].str.contains(search.strip(), case=False, regex=False)
                                  | shown["Team"].str.contains(search.strip(), case=False, regex=False)]
                columns = ["Rank", "Player", "Team", "QOD", "Yard Share", "TD Share",
                           "Pass Attempts", "QB Yards", "QB TDs", "Team Yards", "Team TDs"]
                st.dataframe(shown[columns], hide_index=True, use_container_width=True,
                             column_config={c: st.column_config.NumberColumn(format="%.2f")
                                            for c in ["QOD", "Yard Share", "TD Share"]})
                st.download_button("Download Full Rankings (CSV)", qod_csv.read_bytes(),
                                   file_name="qod.csv", mime="text/csv", key="qod_csv")
            except (ValueError, OSError, KeyError, TypeError):
                st.info("QOD rankings are awaiting data verification.")
        else:
            st.info("QOD rankings will appear after data verification is complete.")

        with st.expander("QOD Methodology"):
            st.markdown("""
            QOD measures the share of team offensive production attributable to its leading passer.

            - **Yard share: 67%** — QB passing and rushing yards divided by team passing and rushing yards.
            - **Touchdown share: 33%** — QB passing and rushing touchdowns divided by team passing and rushing touchdowns.

            **Minimum qualification:** 100 regular-season pass attempts and the most pass attempts on the team. Maximum one qualifying passer per team. A player may qualify for multiple teams separately.

            **Note:** Yardage uses passing plus rushing yards, not net team offensive yards after sacks. QOD measures offensive dependence, not quarterback quality.

            **Data source:** NFLverse.
            """)

# COLLEGE BASKETBALL PAGE
elif st.session_state.page == "NCAAB":

    st.header("College Basketball Analytics")

    st.write("""
    Original statistical metrics, team rankings,
    and advanced college basketball analysis.
    """)

    st.info("APEX: Accomplishment and Perfomance Evaluation Index COMING SOON")

# MEDIA PAGE
elif st.session_state.page == "Media":

    st.header("Media & Content")

    st.write("""
    Stay connected with Analytics by Bryce across
    social media for original sports analysis,
    player rankings, and advanced statistics.
    """)

    st.subheader("Follow Me")

    col1, col2, col3 = st.columns(3)

    with col1:
        with st.container(border=True):
            st.subheader("📸 Instagram")
            st.write("@analyticsbybryce")
            st.link_button(
                "Follow on Instagram",
                "https://www.instagram.com/analyticsbybryce/",
                use_container_width=True
            )

    with col2:
        with st.container(border=True):
            st.subheader("𝕏 Twitter/X")
            st.write("@analyticbybryce")
            st.link_button(
                "Follow on X",
                "https://x.com/analyticbybryce",
                use_container_width=True
            )

    with col3:
        with st.container(border=True):
            st.subheader("🎵 TikTok")
            st.write("@analyticsbybryce")
            st.link_button(
                "Follow on TikTok",
                "https://www.tiktok.com/@analyticsbybryce",
                use_container_width=True
            )

    st.divider()

    st.header("Featured Videos")
    st.info("Featured video content coming soon.")

# ABOUT PAGE
elif st.session_state.page == "About":

    st.header("About Analytics by Bryce")
    st.image(str(BASE / "whitebackgroundlogoABB.jpg"), width=350)
    
    st.write("""
    Analytics by Bryce was created to explore sports
    beyond traditional box score statistics through
    original metrics, advanced analytics, and
    data-driven storytelling.
    """)

    st.header("Meet the Founder")

    st.subheader("Bryce DiGiovanna")

    st.write("""
    I am an Analytics and Information Management student
    at the University of Connecticut with a passion for
    sports and data analytics.

    I created Analytics by Bryce to combine these interests,
    develop original statistical metrics, and provide
    new perspectives on athletic performance.
    """)

# FOOTER
st.divider()

st.caption(
    "© 2026 Analytics by Bryce | Beyond the Box Score"
)
