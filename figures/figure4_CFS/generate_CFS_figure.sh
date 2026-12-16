#!/usr/bin/env bash
set -eo pipefail

mkdir -p output
python extract_edges.py 

if [[ ! -f ../pvcc_vtk/grid_larger.vtk ]]; then
    printf '%s\n' \
        'Missing ../pvcc_vtk/grid_larger.vtk.' \
        'Please run: (cd ../pvcc_vtk && bash generate_grid_coastline.sh)' >&2
    exit 1
fi

#First compute dynCFS with:
#python compute_max_dyn_dCFS.py ../../../2024-12-05_Mw7_California_Earthquak_nc75095651_1Solutiont/output_3d_100_101/dyn_0002_coh0.25_1.0_B0.9_C0.1_R0.65_100_101-fault.xdmf
# extract regions 65 and 66
#fn=../seissol_outputs/Solucion_strike_98_casc_1km_200m_o5/max_dyn_dCFS.xdmf
fn=../../zenodo_repository/results/ref_two_fault_seissol_outputs/max_dyn_dCFS.xdmf
seissol_output_extractor $fn --regionF "100,101" --add "extra"
seissol_output_extractor $fn --regionF "100" --add "extra100"
echo "100 San Andreas"
python ~/repositories/TuSeisSolScripts/onHdf5/minmax_SeisSol_data.py max_dyn_dCFSextra100.xdmf --Data all
seissol_output_extractor $fn --regionF "101" --add "extra101"
echo "101 Cascadia"
python ~/repositories/TuSeisSolScripts/onHdf5/minmax_SeisSol_data.py max_dyn_dCFSextra101.xdmf --Data all

mus=0p3
light_quake_visualizer max_dyn_dCFSextra.xdmf --variable dyn_dCFS_${mus} --cmap bilbao_r --color_range "0 2.8e6" --zoom 1.0 --window 1300 1200 --time "i-1" --vtk "../pvcc_vtk/CoastLine_forCFS.vtk darkblue 2; ../pvcc_vtk/grid_larger.vtk k 1; edges.vtk k 1" --view ../pvcc_vtk/forCFS.pvcc --output dyn_dCFS --zoom 1.8 #--scalar_bar "0.15 0.3 300"

maxc=2.7e5
light_quake_visualizer max_dyn_dCFSextra.xdmf --variable dCFS_${mus} --cmap vik --color_range "-$maxc $maxc" --zoom 1.0 --window 1300 1200 --time "i-1" --vtk "../pvcc_vtk/CoastLine_forCFS.vtk darkblue 2; ../pvcc_vtk/grid_larger.vtk k 1; edges.vtk k 1" --view ../pvcc_vtk/forCFS.pvcc --output dCFS --zoom 1.8 #--scalar_bar "0.15 0.3 300"
rm max_dyn_dCFSextra*.*
