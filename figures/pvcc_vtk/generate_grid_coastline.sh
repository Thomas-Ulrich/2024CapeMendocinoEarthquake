projection="+proj=tmerc +datum=WGS84 +k=0.9996 +lon_0=-125.02 +lat_0=40.37"

python generate_vtk_grid.py --lon " -125" " -122" --lat 39 44 --dx 1 --proj "$projection"
mv grid.vtk grid_larger.vtk
python generate_vtk_grid.py --lon " -125" " -123" --lat 39 44 --dx 1 --proj "$projection"
python CreateVtkCoastLineFromGmt.py --lon " -128" " -122" --lat 37 40.5 --proj EPSG:32610 --resolution f --filter 1000
mv CoastLine.vtk CoastLine_long_EPSG_32610.vtk
python CreateVtkCoastLineFromGmt.py --lon " -128" " -122" --lat 37 44 --proj "$projection" --resolution f \
  --filter 1000 --box_filter "-224695.8871880278 263452.5772771966 -209844.5358871458 202259.72803209512" --z 100
mv CoastLine.vtk CoastLine_z100.vtk
python CreateVtkCoastLineFromGmt.py --lon " -128" " -122" --lat 39 44 --proj "$projection" --resolution f --filter 1000
mv CoastLine.vtk CoastLine_forCFS.vtk
python CreateVtkCoastLineFromGmt.py --lon " -128" " -122" --lat 37 44 --proj "$projection" --resolution f --filter 1000
