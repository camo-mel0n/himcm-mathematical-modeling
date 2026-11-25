import os

os.environ["SHAPE_RESTORE_SHX"] = "YES"

import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import matplotlib.colors as mcolors
from matplotlib.patches import Rectangle
from matplotlib.cm import ScalarMappable
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

# ----------------------------
# Inputs
# ----------------------------
CSV_FILE = "data/raw/nfl_city_data.csv"  # City,Lat,Lon,CWM_Score,PastHost
STATES_SHP = "data/geospatial/us_states/cb_2018_us_state_20m.shp"  # Census states shapefile bundle
OUT_PNG = "figures/maps/nfl_state_sustainability_map.png"

# ----------------------------
# Legend size control
# ----------------------------
LEGEND_SCALE = 1.35

# ----------------------------
# Load NFL city points
# ----------------------------
df = pd.read_csv(CSV_FILE)

df["PastHost"] = (
    df["PastHost"]
    .astype(str)
    .str.strip()
    .str.upper()
    .isin(["TRUE", "1", "YES", "Y", "T"])
)

points = gpd.GeoDataFrame(
    df, geometry=gpd.points_from_xy(df["Lon"], df["Lat"]), crs="EPSG:4326"
).to_crs("EPSG:5070")

# ----------------------------
# Load states polygons
# ----------------------------
states = gpd.read_file(STATES_SHP).to_crs("EPSG:5070")

if "STUSPS" not in states.columns:
    raise ValueError(
        f"States shapefile missing STUSPS column. Columns: {list(states.columns)}"
    )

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
# Assign cities to states
# ----------------------------
joined = gpd.sjoin(
    points, states[["STUSPS", "geometry"]], how="left", predicate="within"
)

# ----------------------------
# Aggregate stats
# ----------------------------
state_stats = (
    joined.groupby("STUSPS")
    .agg(
        hosted=("PastHost", "max"),
        mean_score=("CWM_Score", "mean"),
        n_cities=("City", "count"),
    )
    .reset_index()
)

states = states.merge(state_stats, on="STUSPS", how="left")

states["hosted"] = states["hosted"].fillna(False)
states["mean_score"] = states["mean_score"].fillna(0.0)
states["n_cities"] = states["n_cities"].fillna(0).astype(int)

# ----------------------------
# Color setup
# ----------------------------
greens = plt.get_cmap("Greens")
reds = plt.get_cmap("Reds")

has_team = states["n_cities"] > 0
score_vals = states.loc[has_team, "mean_score"]

if len(score_vals) == 0 or score_vals.max() == score_vals.min():
    norm = mcolors.Normalize(vmin=0, vmax=1)
else:
    norm = mcolors.Normalize(vmin=score_vals.min(), vmax=score_vals.max())


def state_color(row):
    if row["n_cities"] == 0:
        return "#eeeeee"
    t = float(norm(row["mean_score"]))
    t = 0.2 + 0.75 * t
    return greens(t) if row["hosted"] else reds(t)


states["facecolor"] = states.apply(state_color, axis=1)

# ----------------------------
# Plot map
# ----------------------------
fig, ax = plt.subplots(figsize=(12, 7))
ax.set_facecolor("#f7f7f7")

states.plot(ax=ax, color=states["facecolor"], edgecolor="#444444", linewidth=0.7)

# ----------------------------
# Labels
# ----------------------------
label_pts = states.copy()
label_pts["rep"] = label_pts.geometry.representative_point()

crowded = {"CT", "RI", "MA", "NJ", "DE", "MD", "DC"}

offsets = {
    "MA": (22, 10),
    "RI": (30, -2),
    "CT": (18, -12),
    "NJ": (20, -18),
    "DE": (22, -30),
    "MD": (-10, -32),
    "DC": (-25, -20),
}

for _, r in label_pts.iterrows():

    abbr = r["STUSPS"]
    x, y = r["rep"].x, r["rep"].y

    if abbr in crowded:

        dx, dy = offsets.get(abbr, (20, 0))

        ax.annotate(
            abbr,
            xy=(x, y),
            xytext=(dx, dy),
            textcoords="offset points",
            ha="center",
            va="center",
            fontsize=7,
            color="#222222",
            arrowprops=dict(
                arrowstyle="-",
                color="#333333",
                lw=0.6,
                shrinkA=0,
                shrinkB=0,
            ),
        )

    else:

        ax.text(x, y, abbr, ha="center", va="center", fontsize=7, color="#222222")

# ----------------------------
# Zoom
# ----------------------------
minx, miny, maxx, maxy = states.total_bounds

mx = (maxx - minx) * 0.03
my = (maxy - miny) * 0.03

ax.set_xlim(minx - mx, maxx + mx)
ax.set_ylim(miny - my, maxy + my)

ax.set_axis_off()

# ----------------------------
# Legend
# ----------------------------
legend_width = f"{22 * LEGEND_SCALE}%"
legend_height = f"{12 * LEGEND_SCALE}%"

leg_ax = inset_axes(
    ax,
    width=legend_width,
    height=legend_height,
    loc="lower left",
    borderpad=0.6,
)

leg_ax.set_axis_off()

leg_ax.add_patch(
    Rectangle((0, 0), 1, 1, facecolor="white", edgecolor="#444444", linewidth=1.0)
)

green_cax = leg_ax.inset_axes([0.06, 0.67, 0.32, 0.18])
red_cax = leg_ax.inset_axes([0.06, 0.37, 0.32, 0.18])

leg_ax.add_patch(
    Rectangle(
        (0.06, 0.12),
        0.32,
        0.18,
        facecolor="#eeeeee",
        edgecolor="#444444",
        linewidth=0.6,
    )
)

sm_green = ScalarMappable(norm=norm, cmap=greens)
sm_green.set_array([])

sm_red = ScalarMappable(norm=norm, cmap=reds)
sm_red.set_array([])

cbg = plt.colorbar(sm_green, cax=green_cax, orientation="horizontal")
cbr = plt.colorbar(sm_red, cax=red_cax, orientation="horizontal")

cbg.set_ticks([])
cbr.set_ticks([])

for cax in (green_cax, red_cax):

    for spine in cax.spines.values():

        spine.set_edgecolor("#444444")
        spine.set_linewidth(0.6)

legend_fontsize = 9 * LEGEND_SCALE

leg_ax.text(
    0.38, 0.76, "  = past host", fontsize=legend_fontsize, va="center", color="#222222"
)
leg_ax.text(
    0.38, 0.46, "  = not hosted", fontsize=legend_fontsize, va="center", color="#222222"
)
leg_ax.text(
    0.38, 0.21, "  = no teams", fontsize=legend_fontsize, va="center", color="#222222"
)

# ----------------------------
# Save
# ----------------------------
plt.tight_layout()

plt.savefig(OUT_PNG, dpi=300, facecolor="white")

plt.show()

print(f"Saved: {OUT_PNG}")
