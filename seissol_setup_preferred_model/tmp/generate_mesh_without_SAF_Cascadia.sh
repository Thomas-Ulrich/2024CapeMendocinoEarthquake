mesh_fn=model_with_topo_2_fault_striket_2
cp ${mesh_fn} ${mesh_fn}_100_101
cp ${mesh_fn}.xdmf ${mesh_fn}_100_101.xdmf
sed -i 's/striket_2/striket_2_100_101/g' ${mesh_fn}.xdmf
sed -i 's/striket_2/striket_2_100_101/g' ${mesh_fn}.xdmf

python ../../TuSeisSolScripts/onHdf5/changeBC.py ${mesh_fn}.xdmf 100 0
python ../../TuSeisSolScripts/onHdf5/changeBC.py ${mesh_fn}.xdmf 101 0
