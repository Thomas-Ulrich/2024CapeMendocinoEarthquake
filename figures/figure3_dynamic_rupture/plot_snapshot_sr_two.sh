#!/usr/bin/env bash
set -eo pipefail

output_prefix=$2
zoom=2.0

for tag in 3 65; do
    file="${1}${tag}-fault.xdmf"

    if [[ $output_prefix == static ]]; then
        view=normal-flip
        rel=0.5
        time="4;7;10;14;19"
        ofiles=(output/SR_{0..4}.png)
    else
        if [[ $tag == 65 ]]; then
            view=normal
            rel=1.15
        else
            view=normal-flip
            rel=1.0
        fi
        time="4;8;10;14;19;22"
        ofiles=(output/SR_{0..5}.png)
    fi

    light_quake_visualizer "$file" \
        --variable SR --cmap magma_r0 --color_range "0 2.0" \
        --zoom "$zoom" --window 1200 600 --output 'SR%d' \
        --time "$time" --view "$view"

    image_combiner --inputs "${ofiles[@]}" --rel "$rel" 1.0 \
        --output "output/${output_prefix}SR${tag}.png" --col 1
done
