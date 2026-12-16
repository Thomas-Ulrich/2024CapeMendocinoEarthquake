import tqdm
import csv
import h5py
import numpy as np
from pyproj import Transformer
import pyprop8
from pathlib import Path

STATIONS_CSV = (
    Path(__file__).resolve().parents[2]
    / "inversion_results/ref_two_fault_inversion/kinematic_gnss_syn.csv"
)

"""
# generated with
swf compute-multi-cmt spatial extracted_output/dyn_0047_coh0.25_1.0_B0.9_C0.2_R0.9_compacted-fault.xdmf \
yaml_files/material.yaml --DH 10 --proj "+proj=tmerc +datum=WGS84 +k=0.9996 +lon_0=-125.02 +lat_0=40.37" \
 --NZ 4 --slip_threshold " -1e10"     --use_geometric_center --refVector " -0.1" 0 " -1"
"""

SRC = "PointSourceFile_dyn_0047_coh0.25_1.0_B0.9_C0.2_R0.9_compacted_dx10.0_nz4.h5"
MODEL = "vel_model_axitra_fmt.txt"
OUT = "gnss_dynamic_rupture_pyprop8.csv"
PROJ = "+proj=tmerc +datum=WGS84 +k=0.9996 +lon_0=-125.02 +lat_0=40.37"

with STATIONS_CSV.open(newline="") as fp:
    stations = list(csv.DictReader(fp))

# AXITRA model columns are thickness (km), Vp/Vs (km/s), and density (g/cm^3).
model_rows = np.loadtxt(MODEL, skiprows=1)
layers = [
    (float(row[0]), float(row[1]), float(row[2]), float(row[3])) for row in model_rows
]
layers[-1] = (np.inf, *layers[-1][1:])
structure = pyprop8.LayeredStructureModel(layers)

trans = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
slon = np.array([float(s["lon"]) for s in stations])
slat = np.array([float(s["lat"]) for s in stations])
sx, sy = trans.transform(slon, slat)
receivers = pyprop8.ListOfReceivers(np.asarray(sx) / 1000, np.asarray(sy) / 1000)

with h5py.File(SRC, "r") as f:
    xyz = f["xyz"][()]
    mt6 = f["moment_tensors"][()]
    rates = f["normalized_moment_rates"][()]
    # Each source's moment-rate history is normalized; use its total scalar weight.
    mt6 = mt6 * rates.sum(axis=1)[:, None] * 1e-18  # N m to pyprop8 km, g/cm^3 units
    tx, ty = trans.transform(xyz[:, 0], xyz[:, 1])
    depths = -xyz[:, 2] / 1000.0

result = np.zeros((len(stations), 3), dtype=float)  # pyprop8 Cartesian x, y, z-up (km)
for i in tqdm.tqdm(range(len(xyz))):
    # Match the seismic-waveform-factory HDF5 -> pyprop8 convention.
    q = mt6[i]
    tensor = np.array(
        [[q[2], -q[5], q[4]], [-q[5], q[1], -q[3]], [q[4], -q[3], q[0]]], dtype=float
    )
    source = pyprop8.PointSource(
        tx[i] / 1000, ty[i] / 1000, depths[i], tensor, np.zeros((3, 1)), 0.0
    )
    # Default LOS identity makes compute_static return Cartesian x=east, y=north, z=up.
    xyz_disp = np.asarray(
        pyprop8.compute_static(structure, source, receivers, squeeze_outputs=False)
    )[0]
    result += xyz_disp

# pyprop8 displacement units follow km, g/cm^3, and N m convention; convert km to m
# Check response magnitude below; static result is in km for these input units.
result_m = result * 1e3
with open(OUT, "w", newline="") as fp:
    writer = csv.writer(fp)
    writer.writerow(["id", "lat", "lon", "Up", "N", "E"])
    for s, (east, north, up) in zip(stations, result_m):
        writer.writerow(
            [s["id"], s["lat"], s["lon"], f"{up:.9g}", f"{north:.9g}", f"{east:.9g}"]
        )
print("wrote", OUT, "stations=", len(stations), "sources=", len(xyz))
print(
    "component ranges (m): E",
    result_m[:, 0].min(),
    result_m[:, 0].max(),
    "N",
    result_m[:, 1].min(),
    result_m[:, 1].max(),
    "U",
    result_m[:, 2].min(),
    result_m[:, 2].max(),
)
