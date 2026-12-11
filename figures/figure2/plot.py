import pandas as pd
import numpy as np
import pygmt
from fault_plane_plotting import plot_pygmt_fault_planes, plot_pygmt_fault_planes_background, plot_pygmt_fault_planes_trace


import re
from pathlib import Path

columns = "lat lon depth slip rake strike dip t_rup t_ris t_fal mo".split()

pygmt.config(
    MAP_FRAME_PEN="0.65p",
)

def read_solution_planes(path):
    rows_by_segment = {}
    reading_subfaults = False

    with path.open() as source:
        for raw_line in source:
            line = raw_line.strip()
            segment = re.match(r"^#\s*Fault_segment\s*=\s*(\d+)", line)

            if segment:
                rows = rows_by_segment[int(segment[1])] = []
                reading_subfaults = False
            elif line.startswith("#"):
                fields = line[1:].lower().replace(".", "").split()
                reading_subfaults = fields == columns
            elif line and reading_subfaults:
                rows.append([float(value) for value in line.split()])

    planes = {}
    for segment_id, rows in rows_by_segment.items():
        plane = pd.DataFrame(rows, columns=columns)
        plane.insert(0, "id", plane.index)
        planes[segment_id] = plane
    return planes


class Cpt:
    def __init__(self, cpt):
        cpt = pd.read_csv(cpt, sep='\t', header=None)
        self.cpt_o = cpt.iloc[-3:]
        cpt = cpt[:-3]
        cpt[0] = np.array(cpt[0]).astype(float)
        self.cpt = cpt
    def __call__(self, value):
        if value is None:
            return self.cpt_o.iloc[2, 1]
        idx = np.sum(self.cpt[0] < value) - 1
        if idx < 0:
            return self.cpt_o.iloc[0, 1]
        elif idx + 2 > self.cpt.shape[0]:
            return self.cpt_o.iloc[1, 1]
        else:
            return self.cpt.iloc[idx, 1]


cat = pd.read_csv('./aftershocks.csv')
cat['time'] = pd.to_datetime(cat['time'])
cat = cat[cat.time > pd.to_datetime('2024-12-05T18:44:21')]


cat_on_fault = pd.read_csv('./aftershocks_on_fault.csv')
cat_on_fault['time'] = pd.to_datetime(cat_on_fault['time'])
cat_on_fault = cat_on_fault[cat_on_fault.time > pd.to_datetime('2024-12-05T18:44:21')]


repeating_cat = pd.read_csv('./repeating_earthquakes.csv')
background = pd.read_csv('./background_seismicity.csv')
mainshock = pd.read_csv('./mainshock.csv')

static_inv = pd.read_csv('./static_inv.csv')
gnss = pd.read_csv('./gnss_data.csv')
static_inv_gnss_syn = pd.read_csv('./static_inv_gnss_syn.csv')
fault_cords = pd.read_csv('./fault_cords.csv')

repo_root = Path(__file__).resolve().parents[2]
solution_path = repo_root / "results/ref_two_fault_inversion/Solution.param"

planes = read_solution_planes(solution_path)
p1, p2 = planes[1], planes[2]

kinematic_inv = pd.read_csv('./kinematic_inv.csv')

# Read the file
kinematic_inv_gnss_syn = pd.read_csv(
    repo_root / "results/ref_two_fault_inversion/static_synthetics.txt",
    skiprows=1,
    sep=r"\s+",
    header=None,
    engine="python",
)
kinematic_inv_gnss_syn = kinematic_inv_gnss_syn.drop(columns=[0])#.copy()
# Assign column names
kinematic_inv_gnss_syn.columns = ["id", "lat", "lon", "Up", "N", "E"]
kinematic_inv_gnss_syn["E"] *= 0.01
kinematic_inv_gnss_syn["N"] *= 0.01
kinematic_inv_gnss_syn["Up"] *= 0.01



cpt = Cpt('./slip.cpt')


stf = pd.read_csv(
    "../../data/STF_2faults_t.txt",
    skiprows=2,
    sep=r"\s+",
    names=["time", "Moment_Rate"],
    engine="python",
)

back_projection = pd.read_csv('../figure1/back_projection.csv')

span_2024={'lon':[-125.247, -124.490], 'lat':[40.383, 40.303]}


plot_kinematic = True
plot_seismicity  = False


region=[-125.32, -123.6, 40, 41.015]
fig = pygmt.Figure()
pygmt.config(
    FORMAT_GEO_MAP="ddd.xx",
    MAP_FRAME_TYPE="plain",
    FONT="10p,Helvetica,black",
    FONT_ANNOT_PRIMARY="8p,Helvetica,black",
    FONT_ANNOT_SECONDARY="8p,Helvetica,black",
)

#### panel c #####

fig.coast(
    #frame=['lrtb', 'xa0.5f0.1+lLongitude', 'ya0.5f0.1+lLatitude'],
    frame=['WSen', 'xa0.5f0.1', 'ya0.5f0.1'],
    projection=f"Q20",
    region=region,
    shorelines='1p,black',
    land = 'lightgray',
    water='lightblue'

)
fig.plot(
    data='./faults.gmt',
    pen="1p,black",
)

plot_pygmt_fault_planes_background(fig, solution_path)
cc = 100

#fig.plot(
#    x=background.lon,
#    y=background.lat,
#    style="c0.05c",
#    fill=f'{cc}/{cc}/{cc}',
#)

fig.plot(
    x=repeating_cat.lon,
    y=repeating_cat.lat,
    style="c0.1c",
    fill='red',
)
fig.plot(
    x=cat.lon,
    y=cat.lat,
    style="c0.07c",
    fill="cyan",
)
plot_pygmt_fault_planes_trace(fig, solution_path)



spec="e60/0.39+f18"


disp = gnss[['id', 'lon', 'lat', 'E', 'N']]

fig.velo(
    data=disp.iloc[:, 1:],
    spec=spec,
    pen="2p,red",
    line=True,
    vector="0.6c+e+gred",
)
fig.velo(
    data=static_inv_gnss_syn[['lon', 'lat', 'E', 'N']],
    spec=spec,
    pen="2p,blue",
    line=True,
    vector="0.4c+e+gblue",
)
if plot_kinematic:
    fig.velo(
        data=kinematic_inv_gnss_syn[['lon', 'lat', 'E', 'N']],
        spec=spec,
        pen="2p,pink",
        line=True,
        vector="0.4c+e+gpink",
    )
size = 0.03
gnss_label_offset = '2.1c/0.0c'
fig.velo(
    data=[[-125.25, 40.07, size, 0]],
    spec=spec,
    pen="2p,blue",
    line=True,
    vector="0.4c+e+gblue",
)
if plot_kinematic:
    fig.velo(
        data=[[-125.25, 40.04, size, 0]],
        spec=spec,
        pen="2p,pink",
        line=True,
        vector="0.4c+e+gpink",
    )
    fig.text(x=-125.25, y=40.04, text='Kinematic inversion', font="10p,Helvetica", justify="ML", offset=gnss_label_offset)

fig.velo(
    data=[[-125.25, 40.1, size, 0]],
    spec=spec,
    pen="2p,red",
    line=True,
    vector="0.6c+e+gred",
)
fig.text(x=-125.25, y=40.1, text='3 cm', font="10p,Helvetica", justify="CM", offset="0.9c/0.48c")
fig.text(x=-125.25, y=40.07, text='Static inversion', font="10p,Helvetica", justify="ML", offset=gnss_label_offset)
fig.text(x=-125.25, y=40.1, text='Observed GNSS', font="10p,Helvetica", justify="ML", offset=gnss_label_offset)

#fig.plot(x=span_2024["lon"], y=span_2024["lat"], pen = "10p,black@50%")



#fig.basemap(map_scale="n0.07/0.81+w10k+f+u")
fig.basemap(map_scale="n0.50/0.05+w40k+f+u")
fig.text(position='TL', no_clip=True, text='(e)', font='12p,Helvetica-Bold,black', offset='-0.8c/0.7c')
#fig.shift_origin(yshift='7.6c')
fig.shift_origin(yshift='8.6c')
#################################################################################################################################################################################################################################
# inset
region3=[-125.32, -124, 40.1, 40.7]
#region3=[-126.32, -124, 40.1, 40.7]

fig.coast(
    frame=['tblr', 'xa0.5f0.1', 'ya0.5f0.1'],
    projection=f"Q7",
    region=region3,
    shorelines='0.5p,black',
    land='lightgray',
    water='lightblue'
)
fig.plot(
    x=cat.lon,
    y=cat.lat,
    style="c0.05c",
    fill="cyan",
    #label='Lomax catalog'
)

#fig.plot(data='../figure1/output.gmt', pen='1p,black', close=True)
fig.plot(data='./faults.gmt', pen='0.5p,black')
fig.plot(data='../figure1/SAF_Men.gmt', pen='2p,red')
fig.plot(data='../figure1/cascedia.gmt', pen='2p,red')

fig.text(x=-125.15, y=41.3, text='Cascadia Subduction Zone', font='10p,Helvetica,red', angle=-75)
fig.text(x=-124.18, y=39.95, text='SAF', font='10p,Helvetica,red', angle=-75)
fig.plot(x=-123.95, y=39.8, style="v0.5c+ea+r+h0.1+a35", direction=([105], [1.5]), pen="1p,red", fill="red")
fig.plot(x=-124.15, y=40.05, style="v0.5c+ea+r+h0.1+a35", direction=([285], [1.5]), pen="1p,red", fill="red")
fig.text(x=-125.9, y=40.33, text='Mendocino Fault Zone', font='10p,Helvetica,red', angle=0)

focal_mechanism = [
    [280, 84, -179, 189, 89, -6, 4.028, 19]  # Single event
]

# Create a DataFrame to pass to pygmt.meca
focal_df = pd.DataFrame(focal_mechanism, columns=["strike1", "dip1", "rake1", "strike2", "dip2", "rake2", "mantissa", "exponent"])

# Event information (longitude, latitude, depth) and location for beachball
event_data = pd.DataFrame({
    "longitude": [-125.022],
    "latitude": [40.374],
    "depth": [10.0]
})

# Add the focal mechanism DataFrame to the event DataFrame
event_data = pd.concat([event_data, focal_df], axis=1)

#fig.plot(x=span_2024["lon"], y=span_2024["lat"], pen = "10p,black@50%")
# Plot the beachball using GCMT convention
#fig.meca(spec=event_data, scale="1.5c", offset=True)
#fig.text(x=-125.0, y=40.345, text='December 5, 2024 @[M_{\\textrm{w}}@[7.0', font='8p', angle=0, offset='0/-0.5c')
#fig.basemap(map_scale="n0.45/0.15+w40k+f+u")
fig.basemap(map_scale="n0.25/0.15+w20k+u")

fig.plot(x=-126.15, y=40.38, style="v0.5c+ea+r+h0.1+a35", direction=([0], [1.5]), pen="1p,red", fill="red")
fig.plot(x=-125.83, y=40.45, style="v0.5c+ea+r+h0.1+a35", direction=([180], [1.5]), pen="1p,red", fill="red")
plot_pygmt_fault_planes(fig, solution_path)
fig.plot(x=back_projection.lon, y=back_projection.lat, style="d", size=0.4 * back_projection.beam_power, fill=back_projection.time, cmap='../figure1/back_projection.cpt', pen='0.5p')


# Add the color bar for depth
# GMT scales short color bars by sqrt(length in cm / 15).
with pygmt.config(
    FONT_LABEL=f"{10 / np.sqrt(2.65 / 15):.3f}p,Helvetica,black",
    FONT_ANNOT_PRIMARY=f"{8 / np.sqrt(2.65 / 15):.3f}p,Helvetica,black",
):
    fig.colorbar(
        cmap= "../figure1/back_projection.cpt",  # Use the same colormap as in the mec plot
        #position="JBR+w3c/0.3c+o0.1c/-3.5c",  # Position of the color bar
        position="jBR+w2.65c/0.2c+h+o0.22c/0.77c",  # Position of the color bar
        frame='af+lTime (s)' # Label the color bar
    )
fig.text(position="TL", text="Back projection", font="10p,Helvetica-Bold",
         offset="0.15c/-0.12c", justify="TL", fill="white@14", clearance="0.07c")
fig.shift_origin(yshift='-8.6c')


### panel b #####
fig.shift_origin(yshift='15.0c')

fig.image(imagefile="output/normal.png", position="x12/-3.0+w8.0c")
#fig.text(x=0, y=-1.0, text="view from South", font="10p,Helvetica-Bold,black", justify="CM", no_clip=True)


fig.image(imagefile="output/normal-flip.png", position="x12/0.2+w8.0c")
#fig.text(x=12, y=2.2, text="view from North", font="10p,Helvetica-Bold,black", justify="CM", no_clip=True)
fig.text(position='TL', no_clip=True, text='(d)', font='12p,Helvetica-Bold,black', offset='12.2c/0.75c')
fig.text(position='TL', no_clip=True, text='View from south', font='10p,Helvetica,black', offset='14.0c/-2.25c')
fig.text(position='TL', no_clip=True, text='View from north', font='10p,Helvetica,black', offset='14.0c/-5.50c')


total_width = 10
p1_xmax = 28 * 3.0  # 84 km
p2_xmax = 24 * 3.0  # 72 km
p1_ymax = 9  * 3.0  # 27 km
p2_ymax = 4  * 3.0  # 12 km

# same km/cm scale for both: use p1 as reference
km_per_cm = p1_xmax / total_width  # 84/18.7 ~ 4.49 km/cm
p2_width = p2_xmax / km_per_cm     # 72/4.49 ~ 16.04c
p1_height = p1_ymax / km_per_cm    # 27/4.49 ~ 6.01c
p2_height = p2_ymax / km_per_cm    # 12/4.49 ~ 2.67c
gap = 0.8
#gap = -4.0
# panel b1
main_x = mainshock.along_stk_disloc[0]+5

fig.basemap(projection=f'X{total_width}c/{p1_height:.2f}c', region=[-25, 70, -p1_ymax, 0],
            frame=['WbNr', 'xa10f5', 'ya5+lAlong dip [km]'])

print(mainshock)
for i, row in p1.iterrows():
    stk_idx = i % 28
    dip_idx = i // 28
    r, l = stk_idx * 3.0, (stk_idx + 1) * 3.0
    t, b = dip_idx * 3.0, (dip_idx + 1) * 3.0
    r,l = [v-main_x for v in [r,l]]
    fig.plot(x=[r, l, l, r], y=-np.array([t, t, b, b]), pen='0.5p,gray', close=True, fill=cpt(row.slip*1e-2))

cc = 100
fig.plot(x = 0.0, y=-mainshock.depth, style='a0.5c', fill='yellow', pen='0.5p,black')
fig.plot(x = repeating_cat.along_stk_disloc-main_x+5, y=-repeating_cat.depth, style='c0.1c', fill='red')
if plot_seismicity:
    fig.plot(x = background.along_stk_disloc-main_x, y=-background.depth, style='c0.05c', fill=f'{cc}/{cc}/{cc}')
fig.plot(x = cat_on_fault.along_stk_disloc-main_x, y=-cat_on_fault.depth, style='c0.1c', fill='cyan')

# panel b2
fig.shift_origin(yshift=f'-{p2_height + gap:.2f}c')
fig.basemap(projection=f'X{p2_width:.2f}c/{p2_height:.2f}c', region=[0, p2_xmax, -p2_ymax, 0],
            frame=['WbNr', 'xa10f5', 'ya5'])
for i, row in p2.iterrows():
    stk_idx = 24 - i % 24
    dip_idx = i // 24
    r, l = stk_idx * 3.0, (stk_idx + 1) * 3.0
    t, b = dip_idx * 3.0, (dip_idx + 1) * 3.0
    fig.plot(x=[r, l, l, r], y=-np.array([t, t, b, b]), pen='0.5p,gray', close=True, fill=cpt(row.slip*1e-2))

fig.shift_origin(yshift=f'{p2_height + gap:.2f}c')

fig.text(position='TL', no_clip=True, text='(b)', font='12p,Helvetica-Bold,black', offset='-0.8c/2.4c')
with pygmt.config(
    FONT_LABEL=f"{10 / np.sqrt(4 / 15):.3f}p,Helvetica,black",
    FONT_ANNOT_PRIMARY=f"{8 / np.sqrt(4 / 15):.3f}p,Helvetica,black",
):
    fig.colorbar(frame=['xa1f0.5+lSlip [m]', 'ya0.5'], position='x11/-1c+w4c/0.3c', cmap='slip.cpt')

### panel b inset ###
fig.shift_origin(yshift='4.0c', xshift='13.0c')
fig.text(position='TL', no_clip=True, text='(c)', font='12p,Helvetica-Bold,black', offset='-0.8c/2.5c')
ta,tb = -10, 40
with pygmt.config(FONT_LABEL='8p,Helvetica,black', FONT_ANNOT_PRIMARY='8p,Helvetica,black'):
    fig.basemap(projection='X6.5c/3.2c', region=[ta, tb, 0.001, 6], frame=['tblr+gwhite'])
fig.plot(x=stf.time, y=stf.Moment_Rate / 1e18, pen='0.3p,black', close=True, fill='gray')
ymax = np.amax(stf.Moment_Rate / 1e18)
fig.plot(x=back_projection.time, y=ymax * back_projection.beam_power, pen='0.85p,49/91/167', close=False)
with pygmt.config(FONT_LABEL='8p,Helvetica,black', FONT_ANNOT_PRIMARY='8p,Helvetica,black', MAP_FRAME_TYPE='inside'):
    fig.basemap(projection='X6.5c/3.2c', region=[ta, tb, 0.001, 6], frame=['lNbE', 'xa10f5+lTime (s)', 'ya1+lMoment rate (10@+18@+ N m/s)'])
with pygmt.config(FONT_LABEL='8p,Helvetica,49/91/167', FONT_ANNOT_PRIMARY='8p,Helvetica,49/91/167', MAP_FRAME_TYPE='inside'):
    fig.basemap(projection='X6.5c/3.2c', region=[ta, tb, 0.001, 6/ymax], frame=['lW', 'ya0.5+lBeam power'])

### panel a #####
#fig.shift_origin(yshift='7.5c')
fig.shift_origin(yshift='0.2c', xshift='-13.0c')
#fig.basemap(projection='X18.7c/5.6c', region=[0, 88.8, -20., 0], frame=['WbNr', 'xa10f5', 'ya5+lalong dip [km]'])
main_x = mainshock.along_stk_disloc[0]
fig.basemap(projection='X10.0c/3.0c', region=[-25, 70, -20., 0], frame=['WbNr', 'xa10f5', 'ya5+lAlong dip [km]'])

for i, row in static_inv.iterrows():
    fig.plot(x=[v - main_x for v in [row.r, row.l, row.l, row.r]], y=-np.array([row.t, row.t, row.b, row.b]), pen='0.5p,gray', close=True, fill=cpt(row.slip))
cc = 100

fig.plot(x = mainshock.along_stk_disloc-main_x, y=-mainshock.depth, style='a0.5c', fill='yellow', pen='0.5p,black', label='Hypocenter')
fig.plot(x = repeating_cat.along_stk_disloc-main_x, y=-repeating_cat.depth, style='c0.1c', fill='red', label='Repeaters')
if plot_seismicity:
    fig.plot(x = background.along_stk_disloc-main_x, y=-background.depth, style='c0.05c', fill=f'{cc}/{cc}/{cc}', label='Background')


#else:
#    fig.plot(x = 999, y=999, style='c0.05c', fill=f'{cc}/{cc}/{cc}', label='background')

fig.plot(x = cat_on_fault.along_stk_disloc-main_x, y=-cat_on_fault.depth, style='c0.1c', fill='cyan', label='Aftershocks')

fig.text(position='TL', no_clip=True, text='(a)', font='12p,Helvetica-Bold,black', offset='-0.8c/0.7c')
fig.legend(position='n1.02/0.01', box="+gwhite+p0.35p,gray60")

fn = './fig2.pdf'
fig.savefig(fn, crop="0.2c")
print(f"done writing {fn}")
