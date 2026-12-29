#!/usr/bin/env python3
"""Generate and validate the CNC plate and a separate two-label coupon."""
import argparse
import base64
import hashlib
import io
import json
import subprocess
import zipfile
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt
from trimesh.exchange.threemf import export_3MF

import zbf6_labels as zbf6

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/ZBF6-0808710-original.step.gz.b64"
MANIFESTS = {
    "components": ROOT / "examples/cnc-6040-proposed-component-labels-2high.json",
    "coupon": ROOT / "examples/cnc-zbf6-qualification-coupon-2high.json",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(folder, manifest, report):
    """Measure actual STEP cavity floors and backing with bounded sample rays."""
    cfg = manifest["manufacturing"]
    depth = cfg["text_depth_mm"]
    assert cfg["text_mode"] == "engraved" and cfg["max_stack"] == 2
    assert abs(cfg["gap_mm"] - .4) < 1e-6 and cfg["support_strategy"] == "integrated"
    groups = zbf6.groups(manifest)
    assert all(1 <= len(rows) <= 2 for _, rows in groups)
    assert report["label_count"] == len(manifest["labels"])
    solids = cq.importers.importStep(str(folder / "cabinet-labels.step")).val().Solids()
    assert len(solids) == len(groups)
    mesh = trimesh.load_mesh(folder / "cabinet-labels.stl")
    assert mesh.is_watertight and mesh.is_winding_consistent and mesh.is_volume
    assert len(mesh.split(only_watertight=False)) == len(groups)
    step_volume = sum(p.Volume() for p in solids)
    assert abs(mesh.volume - step_volume) / step_volume < .01
    measured, backing = [], []
    for part in solids:
        box = part.BoundingBox()
        floors = [
            f for f in part.Faces()
            if f.normalAt().x < -.999
            and abs(f.Center().x - box.xmin - depth) < .0001
            and box.ymin + .75 < f.Center().y < box.ymin + 5.65
        ]
        if not floors:
            raise ValueError("Missing recessed glyph floor")
        inter = IntCurvesFace_ShapeIntersector()
        inter.Load(part.wrapped, 1e-6)
        for face in floors:
            vertices, triangles = face.tessellate(.01)
            if not triangles:
                raise ValueError("Cannot sample cavity floor")
            a, b, c = (vertices[j] for j in triangles[0])
            point = (a + b + c).multiply(1 / 3)
            inter.Perform(gp_Lin(gp_Pnt(box.xmin - .01, point.y, point.z),
                                 gp_Dir(1, 0, 0)), 0, 2.1)
            xs = sorted({round(inter.Pnt(j).X() - box.xmin, 6)
                         for j in range(1, inter.NbPnt() + 1)})
            if len(xs) < 2 or abs(xs[0] - depth) > .0001:
                raise ValueError("Unexpected signed cavity depth")
            measured.append(xs[0])
            backing.append(xs[1] - xs[0])
    if min(backing) < .199:
        raise ValueError("Sampled backing below 0.20 mm nominal")
    scene = trimesh.Scene()
    for i, part in enumerate(mesh.split(only_watertight=False)):
        scene.add_geometry(part, geom_name=f"column-{i + 1:02d}")
    (folder / "cabinet-labels.3mf").write_bytes(export_3MF(scene))
    with zipfile.ZipFile(folder / "cabinet-labels.3mf") as archive:
        assert archive.testzip() is None
    return {
        "step_solids": len(solids), "stl_watertight": True, "stl_volume_mm3": mesh.volume,
        "step_volume_mm3": step_volume, "sampled_floor_count": len(measured),
        "depth_range_mm": [min(measured), max(measured)],
        "sampled_backing_range_mm": [min(backing), max(backing)],
        "max_stack": max(len(rows) for _, rows in groups),
        "nominal_gap_mm": cfg["gap_mm"], "integrated_contacts": "CAD Boolean union",
        "physical_qualification": "pending",
    }


def preview(folder, coupon):
    """Self-contained orthographic mesh preview; not a slicer toolpath view."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    mesh = trimesh.load_mesh(folder / "cabinet-labels.stl")
    axis = (1, 2) if coupon else (0, 1)
    triangles = mesh.triangles
    colors = "#72bad8"
    if coupon:
        triangles = triangles[mesh.face_normals[:, 0] < -.5]
        # Show recessed floors darker than the front face in this projection.
        x = triangles[:, :, 0].mean(axis=1)
        order = np.argsort(-x)
        triangles = triangles[order]
        shade = np.clip((x[order] - mesh.bounds[0, 0]) / .4, 0, 1)
        colors = np.column_stack((.45 - .32 * shade, .73 - .48 * shade,
                                  .85 - .48 * shade, np.ones(len(shade))))
    polygons = triangles[:, :, list(axis)]
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.add_collection(PolyCollection(polygons, facecolors=colors, edgecolors="none",
                                     antialiaseds=False))
    ax.autoscale()
    ax.set_aspect("equal")
    ax.set_xlabel("Y (mm)" if coupon else "X (mm)")
    ax.set_ylabel("Z (mm)" if coupon else "Y (mm)")
    if coupon:
        # The lettering plane's local up direction is -Z in print orientation.
        ax.invert_yaxis()
    fig.tight_layout()
    image = io.BytesIO()
    fig.savefig(image, format="png", dpi=140)
    plt.close(fig)
    data = base64.b64encode(image.getvalue()).decode()
    (folder / "preview.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>ZBF6 geometry</title>'
        '<h1>ZBF6 orthographic mesh preview</h1><p>Geometry only; inspect toolpaths in OrcaSlicer.</p>'
        f'<img alt="Orthographic geometry" src="data:image/png;base64,{data}">')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New output directory")
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    evidence = {"source_revision": revision, "source_step_sha256": hashlib.sha256(
        zbf6.source_bytes(SOURCE)).hexdigest(), "batches": {}}
    for name, path in MANIFESTS.items():
        folder = out / name
        data = zbf6.read_manifest(path)
        report = zbf6.generate(data, SOURCE, folder)
        check = validate(folder, data, report)
        preview(folder, name == "coupon")
        (folder / "input-manifest.json").write_bytes(path.read_bytes())
        (folder / "validation.json").write_text(json.dumps(check, indent=2) + "\n")
        evidence["batches"][name] = check
    (out / "provenance.json").write_text(json.dumps(evidence, indent=2) + "\n")
    files = sorted(p for p in out.rglob("*") if p.is_file())
    (out / "SHA256SUMS").write_text("".join(
        f"{sha(p)}  {p.relative_to(out).as_posix()}\n" for p in files))
    target = out.with_suffix(".zip")
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for p in sorted(out.rglob("*")):
            if p.is_file():
                archive.write(p, p.relative_to(out).as_posix())
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        for line in (out / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split("  ", 1)
            assert hashlib.sha256(archive.read(name)).hexdigest() == digest
    print(json.dumps({"zip": str(target), "sha256": sha(target), "revision": revision}))


if __name__ == "__main__":
    main()
