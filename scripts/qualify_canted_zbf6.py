#!/usr/bin/env python3
"""Generate experimental upper/lower coupons and inspect actual CAD face planes."""
import argparse
import base64
import hashlib
import io
import json
import math
import subprocess
from pathlib import Path

import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Dir, gp_Lin, gp_Pnt
from trimesh.exchange.threemf import export_3MF

import zbf6_labels as zbf6

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/ZBF6-0808710-original.step.gz.b64"
MANIFEST = ROOT / "examples/cnc-zbf6-canted-qualification-2high.json"


def frame(orientation, height, angle):
    sign = 1 if orientation == "top" else -1
    slope = sign * math.tan(math.radians(angle))
    center = np.array([-(.18 + math.tan(math.radians(angle)) * height / 2), 3.2, height / 2])
    normal = np.array([-1., 0., -slope])
    normal /= np.linalg.norm(normal)
    right = np.array([0., 1. if orientation == "top" else -1., 0.])
    return center, normal, right, np.cross(normal, right)


def inspect(source, label, orientation, cfg, rotation):
    shape = zbf6.label_solid(source, label, orientation, cfg, rotation)
    center, normal, _, _ = frame(orientation, cfg["body_width_mm"], cfg["face_cant_degrees"])
    depth = cfg["text_depth_mm"]
    floors = []
    backing = []
    inter = IntCurvesFace_ShapeIntersector()
    inter.Load(shape.wrapped, 1e-7)
    for face in shape.Faces():
        n, c = face.normalAt(), face.Center()
        n = np.array([n.x, n.y, n.z])
        c = np.array([c.x, c.y, c.z])
        if np.dot(n, normal) < .99999 or abs(np.dot(c - center, normal) + depth) > 1e-5:
            continue
        vertices, triangles = face.tessellate(.01)
        a, b, d = (vertices[i] for i in triangles[0])
        p = (a + b + d).multiply(1 / 3)
        point = np.array([p.x, p.y, p.z]) + normal * .001
        inter.Perform(gp_Lin(gp_Pnt(*point), gp_Dir(*(-normal))), 0, 10)
        hits = sorted({round(inter.WParameter(i), 6)
                       for i in range(1, inter.NbPnt() + 1) if inter.WParameter(i) > .0015})
        if not hits:
            raise ValueError("No backing behind a glyph floor")
        floors.append(abs(float(np.dot(c - center, normal))))
        backing.append(hits[0] - .001)
    if not floors or min(backing) < .19:
        raise ValueError("Missing floor or insufficient sampled backing")
    removed = source.cut(shape).Volume()
    if removed > 1e-5:
        raise ValueError("Original source/leg material removed")
    face_angles = [
        math.degrees(math.acos(np.clip(-f.normalAt().x, -1, 1)))
        for f in shape.Faces()
        if f.Area() > 1 and np.dot(
            [f.normalAt().x, f.normalAt().y, f.normalAt().z], normal) > .99999
        and abs(np.dot(np.array([f.Center().x, f.Center().y, f.Center().z]) - center, normal)) < 1e-5
    ]
    if not face_angles or abs(face_angles[0] - cfg["face_cant_degrees"]) > .001:
        raise ValueError("Actual face angle differs from requested cant")
    return shape, {
        "face_cant_degrees": round(face_angles[0], 6),
        "face_normal": normal.tolist(), "floor_count": len(floors),
        "normal_depth_mm": [min(floors), max(floors)],
        "sampled_backing_mm": [min(backing), max(backing)],
        "original_material_removed_mm3": removed,
        "maximum_forward_projection_mm": -shape.BoundingBox().xmin,
    }


def triangles(shape):
    vertices, faces = shape.tessellate(.035, .12)
    points = np.array([[v.x, v.y, v.z] for v in vertices])
    return points[np.array(faces)]


def render(variants, source, cfg, path):
    fig = plt.figure(figsize=(20, 9))
    grid = fig.add_gridspec(2, 4)
    for row, (name, shape, stack) in enumerate(variants):
        center, normal, right, up = frame(name, cfg["body_width_mm"], cfg["face_cant_degrees"])
        tri = triangles(shape)
        mid = tri.mean(axis=1)
        cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        visible = (cross @ normal) > 1e-9
        tri, mid = tri[visible], mid[visible]
        depth = (mid - center) @ normal
        order = np.argsort(depth)
        xy = np.stack(((tri - center) @ right, (tri - center) @ up), axis=-1)
        colors = np.where((depth < -.2)[:, None], [.14, .23, .31, 1], [.46, .74, .84, 1])
        ax = fig.add_subplot(grid[row, 0])
        ax.add_collection(PolyCollection(xy[order], facecolors=colors[order], edgecolors="none"))
        ax.autoscale()
        ax.set_aspect("equal")
        ax.set_title(f"{name.title()} · face in assumed reading frame")
        ax.set_xlabel("Face horizontal (mm)")
        ax.set_ylabel("Face up (mm)")
        # Use the full mesh for sections, including the original snap legs.
        full = triangles(shape)
        mesh = trimesh.Trimesh(vertices=full.reshape(-1, 3),
                               faces=np.arange(len(full) * 3).reshape(-1, 3))
        cut = mesh.section(plane_normal=[0, 1, 0], plane_origin=[0, .85, 0])
        ax = fig.add_subplot(grid[row, 1])
        if cut is not None:
            for line in cut.discrete:
                ax.plot(line[:, 0], line[:, 2], color="#24728c")
        ax.plot([0, 0], [0, cfg["body_width_mm"]], "--", color="#777", label="Original face")
        ax.set_aspect("equal")
        ax.set_title(f"{name.title()} · side section at Y=0.85")
        ax.set_xlabel("X / face depth (mm)")
        ax.set_ylabel("Print Z (mm)")
        ax.legend(fontsize=8)
        ax = fig.add_subplot(grid[row, 2])
        for solid, color, style in ((source, "#777", "--"), (shape, "#24728c", "-")):
            full = triangles(solid)
            section_mesh = trimesh.Trimesh(vertices=full.reshape(-1, 3),
                                           faces=np.arange(len(full) * 3).reshape(-1, 3))
            cut = section_mesh.section(plane_normal=[0, 0, 1], plane_origin=[0, 0, .15])
            if cut is not None:
                for line in cut.discrete:
                    ax.plot(line[:, 0], line[:, 1], color=color, linestyle=style)
        ax.set_aspect("equal")
        ax.set_title("Leg section · Z=0.15 (gray: original)")
        ax.set_xlabel("X (mm)")
        ax.set_ylabel("Y (mm)")
        ax = fig.add_subplot(grid[row, 3], projection="3d")
        ts = triangles(stack)
        normals = np.cross(ts[:, 1] - ts[:, 0], ts[:, 2] - ts[:, 0])
        normals /= np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1e-12)
        light = np.array([-.8, -.35, .4])
        light /= np.linalg.norm(light)
        shade = .55 + .40 * np.maximum(0, normals @ light)
        colors = np.column_stack((shade * .44, shade * .78, shade * .91, np.ones(len(shade))))
        ax.add_collection3d(Poly3DCollection(ts, facecolors=colors, edgecolor="none"))
        lo, hi = ts.min(axis=(0, 1)), ts.max(axis=(0, 1))
        ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[1], hi[1]); ax.set_zlim(lo[2], hi[2])
        ax.set_box_aspect(hi - lo)
        ax.view_init(elev=18, azim=205)
        ax.set_title(f"{name.title()} · two-high print assembly")
        ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=140)
    plt.close(fig)
    image = base64.b64encode(buf.getvalue()).decode()
    path.write_text('<!doctype html><meta charset="utf-8"><title>Canted ZBF6</title>'
                    '<h1>Experimental ZBF6 face inspection</h1>'
                    '<p>CAD projections and sections. Installed reading frames are assumptions; '
                    'holder fit and orientation are not verified. Dark areas are recessed floors.</p>'
                    f'<img style="max-width:100%" alt="CAD inspection panels" src="data:image/png;base64,{image}">')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New output directory")
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    data = zbf6.read_manifest(MANIFEST)
    cfg = data["manufacturing"]
    source = zbf6.source_profile(SOURCE, cfg["body_width_mm"])
    report = {"source_revision": subprocess.check_output(
                  ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "source_step_sha256": hashlib.sha256(zbf6.source_bytes(SOURCE)).hexdigest(),
              "manifest_sha256": hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),
              "installation_mapping_verified": False, "physical_qualification": "pending",
              "reading_assumption": data["provenance"]["reading_assumption"], "variants": {}}
    variants = []
    for name in ("top", "bottom"):
        rows = [r for r in data["labels"] if r["orientation"] == name]
        if len(rows) != 2:
            raise ValueError("Expected a two-high coupon for each variant")
        checks = {}
        for row in rows:
            shape, checks[row["label"]] = inspect(source, row["label"], name, cfg, row["text_rotation_degrees"])
        stack = zbf6.stack_geometry(rows, source, cfg)
        if not stack.isValid() or len(stack.Solids()) != 1:
            raise ValueError("Invalid connected coupon")
        bodies = [
            zbf6.label_solid(source, r["label"], name, cfg, r["text_rotation_degrees"])
            .translate((0, 0, i * (cfg["body_width_mm"] + cfg["gap_mm"])))
            for i, r in enumerate(rows)
        ]
        measured_gap = bodies[0].distance(bodies[1])
        if abs(measured_gap - cfg["gap_mm"]) > 1e-5:
            raise ValueError("Unexpected gap between canted bodies")
        folder = out / name
        folder.mkdir()
        cq.exporters.export(stack, str(folder / "coupon.step"))
        cq.exporters.export(stack, str(folder / "coupon.stl"))
        imported = cq.importers.importStep(str(folder / "coupon.step")).val()
        mesh = trimesh.load_mesh(folder / "coupon.stl")
        if not imported.isValid() or not mesh.is_watertight or len(mesh.split()) != 1:
            raise ValueError("Coupon export validation failed")
        (folder / "coupon.3mf").write_bytes(export_3MF(trimesh.Scene(mesh)))
        report["variants"][name] = {"labels": checks, "nominal_gap_mm": cfg["gap_mm"],
                                    "measured_body_gap_mm": measured_gap,
                                    "connected_solids": 1, "text_rotation_degrees": rows[0]["text_rotation_degrees"]}
        variants.append((name, zbf6.label_solid(
            source, "AC-L1", name, cfg, rows[0]["text_rotation_degrees"]), stack))
    render(variants, source, cfg, out / "inspection.html")
    (out / "validation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
