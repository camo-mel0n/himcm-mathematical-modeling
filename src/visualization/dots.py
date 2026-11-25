import os

os.environ["SHAPE_RESTORE_SHX"] = "YES"

import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt

# ----------------------------
# Inputs
# ----------------------------
CSV_FILE = "data/raw/nfl_city_data.csv"  # City,Lat,Lon,CWM_Score,PastHost
STATES_SHP = "data/geospatial/us_states/cb_2018_us_state_20m.shp"
OUT_PNG = "figures/maps/nfl_state_hosting_map.png"

# ----------------------------
# Load NFL city points
# ----------------------------
df = pd.read_csv(CSV_FILE)

points = gpd.GeoDataFrame(
    df, geometry=gpd.points_from_xy(df["Lon"], df["Lat"]), crs="EPSG:4326"
).to_crs("EPSG:5070")

# ----------------------------
# Load states polygons (CONUS + DC only)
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
# Assign each city to a state
# ----------------------------
joined = gpd.sjoin(
    points, states[["STUSPS", "geometry"]], how="left", predicate="within"
)

# ----------------------------
# Count NFL cities per state
# ----------------------------
state_counts = joined.groupby("STUSPS").agg(n_cities=("City", "count")).reset_index()

states = states.merge(state_counts, on="STUSPS", how="left")
states["n_cities"] = states["n_cities"].fillna(0).astype(int)

# ----------------------------
# Dot positions (center of state)
# ----------------------------
states["dot_pt"] = states.geometry.representative_point()
states["dot_x"] = states["dot_pt"].x
states["dot_y"] = states["dot_pt"].y

# ----------------------------
# Uniform dot size
# ----------------------------
UNIFORM_SIZE = 300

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

# Only plot states with NFL teams
plot_states = states[states["n_cities"] > 0]

ax.scatter(
    plot_states["dot_x"],
    plot_states["dot_y"],
    s=UNIFORM_SIZE,
    c="#102b5c",
    edgecolors="#0a1930",
    linewidths=0.5,
    zorder=3,
)

# ----------------------------
# Labels ONLY for NFL states
# ----------------------------
for _, r in plot_states.iterrows():
    ax.text(
        r["dot_x"],
        r["dot_y"],
        r["STUSPS"],
        ha="center",
        va="center",
        fontsize=8,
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
