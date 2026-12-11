#!/usr/bin/env bash
set -eo pipefail
mkdir -p output
bash plot_snapshot_sr.sh $1SR static
bash plot_snapshot_asl_vr_psr.sh $1_extracted static
bash plot_snapshot_sr.sh $2SR kin
bash plot_snapshot_asl_vr_psr.sh $2_extracted kin
