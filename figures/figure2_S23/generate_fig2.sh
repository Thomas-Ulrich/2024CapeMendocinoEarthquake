#!/usr/bin/env bash
set -eo pipefail

#bash ../animations/generate_hypo_sphere.sh
python generate_vtk_from_ffm_param.py ../../zenodo_repository/results/ref_two_fault_inversion/Solution.param --proj "+proj=tmerc +datum=WGS84 +k=0.9996 +lon_0=-125.02 +lat_0=40.37" --tolerance 100
light_quake_visualizer Solution.vtk --var slip_m --cmap YlOrRd --color_range "0 3" --zoom 1.2 --win 2000 1000 --output output/normal --view normal --zoom 2.0           #--vtk_meshes "hypo.vtk blue 1"
light_quake_visualizer Solution.vtk --var slip_m --cmap YlOrRd --color_range "0 3" --zoom 1.2 --win 2000 1000 --output output/normal-flip --view normal-flip --zoom 2.0 #--vtk_meshes "hypo.vtk blue 1"
python overlay_hypocenter.py
python plot.py
