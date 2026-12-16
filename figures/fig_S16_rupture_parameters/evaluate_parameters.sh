#!/usr/bin/env bash

ln -s ../../seissol_setup_preferred_model/ASAGI_files .
ln -s ../../seissol_setup_preferred_model/yaml_files .

# seissol_output_extractor ../../results/ref_two_fault_seissol_outputs/dyn_0047_coh0.25_1.0_B0.9_C0.2_R0.9last-fault.xdmf --region 3,65 --var fault-tag

python ~/repositories/SeisSol/SeisSol/preprocessing/science/evaluate_ini_model_parameters_easi.py --parameters "mu_s,d_c,T_s,T_d" dyn_0047_coh0.25_1.0_B0.9_C0.2_R0.9last_extracted-fault.xdmf ../../seissol_setup_preferred_model/yaml_files/fault_0044_coh0.25_1.0_B0.9_C0.2_R0.65.yaml
