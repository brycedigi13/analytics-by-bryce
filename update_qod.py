import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from pathlib import Path
import tempfile
import os

SEASON = 2026
MIN_ATTEMPTS = 100

YARD_WEIGHT = 0.67
TD_WEIGHT = 0.33

NAVY = "#091629"
GREEN = "#39FF14"

# ==========================================
# 1. LOAD NFL DATA
# ==========================================

url = (
    "https://github.com/nflverse/nflverse-data/"
    f"releases/download/pbp/play_by_play_{SEASON}.parquet"
)

pbp = pd.read_parquet(url)

df = pbp[
    (pbp["season_type"] == "REG") &
    (pbp["posteam"].notna()) &
    (pbp["play_type"].isin(["pass", "run"]))
].copy()

if df.empty:
    raise ValueError("No regular-season data found.")

week = int(df["week"].max())

# ==========================================
# 2. TEAM OFFENSIVE PRODUCTION
# ==========================================

df["team_yards"] = (
    df["passing_yards"].fillna(0) +
    df["rushing_yards"].fillna(0)
)

df["team_touchdowns"] = (
    df["pass_touchdown"].fillna(0) +
    df["rush_touchdown"].fillna(0)
)

team_stats = df.groupby("posteam").agg(
    team_yards=("team_yards", "sum"),
    team_touchdowns=("team_touchdowns", "sum")
).reset_index()

# ==========================================
# 3. QUARTERBACK PASSING PRODUCTION
# ==========================================

passing = df[
    df["passer_player_id"].notna()
].copy()

passing["official_attempt"] = (
    (passing["pass_attempt"] == 1) &
    (passing["sack"] != 1)
).astype(int)

qb_passing = passing.groupby(
    ["passer_player_id", "posteam"]
).agg(
    player=("passer_player_name", "first"),
    attempts=("official_attempt", "sum"),
    pass_yards=("passing_yards", "sum"),
    pass_tds=("pass_touchdown", "sum")
).reset_index()

# ==========================================
# 4. QUARTERBACK RUSHING PRODUCTION
# ==========================================

rushing = df[
    df["rusher_player_id"].notna()
].copy()

qb_rushing = rushing.groupby(
    ["rusher_player_id", "posteam"]
).agg(
    rush_yards=("rushing_yards", "sum"),
    rush_tds=("rush_touchdown", "sum")
).reset_index()

qb = qb_passing.merge(
    qb_rushing,
    left_on=["passer_player_id", "posteam"],
    right_on=["rusher_player_id", "posteam"],
    how="left",
    validate="one_to_one"
)

qb[["rush_yards", "rush_tds"]] = (
    qb[["rush_yards", "rush_tds"]].fillna(0)
)

qb["qb_yards"] = (
    qb["pass_yards"] + qb["rush_yards"]
)

qb["qb_tds"] = (
    qb["pass_tds"] + qb["rush_tds"]
)

# ==========================================
# 5. QUARTERBACK QUALIFICATIONS
# ==========================================

qb = qb[
    qb["attempts"] ==
    qb.groupby("posteam")["attempts"].transform("max")
].copy()

qb = qb[
    qb["attempts"] >= MIN_ATTEMPTS
].copy()

if qb["posteam"].duplicated().any():
    raise ValueError("Tied qualifying team leaders.")

if qb.empty:
    raise ValueError("No qualifying quarterbacks.")

# ==========================================
# 6. CALCULATE QOD
# ==========================================

qod = qb.merge(
    team_stats,
    on="posteam",
    how="left",
    validate="many_to_one"
)

if (qod["team_yards"] <= 0).any():
    raise ValueError("Invalid team yardage.")

if (qod["team_touchdowns"] <= 0).any():
    raise ValueError("Invalid team touchdown totals.")

qod["yard_share"] = (
    qod["qb_yards"] /
    qod["team_yards"] * 100
)

qod["touchdown_share"] = (
    qod["qb_tds"] /
    qod["team_touchdowns"] * 100
)

qod["QOD"] = (
    YARD_WEIGHT * qod["yard_share"] +
    TD_WEIGHT * qod["touchdown_share"]
)

qod["Rank"] = qod["QOD"].rank(
    ascending=False,
    method="min"
).astype(int)

qod = qod.sort_values(
    ["Rank", "posteam"]
).reset_index(drop=True)

# ==========================================
# 7. BASIC VALIDATION
# ==========================================

if df["posteam"].nunique() != 32:
    raise ValueError("Incomplete NFL team coverage.")

if df.duplicated(["game_id", "play_id"]).any():
    raise ValueError("Duplicate play-by-play records.")

if qod["posteam"].duplicated().any():
    raise ValueError("Duplicate qualifying teams.")

if not (qod["attempts"] >= MIN_ATTEMPTS).all():
    raise ValueError("Invalid quarterback qualifications.")

score_columns = [
    "yard_share",
    "touchdown_share",
    "QOD"
]

if not np.isfinite(qod[score_columns]).all().all():
    raise ValueError("Invalid QOD scores.")

if not qod[score_columns].apply(
    lambda x: x.between(0, 100)
).all().all():
    raise ValueError("Scores outside valid range.")

# ==========================================
# 8. PREPARE LEADERBOARD
# ==========================================

export = qod[[
    "Rank",
    "player",
    "posteam",
    "attempts",
    "QOD",
    "yard_share",
    "touchdown_share",
    "qb_yards",
    "qb_tds",
    "team_yards",
    "team_touchdowns"
]].copy()

export = export.rename(columns={
    "player": "Player",
    "posteam": "Team",
    "attempts": "Pass Attempts",
    "yard_share": "Yard Share",
    "touchdown_share": "TD Share",
    "qb_yards": "QB Yards",
    "qb_tds": "QB TDs",
    "team_yards": "Team Yards",
    "team_touchdowns": "Team TDs"
})

export["Season"] = SEASON
export["Through Week"] = week
export["Status"] = "Provisional"

if export.isna().any().any():
    raise ValueError("Missing leaderboard data.")

# ==========================================
# 9. CREATE TOP 10 GRAPHIC
# ==========================================

top10 = export.head(10)

fig, ax = plt.subplots(
    figsize=(12, 9),
    facecolor=NAVY
)

ax.set_facecolor(NAVY)

positions = np.arange(len(top10))

ax.barh(
    positions,
    top10["QOD"],
    color=GREEN,
    height=0.58
)

labels = [
    f"{rank}. {player} ({team})"
    for rank, player, team in zip(
        top10["Rank"],
        top10["Player"],
        top10["Team"]
    )
]

ax.set_yticks(positions)

ax.set_yticklabels(
    labels,
    fontsize=13,
    color="white"
)

ax.invert_yaxis()

for i, score in enumerate(top10["QOD"]):

    ax.text(
        score + 1.2,
        i,
        f"{score:.2f}",
        color="white",
        fontsize=13,
        fontweight="bold",
        va="center"
    )

ax.set_xlim(0, 105)

ax.set_xticks([0, 20, 40, 60, 80, 100])

ax.tick_params(
    axis="x",
    colors="white",
    labelsize=10,
    length=0
)

ax.tick_params(axis="y", length=0)

ax.set_axisbelow(True)

ax.grid(
    axis="x",
    color="white",
    alpha=0.10
)

for spine in ax.spines.values():
    spine.set_visible(False)

ax.set_xlabel(
    "Quarterback Offensive Dependence Score",
    color="white",
    fontsize=11,
    labelpad=12
)

fig.text(
    0.5, 0.95,
    "QUARTERBACK OFFENSIVE DEPENDENCE",
    ha="center",
    color="white",
    fontsize=21,
    fontweight="bold"
)

fig.text(
    0.5, 0.91,
    f"QOD | {SEASON} NFL Season | Weeks 1–{week}",
    ha="center",
    color=GREEN,
    fontsize=13,
    fontweight="bold"
)

fig.text(
    0.5, 0.875,
    "Which offenses depend most on their quarterback?",
    ha="center",
    color="white",
    fontsize=11
)

fig.text(
    0.5, 0.065,
    "67% Yard Share | 33% Touchdown Share",
    ha="center",
    color="white",
    fontsize=10
)

fig.text(
    0.5, 0.04,
    "Minimum 100 pass attempts | Team-leading passer",
    ha="center",
    color="white",
    fontsize=9
)

fig.text(
    0.025, 0.015,
    "SOURCE: NFLVERSE | PROVISIONAL",
    color="#94A3B8",
    fontsize=8
)

fig.text(
    0.975, 0.015,
    "ANALYTICS BY BRYCE",
    ha="right",
    color=GREEN,
    fontsize=10,
    fontweight="bold"
)

plt.subplots_adjust(
    left=0.24,
    right=0.94,
    top=0.83,
    bottom=0.15
)

# ==========================================
# 10. SAVE PROVISIONAL OUTPUTS
# ==========================================

output_dir = Path("qod_provisional")
output_dir.mkdir(exist_ok=True)

with tempfile.TemporaryDirectory(
    dir=output_dir
) as temp_dir:

    temp_dir = Path(temp_dir)

    csv_path = temp_dir / "qod.csv"
    png_path = temp_dir / "qod.png"

    export.to_csv(csv_path, index=False)

    fig.savefig(
        png_path,
        dpi=300,
        bbox_inches="tight",
        facecolor=NAVY
    )

    if len(pd.read_csv(csv_path)) != len(export):
        raise ValueError("CSV export validation failed.")

    if png_path.stat().st_size == 0:
        raise ValueError("Graphic export failed.")

    os.replace(csv_path, output_dir / "qod.csv")
    os.replace(png_path, output_dir / "qod.png")

plt.close(fig)

print(f"Calculated QOD through week {week}")
print(f"Qualifying quarterbacks: {len(export)}")
print("Basic validation: PASSED")
print("Outputs saved to qod_provisional/")
print("Publication status: PROVISIONAL")
