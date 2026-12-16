#!/usr/bin/env bash
set -eo pipefail

output_prefix=$3
zoom=2.0

for tag in 3 65; do
    file="${1}${tag}-fault.xdmf"
    file_vr="${2}${tag}.xdmf"

    if [[ $output_prefix == static ]]; then
        view=normal-flip
        rel=0.6
    elif [[ $tag == 65 ]]; then
        view=normal
        rel=1.14
    else
        view=normal-flip
        rel=1.0
    fi

    printf 'Tag %s, view %s\n' "$tag" "$view"

    light_quake_visualizer "$file" \
        --variable ASl --cmap davos_r0 --color_range "0 3.0" \
        --contour "file_index=0 var=RT contour=grey,2,0,max,1 contour=black,4,0,max,5" \
        --zoom "$zoom" --window 1200 600 --output ASl --time "i-1" --view "$view"

    light_quake_visualizer "$file" \
        --variable PSR --cmap lipari_r0 --color_range "0 7.0" \
        --zoom "$zoom" --window 1200 600 --output PSR --time "i-1" --view "$view"

    light_quake_visualizer "$file_vr" \
        --variable vr_over_vs --cmap cork0 --color_range "0 2" \
        --zoom "$zoom" --window 1200 600 --output vr_over_vs --time "i-1" --view "$view"

    image_combiner \
        --inputs output/ASl.png output/PSR.png output/vr_over_vs.png \
        --rel "$rel" 1.0 --output "output/${output_prefix}ASlVrPSR${tag}.png" --col 1
done
