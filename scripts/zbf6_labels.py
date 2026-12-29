# SPDX-License-Identifier: CERN-OHL-P-2.0
"""CadQuery/OpenCASCADE ZBF6 label manufacturing, mm; owner-supplied STEP authority."""
from __future__ import annotations

import argparse
import base64
import csv
import gzip
import hashlib
import json
import math
import tempfile
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

import cadquery as cq

DEFAULTS = {
    "model": "ZBF6-0808710", "body_width_mm": 5.20, "gap_mm": 0.40,
    "max_stack": 5, "plate_spacing_mm": 8.0, "plate_columns": 4,
    "support_strategy": "integrated", "face_cant_degrees": 0.0,
    "print_orientation": "side-standing", "text_height_mm": 2.2,
    "text_relief_mm": 0.18, "text_mode": "engraved",
    "text_depth_mm": 0.40,
}
FIELDS = ("component", "terminal", "label", "model", "orientation", "stack", "position")


def read_manifest(path):
    """Strict CSV or versioned JSON manifest; never infer physical wiring."""
    path = Path(path)
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or any(k not in reader.fieldnames for k in FIELDS):
                raise ValueError("Missing CSV columns: " + ", ".join(FIELDS))
            data = {"schema_version": 1, "labels": list(reader)}
    elif path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            data = {"schema_version": 1, "labels": data}
    else:
        raise ValueError("Expected .csv or .json")
    if data.get("schema_version") != 1 or not isinstance(data.get("labels"), list):
        raise ValueError("Expected schema_version 1 and labels array")
    opts = {**DEFAULTS, **data.get("manufacturing", {})}
    for key in ("body_width_mm", "gap_mm", "plate_spacing_mm",
                "face_cant_degrees", "text_height_mm", "text_relief_mm",
                "text_depth_mm"):
        opts[key] = float(opts[key])
        if not math.isfinite(opts[key]):
            raise ValueError(key + " must be finite")
    for key in ("max_stack", "plate_columns"):
        opts[key] = int(opts[key])
    if not (5.0 <= opts["body_width_mm"] <= 6.0 and .2 <= opts["gap_mm"] <= 1.5
            and opts["plate_spacing_mm"] >= 2 and 1 <= opts["max_stack"] <= 100
            and opts["plate_columns"] >= 1 and 0 <= opts["face_cant_degrees"] <= 20
            and .5 <= opts["text_height_mm"] <= 3 and .1 <= opts["text_relief_mm"] <= .5
            and .1 <= opts["text_depth_mm"] <= .45):
        raise ValueError("Manufacturing parameters outside supported envelope")
    if opts["text_mode"] not in ("engraved", "embossed"):
        raise ValueError("text_mode must be engraved or embossed")
    if opts["print_orientation"] not in ("side-standing", "broad-face-down"):
        raise ValueError("Unknown print orientation")
    if opts["print_orientation"] == "broad-face-down" and opts["support_strategy"] == "integrated":
        raise ValueError("Broad-face-down requires independent labels")
    if opts["support_strategy"] not in ("integrated", "slicer", "none"):
        raise ValueError("Unknown support strategy")
    seen = set()
    rows = []
    for row in data["labels"]:
        if not isinstance(row, dict) or any(k not in row for k in FIELDS):
            raise ValueError("Incomplete label record")
        r = {k: str(row[k]).strip() for k in FIELDS}
        if not all(r.values()) or r["model"] != opts["model"]:
            raise ValueError("Missing label value or unknown model")
        if r["orientation"] not in ("top", "bottom", "unresolved"):
            raise ValueError("Unknown label orientation")
        if "text_rotation_degrees" in row:
            rotation = int(row["text_rotation_degrees"])
            if rotation not in (0, 180):
                raise ValueError("Text rotation must be 0 or 180 degrees")
            r["text_rotation_degrees"] = rotation
        r["position"] = int(r["position"])
        key = (r["stack"], r["position"])
        if r["position"] < 1 or key in seen:
            raise ValueError("Duplicate/invalid stack position: " + str(key))
        if len(r["label"]) > 8:
            raise ValueError("Physical label must be <=8 characters: " + r["label"])
        seen.add(key)
        rows.append(r)
    data["labels"] = rows
    data["manufacturing"] = opts
    return data


def source_bytes(path):
    path = Path(path)
    if path.name.endswith(".step.gz.b64"):
        return gzip.decompress(base64.b64decode(path.read_text().strip(), validate=True))
    return path.read_bytes()


def source_profile(path, body_width):
    """Preserve imported snap-leg profile; extend only the original extrusion axis."""
    if Path(path).name.endswith(".step.gz.b64"):
        with tempfile.NamedTemporaryFile(suffix=".step") as handle:
            handle.write(source_bytes(path))
            handle.flush()
            shape = cq.importers.importStep(handle.name).val()
    else:
        shape = cq.importers.importStep(str(path)).val()
    if len(shape.Solids()) != 1:
        raise ValueError("Expected one source solid")
    shape = shape.rotate((0, 0, 0), (0, 1, 0), -90)
    b = shape.BoundingBox()
    shape = shape.translate((-b.xmin, -b.ymin, -b.zmin))
    b = shape.BoundingBox()
    if abs(b.zlen - 5.0) > .01 or abs(b.ylen - 6.4) > .02 or abs(b.xlen - 1.6) > .02:
        raise ValueError("Source differs from owner-verified 5.0 x 6.4 x 1.6 mm solid")
    if body_width > b.zlen:
        top = max((f for f in shape.Faces() if f.normalAt().z > .999),
                  key=lambda f: f.Area())
        extension = cq.Solid.extrudeLinear(top.outerWire(), top.innerWires(),
                                            cq.Vector(0, 0, body_width - b.zlen))
        shape = shape.fuse(extension).clean()
    if not shape.isValid() or len(shape.Solids()) != 1:
        raise ValueError("Source BREP is invalid")
    return shape


def label_solid(source, label, orientation, cfg, text_rotation_degrees=0):
    """Cut paint-fill text cavities (or legacy embossed text) on the central face."""
    shape = source
    height = cfg["body_width_mm"]
    angle = cfg["face_cant_degrees"]
    if orientation not in ("top", "bottom") or text_rotation_degrees not in (0, 180):
        raise ValueError("Resolve installed orientation and text rotation before generating")
    normal = (-1., 0., 0.)
    surface_x = 0.
    if angle:
        depth = math.tan(math.radians(angle)) * height
        low, high = ((.18, .18 + depth) if orientation == "top"
                     else (.18 + depth, .18))
        wedge = (cq.Workplane("XZ", origin=(0, 5.65, 0))
                 .polyline([(0, 0), (-low, 0), (-high, height), (0, height)])
                 .close().extrude(4.9).val())
        shape = shape.fuse(wedge).clean()
        surface_x = -(low + high) / 2
        gradient = (high - low) / height
        norm = math.sqrt(1 + gradient ** 2)
        normal = (-1 / norm, 0., -gradient / norm)
    if label:
        engraved = cfg["text_mode"] == "engraved"
        if engraved:
            # The original central face is at X=0; its underlying wall is
            # 0.6 mm thick. At 0.4 mm recess this retains ~0.2 mm of material.
            # Locate cutter INSIDE the solid and extrude along the OUTWARD
            # face normal, across the actual face. This works for canted faces.
            depth = cfg["text_depth_mm"]
            outward = cq.Vector(*normal)
            center = cq.Vector(surface_x, 3.2, height / 2)
            start = center - outward.multiply(depth)
            plane = cq.Plane(origin=start, xDir=(0, 1 if text_rotation_degrees == 0 else -1, 0),
                             normal=normal)
            # Extend beyond the face for a reliable Boolean without deepening it.
            extrusion = depth + .040
        else:
            plane = cq.Plane(origin=(surface_x + .045, 3.2, height / 2),
                             xDir=(0, 1 if text_rotation_degrees == 0 else -1, 0), normal=normal)
            extrusion = cfg["text_relief_mm"] + .045
        for ratio in (1., .9, .8, .7, .6, .5, .4):
            font = cq.Workplane(plane).text(
                label, cfg["text_height_mm"] * ratio, extrusion,
                font="Liberation Sans", kind="bold", combine=False)
            letters = font.solids().vals()
            if not letters:
                continue
            b = cq.Compound.makeCompound(letters).BoundingBox()
            if b.ymin >= .75 and b.ymax <= 5.65 and b.zmin >= .25 and b.zmax <= height - .25:
                volume_before = shape.Volume()
                updated = shape.cut(*letters).clean() if engraved else shape.fuse(*letters).clean()
                delta = volume_before - updated.Volume()
                if engraved and delta <= .02:
                    raise ValueError("No actual text cavity cut for: " + label)
                if not updated.isValid() or len(updated.Solids()) != 1:
                    raise ValueError("Invalid text Boolean operation: " + label)
                shape = updated
                break
        else:
            raise ValueError("Text does not fit ZBF6 face: " + label)
    if not shape.isValid() or len(shape.Solids()) != 1:
        raise ValueError("Disconnected text or canted face: " + label)
    return shape


def groups(data):
    by_name = defaultdict(list)
    for label in data["labels"]:
        by_name[label["stack"]].append(label)
    cfg = data["manufacturing"]
    limit = cfg["max_stack"] if cfg["support_strategy"] == "integrated" else 1
    # Non-integrated output is always one independent label per assembly
    # member; no stack contacts or vertical label-on-label printing.
    result = []
    for name in sorted(by_name):
        rows = sorted(by_name[name], key=lambda r: r["position"])
        for i, row in enumerate(rows, 1):
            if row["position"] != i:
                raise ValueError("Noncontiguous positions in " + name)
        for start in range(0, len(rows), limit):
            result.append((f"{name}-{start // limit + 1:02d}", rows[start:start + limit]))
    return result


def stack_geometry(rows, source, cfg):
    width, gap = cfg["body_width_mm"], cfg["gap_mm"]
    pitch = width + gap
    labels = [label_solid(source, r["label"], r["orientation"], cfg,
                          r.get("text_rotation_degrees", 0))
              .translate((0, 0, i * pitch)) for i, r in enumerate(rows)]
    if cfg["print_orientation"] == "broad-face-down":
        if len(labels) != 1 or cfg["support_strategy"] == "integrated":
            raise ValueError("Broad-face-down requires one independent label")
        # Put the actual canted engraving plane on the bed. Its outward
        # normal is (-cos(a), 0, +/-sin(a)) in the source coordinate frame.
        angle = cfg["face_cant_degrees"]
        rotation = -90 + angle if rows[0]["orientation"] == "top" else -90 - angle
        label = labels[0].rotate((0, 0, 0), (0, 1, 0), rotation)
        return cq.Compound.makeCompound([label])
    if cfg["support_strategy"] != "integrated":
        return cq.Compound.makeCompound(labels)
    bridges = []
    for index in range(len(labels) - 1):
        z = width + index * pitch
        contacts = [(.30, y, .38, .38) for y in (1., 1.7, 2.4, 3.1, 3.8, 4.5, 5.2)]
        contacts += [(x, y, .28, .28) for x, y in
                     ((.95, .43), (1.35, .61), (.95, 5.97), (1.35, 5.79))]
        for x, y, w, l in contacts:
            bridges.append(cq.Solid.makeBox(
                w, l, gap + .04, cq.Vector(x - w / 2, y - l / 2, z - .02)))
    result = labels[0].fuse(*(labels[1:] + bridges)).clean()
    if not result.isValid() or len(result.Solids()) != 1:
        raise ValueError("Integrated bridge BREP invalid/disconnected")
    return result


def generate(data, source_step, output):
    """No physical build plate; only XY-placed manufacturing solids."""
    unresolved = [r["component"] for r in data["labels"] if r["orientation"] == "unresolved"]
    if unresolved:
        raise ValueError("Resolve installed orientation before generation: " + ", ".join(unresolved))
    if data["manufacturing"]["face_cant_degrees"] and any(
        "text_rotation_degrees" not in r for r in data["labels"]
    ):
        raise ValueError("Specify installed text rotation for every canted label")
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    cfg = data["manufacturing"]
    source = source_profile(source_step, cfg["body_width_mm"])
    assembly = cq.Assembly(name="Cabinet_ZBF6_labels")
    objs, report_stacks = [], []
    for index, (name, rows) in enumerate(groups(data)):
        obj = stack_geometry(rows, source, cfg)
        box = obj.BoundingBox()
        col, row = index % cfg["plate_columns"], index // cfg["plate_columns"]
        x = col * (max(6., box.xlen) + cfg["plate_spacing_mm"])
        y = row * (7. + cfg["plate_spacing_mm"])
        obj = obj.translate((x - box.xmin, y - box.ymin, -box.zmin))
        assembly.add(obj, name=name)
        objs.append(obj)
        report_stacks.append({"name": name, "labels": rows, "x_mm": x,
                              "y_mm": y, "height_mm": obj.BoundingBox().zlen,
                              "solid_count": len(obj.Solids())})
    if not objs:
        raise ValueError("Empty manifest")
    step, stl = output / "cabinet-labels.step", output / "cabinet-labels.stl"
    assembly.export(str(step))
    cq.exporters.export(cq.Compound.makeCompound(objs), str(stl))
    result = cq.importers.importStep(str(step)).solids().vals()
    if cfg["support_strategy"] != "integrated":
        if any(len(stack["labels"]) != 1 for stack in report_stacks):
            raise ValueError("Non-integrated plate unexpectedly contains stacked labels")
        if len(result) != len(data["labels"]):
            raise ValueError("Unstacked STEP must have exactly one solid per label")
    if not result or not all(obj.isValid() for obj in result):
        raise ValueError("STEP round-trip invalid")
    report = {
        "schema_version": 1, "source_sha256": hashlib.sha256(source_bytes(source_step)).hexdigest(),
        "label_count": len(data["labels"]), "stack_count": len(report_stacks),
        "step_solid_count": len(result), "geometry_valid": True,
        "fit_verified": False, "slicer_verified": False, "printed_verified": False,
        "manufacturing": cfg, "stacks": report_stacks
    }
    (output / "manufacturing-report.json").write_text(json.dumps(report, indent=2) + "\n")
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="800",
                     height=str(max(120, 28 * len(report_stacks) + 30)),
                     viewBox=f"0 0 800 {max(120, 28 * len(report_stacks) + 30)}")
    for i, stack in enumerate(report_stacks):
        node = ET.SubElement(svg, "text", x="16", y=str(30 + 28 * i),
                             fill="#222", style="font:16px monospace")
        node.text = stack["name"] + ": " + " | ".join(r["label"] for r in stack["labels"])
    ET.ElementTree(svg).write(output / "build-plate.svg", encoding="unicode",
                              xml_declaration=True)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate ZBF6 STEP/STL from CSV or JSON")
    parser.add_argument("command", choices=("generate",))
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="Output directory")
    parser.add_argument("--source-step", type=Path,
                        default=Path(__file__).with_name("ZBF6-0808710-original.step.gz.b64"))
    parser.add_argument("--max-stack", type=int)
    parser.add_argument("--gap", type=float)
    parser.add_argument("--plate-spacing", type=float)
    parser.add_argument("--support", choices=("integrated", "slicer", "none"))
    args = parser.parse_args(argv)
    manifest = read_manifest(args.input)
    overrides = {"max_stack": args.max_stack, "gap_mm": args.gap,
                 "plate_spacing_mm": args.plate_spacing, "support_strategy": args.support}
    manifest["manufacturing"].update({k: v for k, v in overrides.items() if v is not None})
    report = generate(manifest, args.source_step, args.output)
    print(json.dumps({"output": str(args.output), "label_count": report["label_count"],
                      "stacks": report["stack_count"], "geometry_valid": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
