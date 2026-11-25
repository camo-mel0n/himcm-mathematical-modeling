import os

os.environ["SHAPE_RESTORE_SHX"] = "YES"

import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt

# ----------------------------
# Inputs
# ----------------------------
CSV_FILE = "data/raw/nfl_city_data.csv"
STATES_SHP = "data/geospatial/us_states/cb_2018_us_state_20m.shp"
OUT_PNG = "figures/maps/nfl_city_star_map.png"

# ----------------------------
# Load data
# ----------------------------
df = pd.read_csv(CSV_FILE)

points = gpd.GeoDataFrame(
    df, geometry=gpd.points_from_xy(df["Lon"], df["Lat"]), crs="EPSG:4326"
).to_crs("EPSG:5070")

# ----------------------------
# Handle overlapping teams (LA, NY)
# ----------------------------
offsets = {
    # Los Angeles
    "LAR": (-40000, 15000),
    "LAC": (40000, -15000),
    # New York
    "NYG": (-35000, 20000),
    "NYJ": (35000, -20000),
}

points["plot_x"] = points.geometry.x
points["plot_y"] = points.geometry.y

for i, row in points.iterrows():
    team = row["Team"]
    if team in offsets:
        dx, dy = offsets[team]
        points.at[i, "plot_x"] += dx
        points.at[i, "plot_y"] += dy

# ----------------------------
# Load states (CONUS only)
# ----------------------------
states = gpd.read_file(STATES_SHP).to_crs("EPSG:5070")

conus_dc = {
    "AL",
    "AZ",
    "AR",
    "CA",
    "CO",
    "CT",
    "DE",
    "DC",
    "FL",
    "GA",
    "ID",
    "IL",
    "IN",
    "IA",
    "KS",
    "KY",
    "LA",
    "ME",
    "MD",
    "MA",
    "MI",
    "MN",
    "MS",
    "MO",
    "MT",
    "NE",
    "NV",
    "NH",
    "NJ",
    "NM",
    "NY",
    "NC",
    "ND",
    "OH",
    "OK",
    "OR",
    "PA",
    "RI",
    "SC",
    "SD",
    "TN",
    "TX",
    "UT",
    "VT",
    "VA",
    "WA",
    "WV",
    "WI",
    "WY",
}

states = states[states["STUSPS"].isin(conus_dc)].copy()

# ----------------------------
# Plot
# ----------------------------
fig, ax = plt.subplots(figsize=(12, 7))
ax.set_facecolor("white")
fig.patch.set_facecolor("white")

# States background
states.plot(
    ax=ax,
    color="#e6e6e6",
    edgecolor="#6a6a6a",
    linewidth=0.75,
    zorder=1,
)

# ----------------------------
# Plot stars
# ----------------------------
STAR_SIZE = 1750

ax.scatter(
    points["plot_x"],
    points["plot_y"],
    s=STAR_SIZE,
    c="#102b5c",
    edgecolors="#081830",
    linewidths=0.8,
    marker="*",
    zorder=3,
)

# ----------------------------
# Labels (fit inside stars)
# ----------------------------
FONT_SIZE = 9

for _, r in points.iterrows():
    ax.text(
        r["plot_x"],
        r["plot_y"],
        r["Team"],
        ha="center",
        va="center",
        fontsize=FONT_SIZE,
        color="white",
        fontweight="bold",
        zorder=4,
    )

# ----------------------------
# Zoom to CONUS
# ----------------------------
minx, miny, maxx, maxy = states.total_bounds
mx = (maxx - minx) * 0.03
my = (maxy - miny) * 0.03

ax.set_xlim(minx - mx, maxx + mx)
ax.set_ylim(miny - my, maxy + my)

ax.set_axis_off()

# ----------------------------
# Save
# ----------------------------
plt.tight_layout()
plt.savefig(OUT_PNG, dpi=300, facecolor="white")
plt.show()

print(f"Saved: {OUT_PNG}")
