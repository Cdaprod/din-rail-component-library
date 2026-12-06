# SPDX-License-Identifier: CERN-OHL-P-2.0
"""Pitch-constrained, unilateral top label flanges for DR-005.

The label lies in the rigid top plane, above the adjacent block. No claims
about clearance to an actual manufacturer's housing or fuse lever are made.
"""
import math
import cadquery as cq

def pitches(p):
    options=[float(x) for x in p["group_terminal_pitches"]]
    nominal=float(p["group_terminal_pitch"])
    all_options=[nominal,*options]
    if not all(math.isfinite(x) and x>0 for x in all_options):
        raise ValueError("Terminal pitches must be positive finite millimetres")
    codes=[round(x*10) for x in options]
    if any(abs(x*10-c)>1e-8 for x,c in zip(options,codes)):
        raise ValueError("Pitch variants must have exact 0.1 mm increments")
    if len(set(codes))!=len(codes):
        raise ValueError("Duplicate rounded terminal-pitch identifiers")
    if not any(abs(nominal-x)<1e-8 for x in options):
        raise ValueError("Default pitch must be a published variant")
    return {"DR-005-labeled-group-divider":nominal,
            **{f"DR-005-P{code}":x for x,code in zip(options,codes)}}

def dimensions(p,pitch):
    thickness=float(p["partition_thickness"])
    clearance=float(p["group_edge_clearance"])
    length=float(p["group_flange_length"])
    flange_thickness=float(p["group_flange_thickness"])
    side=p["group_flange_side"]
    if side not in (-1,1):
        raise ValueError("Flange side must be +1 or -1")
    if not all(math.isfinite(x) for x in (pitch,thickness,clearance,length,flange_thickness)):
        raise ValueError("All dimensions must be finite")
    if not (0<clearance<pitch and thickness>0 and length>0
            and length<=p["divider_depth"] and flange_thickness>0):
        raise ValueError("Invalid pitch, clearance, or label dimensions")
    projection=pitch-clearance
    top=p["fit_clearance"]+p["foot_height"]+p["divider_height"]
    if flange_thickness>=top-22:  # keep at rigid top, above the flexure roof
        raise ValueError("Label flange intrudes below rigid top")
    half=thickness/2
    x0,x1=(half,half+projection) if side==1 else (-half-projection,-half)
    return dict(pitch=pitch,clearance=clearance,projection=projection,
                x0=x0,x1=x1,y0=-length/2,y1=length/2,
                z0=top-flange_thickness,z1=top,side=side,
                length=length,flange_thickness=flange_thickness)

def labeled_model(base,p,pitch):
    dim=dimensions(p,pitch)
    label=cq.Workplane("XY").box(dim["x1"]-dim["x0"],dim["length"],dim["flange_thickness"])
    label=label.translate(((dim["x0"]+dim["x1"])/2,0,(dim["z0"]+dim["z1"])/2))
    return base.union(label)
