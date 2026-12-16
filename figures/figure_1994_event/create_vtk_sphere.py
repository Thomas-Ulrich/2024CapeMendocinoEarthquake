import argparse
import vtk


def create_sphere_vtk(output_filename, center, radius):
    # Create a sphere source
    sphere = vtk.vtkSphereSource()
    sphere.SetCenter(center)
    sphere.SetRadius(radius)
    sphere.SetThetaResolution(50)
    sphere.SetPhiResolution(50)
    sphere.Update()  # Ensure the data is generated before writing

    # Choose writer based on file extension
    if output_filename.endswith(".vtk"):
        writer = vtk.vtkPolyDataWriter()  # Legacy VTK format
    elif output_filename.endswith(".vtp"):
        writer = vtk.vtkXMLPolyDataWriter()  # XML-based VTK format
    else:
        raise ValueError("Unsupported file format. Use .vtk or .vtp")

    writer.SetFileName(output_filename)
    writer.SetInputData(
        sphere.GetOutput()
    )  # Use SetInputData instead of SetInputConnection
    writer.Write()

    print(
        f"VTK file '{output_filename}' created with sphere at {center} and radius {radius}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a VTK file with a sphere.")
    parser.add_argument(
        "output", type=str, help="Output VTK file name (e.g., sphere.vtk or sphere.vtp)"
    )
    parser.add_argument(
        "--center", type=str, required=True, help="Center coordinates of the sphere (comma-separated)"
    )
    parser.add_argument(
        "--radius", type=float, required=True, help="Radius of the sphere"
    )
    args = parser.parse_args()
    center = [float(v) for v in args.center.split(",")]
    create_sphere_vtk(args.output, center, args.radius)
