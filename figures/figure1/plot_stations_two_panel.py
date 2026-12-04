"""Draw the regional and teleseismic stations used in the Mendocino inversion."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import numpy as np
from adjustText import adjust_text
from matplotlib.path import Path as PlotPath
from matplotlib.transforms import Affine2D
from pyproj import Geod

SOURCE_CSV = Path(__file__).with_name("kinematic_inv_stations.csv")


EPICENTER = (-125.022, 40.374)
GEOGRAPHIC = ccrs.PlateCarree()
STYLES = {
    "SM": ("^", 38, "#2166ac", "Strong motion"),
    "GPS": ("o", 27, "#00875c", "GNSS"),
    "surf": ("^", 35, "#252932", "Surface waves"),
    "body": ("s", 14, "#58d7e9", "Body waves"),
}


def add_basemap(ax, scale, grid_step, labels=False):
    ax.set_facecolor("#e6f1f6")
    # Export the detailed coastline and land polygons as a single raster layer.
    # Gridlines, station markers, callouts, and labels retain their vector form.
    ax.add_feature(
        cfeature.LAND.with_scale(scale), facecolor="#e8e5de", zorder=0.5,
    )
    ax.coastlines(resolution=scale, color="#677780", linewidth=0.55, zorder=1)
    ax.set_rasterization_zorder(1.25)
    grid = ax.gridlines(
        xlocs=np.arange(-180, 181, grid_step),
        ylocs=np.arange(-80, 81, grid_step),
        draw_labels=labels, linewidth=0.45, color="#7d929b", alpha=0.5,
    )
    if labels:
        grid.top_labels = False
        grid.right_labels = False
        grid.xlabel_style = grid.ylabel_style = {"size": 8, "color": "#43545d"}


def add_scale_bar(ax, distance_km=50):
    """Draw a scale measured along the bar's latitude on the WGS84 ellipsoid."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    width, height = x1 - x0, y1 - y0
    x_right = x1 - 0.06 * width
    y = y0 + 0.065 * height
    lon_right, lat = GEOGRAPHIC.transform_point(x_right, y, ax.projection)
    geod = Geod(ellps="WGS84")
    lower, upper = lon_right - 5, lon_right
    for _ in range(32):
        lon_left = (lower + upper) / 2
        distance_m = geod.inv(lon_left, lat, lon_right, lat)[2]
        if distance_m > distance_km * 1000:
            lower = lon_left
        else:
            upper = lon_left
    x_left, _ = ax.projection.transform_point(lon_left, lat, GEOGRAPHIC)
    ax.hlines(y, x_left, x_right, color="#17232b", linewidth=1.5, zorder=7)
    tick = 0.008 * height
    ax.vlines([x_left, x_right], y - tick, y + tick, color="#17232b", linewidth=1, zorder=7)
    ax.annotate(
        f"{distance_km} km", ((x_left + x_right) / 2, y),
        xytext=(0, 5), textcoords="offset points", ha="center", va="bottom",
        fontsize=8, color="#17232b", zorder=8,
    )


def draw_stations(ax, stations, kinds, label_size):
    names_by_location = defaultdict(list)
    marker_xy = []
    for kind in kinds:
        ids, lons, lats = zip(*stations[kind])
        marker, size, color, label = STYLES[kind]
        ax.scatter(
            lons, lats, transform=GEOGRAPHIC, marker=marker, s=size,
            color=color, edgecolors="#242830", linewidths=0.45, label=label,
            zorder=4 if kind != "body" else 5,
        )
        for station_id, lon, lat in zip(ids, lons, lats):
            # Stations closer than the marker resolution share one callout.
            location = (round(lon, 3), round(lat, 3))
            if station_id not in names_by_location[location]:
                names_by_location[location].append(station_id)

    ax.scatter(
        *EPICENTER, transform=GEOGRAPHIC, marker="*", s=155, color="#ffce46",
        edgecolors="#38321e", linewidths=0.7, label="Epicenter", zorder=6,
    )
    marker_xy.append(ax.projection.transform_point(*EPICENTER, GEOGRAPHIC))

    texts = []
    for (lon, lat), names in names_by_location.items():
        x, y = ax.projection.transform_point(lon, lat, GEOGRAPHIC)
        marker_xy.append((x, y))
        texts.append(ax.text(
            x, y, " / ".join(names), fontsize=label_size, color="#17232b",
            ha="center", va="center", zorder=8,
        ))

    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=3, frameon=False)
    return texts, marker_xy


def place_labels(ax, texts, marker_xy):
    xs, ys = zip(*marker_xy)
    target_x, target_y = xs[1:], ys[1:]
    adjust_text(
        texts, ax=ax, x=xs, y=ys, target_x=target_x, target_y=target_y,
        avoid_self=False, expand=(1.14, 1.26), force_static=(0.35, 0.4),
        force_pull=(0.02, 0.02), iter_lim=450, min_arrow_len=3,
        arrowprops={"arrowstyle": "-", "color": "#627078", "lw": 0.45, "zorder": 7},
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", nargs="?", type=Path, default=SOURCE_CSV)
    parser.add_argument("-o", "--output", type=Path, default=Path("mendocino_stations.pdf"))
    parser.add_argument("--preview", type=Path, help="Optional PNG preview path")
    args = parser.parse_args()

    stations = defaultdict(list)
    with args.csv_file.open(newline="") as file:
        for row in csv.DictReader(file):
            if row["type"] in STYLES:
                stations[row["type"]].append((row["id"], float(row["lon"]), float(row["lat"])))
    missing = STYLES.keys() - stations.keys()
    if missing:
        parser.error(f"Missing station types in CSV: {', '.join(sorted(missing))}")

    plt.rcParams["pdf.fonttype"] = 42
    fig = plt.figure(figsize=(16, 8.6), facecolor="white")
    fig.subplots_adjust(left=0.05, right=0.98, bottom=0.12, top=0.90, wspace=0.12)
    regional = fig.add_subplot(121, projection=ccrs.Mercator(central_longitude=-124))
    local_stations = stations["SM"] + stations["GPS"]
    _, lons, lats = zip(*local_stations)
    regional.set_extent([
        min(*lons, EPICENTER[0]) - 0.46, max(lons) + 0.33,
        min(lats) - 0.23, max(lats) + 0.24,
    ], crs=GEOGRAPHIC)
    add_basemap(regional, "10m", 1, labels=True)
    add_scale_bar(regional)
    regional.set_title("(a)  Strong motion and GNSS", loc="left", fontweight="bold", pad=12)

    earth_radius = 6_371_008.8
    global_projection = ccrs.LambertAzimuthalEqualArea(
        central_longitude=EPICENTER[0], central_latitude=EPICENTER[1],
        globe=ccrs.Globe(semimajor_axis=earth_radius, semiminor_axis=earth_radius),
    )
    teleseismic = fig.add_subplot(122, projection=global_projection)
    radius = 2 * earth_radius * np.sin(np.deg2rad(50))
    teleseismic.set(xlim=(-radius, radius), ylim=(-radius, radius))
    circle = PlotPath.unit_circle().transformed(Affine2D().scale(radius))
    teleseismic.set_boundary(circle, transform=teleseismic.transData)
    add_basemap(teleseismic, "110m", 20)
    teleseismic.set_title("(b)  Teleseismic stations", loc="left", fontweight="bold", pad=12)

    regional_labels = draw_stations(regional, stations, ("SM", "GPS"), 8)
    teleseismic_labels = draw_stations(teleseismic, stations, ("surf", "body"), 7.5)
    fig.canvas.draw()
    np.random.seed(0)
    place_labels(regional, *regional_labels)
    place_labels(teleseismic, *teleseismic_labels)

    fig.savefig(args.output, bbox_inches="tight", dpi=300)
    if args.preview:
        fig.savefig(args.preview, bbox_inches="tight", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
