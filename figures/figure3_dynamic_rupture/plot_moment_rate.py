import pandas as pd
import numpy as np
import matplotlib.pylab as plt
import matplotlib


def computeMw(label, time, moment_rate):
    M0 = np.trapezoid(moment_rate[:], x=time[:])
    Mw = 2.0 * np.log10(M0) / 3.0 - 6.07
    print(f"{label} moment magnitude: {Mw} (M0 = {M0:.4e})")
    return Mw


def read_usgs_moment_rate(fname):
    mr_ref = np.loadtxt(fname, skiprows=2)
    # Conversion factor from dyne-cm/sec to Nm/sec (for older usgs files)
    scaling_factor = 1.0 if np.amax(mr_ref[:, 1]) < 1e23 else 1e-7
    mr_ref[:, 1] *= scaling_factor
    return mr_ref


fig = plt.figure(figsize=(7.5, 7.5 * 5.0 / 16), dpi=80)
ax = fig.add_subplot(111)

ps = 12
matplotlib.rcParams.update({"font.size": ps})
plt.rcParams["font.family"] = "sans"
matplotlib.rc("xtick", labelsize=ps)
matplotlib.rc("ytick", labelsize=ps)
matplotlib.rcParams["lines.linewidth"] = 0.5

def add_seissol_data(ax, label, fn):
    df = pd.read_csv(fn)
    df = df.pivot_table(index="time", columns="variable", values="measurement")
    df["seismic_moment_rate"] = np.gradient(df["seismic_moment"], df.index[1])
    Mw = computeMw(label, df.index.values, df["seismic_moment_rate"])
    ax.plot(
        df.index.values,
        df["seismic_moment_rate"] / 1e18,
        label=f"{label} (Mw={Mw:.2f})",
    )

supershear_model = False
if not supershear_model:
    add_seissol_data(
        ax,
        "geodetic informed DR model",
        #"../seissol_outputs/one_segment_top_0_Yohai_200m_o5/dyn_0041_coh0.25_1.0_B1.0_C0.1_R0.6-energy.csv",
        #"../seissol_outputs/geodetic_new/dyn_0005_coh0.25_1.0_B0.8_C0.05_R0.9-energy.csv"
        "../seissol_outputs/geodetic_new_alt/dyn_0035_coh0.25_1.0_B0.9_C0.05_R0.9-energy.csv"
    )

use_tmax = False
if use_tmax:
    fn = "../seissol_outputs/Solucion_strike_98_tmax23_1D/dyn_0008_coh0.25_1_B0.9_C0.2_R0.65-energy.csv"
else:
    fn = "../seissol_outputs/energy_files/Solucion_strike_98_1D/dyn_0036_coh0.25_1_B1.0_C0.2_R0.55-energy.csv"
    fn = "../seissol_outputs/Solucion_strike_98_casc_1km/dyn_0015_coh0.25_1_B0.9_C0.3_R0.7_large_output-energy.csv"
    fn = "../seissol_outputs/Solucion_strike_98_casc_1km_200m_o5/dyn_0019_coh0.25_1.0_B0.9_C0.3_R0.7-large-energy.csv"
    fn = "../seissol_outputs/two_faults_t/dyn_0002_coh0.25_1.0_B0.9_C0.1_R0.65-energy.csv"
    fn = "../seissol_outputs/two_faults_t_1D/longer_energy/dyn_0047_coh0.25_1.0_B0.9_C0.2_R0.9-energy.csv"
add_seissol_data(ax, "kinematic informed DR model", fn)

if supershear_model:
    fn = "../seissol_outputs/energy_files/Solucion_strike_98_1D/dyn_0033_coh0.25_1_B1.0_C0.1_R0.7-energy.csv"
    fn = "../seissol_outputs/Solucion_strike_98_casc_1km/dyn_0002_coh0.25_1_B0.9_C0.1_R0.65-energy.csv"
    #fn = "../seissol_outputs/Solucion_strike_98_casc_1km_200m_o5_more_supershear/dyn_0002_coh0.25_1.0_B0.9_C0.1_R0.65-energy.csv"
    #add_seissol_data(ax, "kinematic informed (37% supershear)", fn)
    fn = "../seissol_outputs/Solucion_strike_98_casc_1km_200m_o5_more_supershear/dyn_0013_coh0.25_1.0_B0.9_C0.2_R0.8-energy.csv"
    add_seissol_data(ax, "kinematic informed (36% supershear)", fn)


usgs_mr = read_usgs_moment_rate("../../data/moment_rate.mr")
Mw = computeMw("usgs", usgs_mr[:, 0], usgs_mr[:, 1])

ax.plot(
    usgs_mr[:, 0],
    usgs_mr[:, 1] / 1e18,
    label=f"usgs (Mw={Mw:.2f})",
    color='k',
    linestyle = '--'
)

#mr = np.loadtxt("../../data/STF.txt", skiprows=2)
mr = np.loadtxt("../../data/STF_2faults_t.txt", skiprows=2)

Mw = computeMw("ff", mr[:, 0], mr[:, 1])
ax.plot(
    mr[:, 0],
    mr[:, 1] / 1e18,
    label=f"kinematic model (Mw={Mw:.2f})",
    color='k'
)

ax.set_ylim(bottom=0)
ax.set_xlim(right=37)
ax.set_xlim(left=0)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.get_xaxis().tick_bottom()
ax.get_yaxis().tick_left()

ax.set_ylabel(r"moment rate ($\times 10^{18}$ Nm/s)")
ax.set_xlabel("time (s)")
ax.legend(frameon=False)

#plt.legend(frameon=False)
fn = "moment_rate.svg"
plt.savefig(fn)
print(f"done writing {fn}")

plt.show()
