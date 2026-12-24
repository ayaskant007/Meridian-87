"""Repair the Meridian 87 case exports and optionally render inspection images.

Run with CadQuery installed:
    python CAD/repair_case.py --render

Coordinates come from the supplied TKL_CASE.step assembly. The USB opening is
16 x 11 mm and the through-plate Pico relief is 25 x 56.5 mm.
"""

from pathlib import Path
import argparse
import shutil

import cadquery as cq


ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT / "CAD"
PRODUCTION = ROOT / "production"
IMAGES = ROOT / "images"

USB_CENTER = (389.587, -60.289, 13.5)
USB_SIZE = (16.0, 12.0, 11.0)
PICO_CENTER = (389.587, -90.62, 21.835)
PICO_SIZE = (25.0, 56.5, 4.0)


def rounded_box(size, center, axis):
    cutter = cq.Workplane("XY").box(*size).edges(axis).fillet(2.0)
    return cutter.translate(center)


def repair(source, cutter):
    original = cq.importers.importStep(str(source))
    original_volume = original.val().Volume()
    result = original.cut(cutter)
    removed = original_volume - result.val().Volume()
    if removed < -0.01:
        raise RuntimeError(f"Boolean increased the volume of {source.name}")
    if len(result.solids().vals()) != 1 or not result.val().isValid():
        raise RuntimeError(f"Repair did not leave one valid solid in {source.name}")
    return original, result, removed


def export_and_verify(result, destination):
    cq.exporters.export(result, str(destination))
    checked = cq.importers.importStep(str(destination))
    if len(checked.solids().vals()) != 1 or not checked.val().isValid():
        raise RuntimeError(f"Exported STEP failed validation: {destination}")


def render(original, repaired, cutter, path, title, camera, focus, limits):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    figure = plt.figure(figsize=(12, 8), dpi=150)
    figure.patch.set_facecolor("#f3f4f6")
    axes = []
    for index, (shape, color, subtitle) in enumerate(
        ((original, "#9ca3af", "Cut position"), (repaired, "#d1d5db", "Repaired part")),
        start=1,
    ):
        ax = figure.add_subplot(1, 2, index, projection="3d")
        ax.set_facecolor("#f3f4f6")
        vertices, triangles = shape.val().tessellate(0.35)
        points = [(v.x, v.y, v.z) for v in vertices]
        mesh = [[points[i] for i in triangle] for triangle in triangles]
        collection = Poly3DCollection(mesh, facecolor=color, edgecolor="#4b5563", linewidth=0.04)
        ax.add_collection3d(collection)
        if subtitle == "Cut position":
            tool_vertices, tool_triangles = cutter.val().tessellate(0.35)
            tool_points = [(v.x, v.y, v.z) for v in tool_vertices]
            tool_mesh = [[tool_points[i] for i in triangle] for triangle in tool_triangles]
            tool_collection = Poly3DCollection(tool_mesh, facecolor="#dc2626", edgecolor="#7f1d1d", linewidth=0.08, alpha=0.28)
            ax.add_collection3d(tool_collection)
        ax.set_xlim(focus[0] - limits[0] / 2, focus[0] + limits[0] / 2)
        ax.set_ylim(focus[1] - limits[1] / 2, focus[1] + limits[1] / 2)
        ax.set_zlim(focus[2] - limits[2] / 2, focus[2] + limits[2] / 2)
        ax.set_box_aspect(limits)
        ax.view_init(elev=camera[0], azim=camera[1])
        ax.set_proj_type("ortho")
        ax.set_axis_off()
        ax.set_title(subtitle, fontsize=13, pad=4)
        axes.append(ax)
    figure.suptitle(title, fontsize=16, y=0.96)
    figure.subplots_adjust(left=0.01, right=0.99, top=0.90, bottom=0.01, wspace=0.02)
    figure.savefig(path, facecolor=figure.get_facecolor(), bbox_inches="tight")
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()

    usb_cutter = rounded_box(USB_SIZE, USB_CENTER, "|Y")
    pico_cutter = rounded_box(PICO_SIZE, PICO_CENTER, "|Z")
    case_original, case_repaired, case_removed = repair(CAD / "Case_Bottom.step", usb_cutter)
    plate_original, plate_repaired, plate_removed = repair(CAD / "Case_Top.step", pico_cutter)

    export_and_verify(case_repaired, CAD / "Case_Bottom.step")
    export_and_verify(plate_repaired, CAD / "Case_Top.step")
    PRODUCTION.mkdir(exist_ok=True)
    shutil.copy2(CAD / "Case_Bottom.step", PRODUCTION / "Case_Bottom.step")
    shutil.copy2(CAD / "Case_Top.step", PRODUCTION / "Case_Top.step")
    print(f"USB cut removed {case_removed:.1f} mm^3; rear-wall centre is now open.")
    print(f"Pico relief removed {plate_removed:.1f} mm^3; plate remains one solid.")
    print("Validated and copied both repaired STEP files to production/.")

    if args.render:
        IMAGES.mkdir(exist_ok=True)
        render(case_original, case_repaired, usb_cutter, IMAGES / "case_usb_repair.png",
               "Rear USB opening", (24, -68), USB_CENTER, (55, 35, 42))
        render(plate_original, plate_repaired, pico_cutter, IMAGES / "plate_pico_relief.png",
               "Pico clearance window", (58, -62), PICO_CENTER, (105, 100, 22))
        print("Rendered images/case_usb_repair.png and images/plate_pico_relief.png")


if __name__ == "__main__":
    main()
