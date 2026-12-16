#!/usr/bin/env bash
set -eo pipefail

python plot_moment_rate.py
bash plot_snapshot_sr_two.sh ../../zenodo_repository/results/ref_two_fault_seissol_outputs/dyn_0047_coh0.25_1.0_B0.9_C0.2_R0.9_compactedSR
bash plot_snapshot_asl_vr_psr_two.sh ../../zenodo_repository/results/ref_two_fault_seissol_outputs/dyn_0047_coh0.25_1.0_B0.9_C0.2_R0.9last ../../zenodo_repository/results/ref_two_fault_seissol_outputs/vr_over_vs

