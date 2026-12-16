import tqdm
import csv
import h5py
import numpy as np
from pyproj import Transformer
import pyprop8

SRC = "PointSourceFile_dyn_0044_coh0.25_1.0_B0.9_C0.2_R0.65_compacted_dx5.0_nz8.h5"
MODEL = 'vel_model_axitra_fmt.txt'
OUT = 'outputs/gnss_static_pyprop8.csv'
PROJ = '+proj=tmerc +datum=WGS84 +k=0.9996 +lon_0=-125.02 +lat_0=40.37'
STATIONS = '''id,lat,lon
BCUT,40.8279991,-124.083
P058,40.8759995,-124.074997
P157,40.2480011,-124.307999
P158,40.4220009,-124.107002
P159,40.5050011,-124.282997
P160,40.5509987,-124.133003
P161,40.637001,-124.212997
P162,40.6910019,-124.237
P163,40.2200012,-124.056999
P164,40.1189995,-123.693001
P165,40.2449989,-123.852997
P166,40.4350014,-123.862999
P167,40.5439987,-123.879997
P168,40.6689987,-123.882004
P169,40.7910004,-123.968002
P170,40.8800011,-123.862999
P315,39.8639984,-123.717003
P317,39.9059982,-123.552002
P321,39.8969994,-123.394997
P324,40.257,-123.655998
P325,41.1520004,-123.883003
P326,40.5750008,-123.698997
P327,40.4790001,-123.572998
P329,40.0820007,-123.452003
P331,40.7330017,-123.323997
P343,40.887001,-123.334
P793,40.4790001,-123.572998
TRND,41.0540009,-124.151001
'''

# AXITRA model columns are thickness (km), Vp/Vs (km/s), and density (g/cm^3).
model_rows = np.loadtxt(MODEL, skiprows=1)
layers = [(float(row[0]), float(row[1]), float(row[2]), float(row[3])) for row in model_rows]
layers[-1] = (np.inf, *layers[-1][1:])
structure = pyprop8.LayeredStructureModel(layers)

stations = list(csv.DictReader(STATIONS.splitlines()))
trans = Transformer.from_crs('EPSG:4326', PROJ, always_xy=True)
slon = np.array([float(s['lon']) for s in stations]); slat = np.array([float(s['lat']) for s in stations])
sx, sy = trans.transform(slon, slat)
receivers = pyprop8.ListOfReceivers(np.asarray(sx)/1000, np.asarray(sy)/1000)

with h5py.File(SRC, 'r') as f:
    xyz = f['xyz'][()]
    mt6 = f['moment_tensors'][()]
    rates = f['normalized_moment_rates'][()]
    # Each source's moment-rate history is normalized; use its total scalar weight.
    mt6 = mt6 * rates.sum(axis=1)[:, None] * 1e-18  # N m to pyprop8 km, g/cm^3 units
    tx, ty = trans.transform(xyz[:, 0], xyz[:, 1])
    depths = -xyz[:, 2] / 1000.0

result = np.zeros((len(stations), 3), dtype=float)  # pyprop8 Cartesian x, y, z-up (km)
for i in tqdm.tqdm(range(len(xyz))):
    # Match the seismic-waveform-factory HDF5 -> pyprop8 convention.
    q = mt6[i]
    tensor = np.array([[q[2], -q[5], q[4]], [-q[5], q[1], -q[3]], [q[4], -q[3], q[0]]], dtype=float)
    source = pyprop8.PointSource(tx[i]/1000, ty[i]/1000, depths[i], tensor, np.zeros((3,1)), 0.0)
    # Default LOS identity makes compute_static return Cartesian x=east, y=north, z=up.
    xyz_disp = np.asarray(pyprop8.compute_static(structure, source, receivers, squeeze_outputs=False))[0]
    result += xyz_disp

# pyprop8 displacement units follow km, g/cm^3, and N m convention; convert km to m
# Check response magnitude below; static result is in km for these input units.
result_m = result * 1e3
with open(OUT, 'w', newline='') as fp:
    writer = csv.writer(fp)
    writer.writerow(['id','lat','lon','Up','N','E'])
    for s, (east,north,up) in zip(stations, result_m):
        writer.writerow([s['id'], s['lat'], s['lon'], f'{up:.9g}', f'{north:.9g}', f'{east:.9g}'])
print('wrote', OUT, 'stations=', len(stations), 'sources=', len(xyz))
print('component ranges (m): E', result_m[:,0].min(), result_m[:,0].max(), 'N', result_m[:,1].min(), result_m[:,1].max(), 'U', result_m[:,2].min(), result_m[:,2].max())
