# SPDX-License-Identifier: CERN-OHL-P-2.0
"""Authoritative parametric hardware geometry. Units mm; rail axis X; outward Z."""
import json, pathlib, math
import cadquery as cq
from compliant import compliant_profile, snap_variants
from mechanisms import model, profiles, COUPONS
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = json.loads((ROOT / 'cad/parameters.json').read_text())

def box(x0,x1,y0,y1,z0,z1):
    assert x1>x0 and y1>y0 and z1>z0
    return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0).translate(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))

def bore_y(y0,y1,z,diameter):
    return cq.Workplane(obj=cq.Solid.makeCylinder(diameter/2,y1-y0,cq.Vector(0,y0,z),cq.Vector(0,1,0)))

def group_pitches(p):
    return {'DR-005-labeled-group-divider':p['group_terminal_pitch'],
            **{f'DR-005-P{round(pitch*10)}':pitch for pitch in p['group_terminal_pitches']}}

def group_divider(p,q,pitch=None):
    # Preserve the entire DR-003 mechanism; add material only at the rigid top.
    base=model(p,q,'single_side_lever')
    half=p['partition_thickness']/2
    pitch=p['group_terminal_pitch'] if pitch is None else pitch
    clearance=p['group_edge_clearance']
    assert 0<clearance<pitch
    projection=pitch-clearance; thick=p['group_flange_thickness']
    length=p['group_flange_length']; side=p['group_flange_side']
    top=p['fit_clearance']+p['foot_height']+p['divider_height']
    assert side in (-1,1) and projection>0 and 0<thick<top-q['roof_z']
    assert 0<length<=p['divider_depth']
    x0,x1=(-half,half+projection) if side==1 else (-half-projection,half)
    return base.union(box(x0,x1,-length/2,length/2,top-thick,top))

def shapes(p):
    w=p['rail_width']/2; c=p['fit_clearance']; x=p['foot_width']/2; h=p['foot_height']; e=p['hook_engagement']; wall=p['hook_wall']; t=p['flange_thickness_assumed']; toe=p['toe_thickness']; z0=c; z1=h+c; screw_z=z0+h/2; under=-t-c; bottom=under-toe
    assert p['rail_height'] > -bottom, 'Hook must clear rail back plane'
    assert p['insert_pilot_diameter'] < h-2, 'Not enough insert wall'
    # Rail flange extends from -w to +w at z=0; slide-on fixed toe and removable opposite jaw.
    base=box(-x,x,-w-c-wall,w-c,z0,z1)
    base=base.union(box(-x,x,-w-c-wall,-w-c,bottom,z0+0.6))
    base=base.union(box(-x,x,-w-c-wall,-w+e,bottom,under))
    base=base.cut(bore_y(w-c-p['insert_depth'],w-c+0.1,screw_z,p['insert_pilot_diameter']))
    # Separate jaw with clearance hole. M3 screw draws it toward base and captures the far flange.
    jaw=box(-x,x,w+c,w+c+wall+2,bottom,z1)
    jaw=jaw.union(box(-x,x,w-e,w+c+wall+2,bottom,under))
    jaw=jaw.cut(bore_y(w+c-0.1,w+c+wall+2.1,screw_z,p['screw_clearance_diameter']))
    # Thin partitions do not inherit the clamp, screw bore, or stiffening ribs.
    s=p['divider_thickness']/2  # legacy DR-004 carrier only
    q=profiles()
    divider=model(p,q,'single_side_lever')
    def deck(solid,deck_z):
        a=p['label_width']/2; b=p['label_length']/2; r=p['label_border']; thick=p['label_deck_thickness']; recess=p['label_recess']
        solid=solid.union(box(-a-r,a+r,-b-r,b+r,deck_z-0.5,deck_z+thick))
        return solid.cut(box(-a,a,-b,b,deck_z+thick-recess,deck_z+thick+0.1))
    marker=deck(base.union(box(-s,s,-10,10,z1-0.5,z1+22)),z1+22)
    group=group_divider(p,q)
    a=p['label_width']/2-c; b=p['label_length']/2-c
    label=box(-a,a,-b,b,0,p['label_recess'])
    # Legacy insert remains compatible with DR-004, not the thin DR-005 tab.
    return {'DR-001-end-bracket':base,'DR-001-clamp-jaw':jaw,'DR-003-section-divider':divider,'DR-004-label-carrier':marker,'DR-005-labeled-group-divider':group,**{name:group_divider(p,q,pitch) for name,pitch in group_pitches(p).items() if name!='DR-005-labeled-group-divider'},'DR-005-label-insert':label,**snap_variants(p),**{name:model(p,q,family,coupon=True) for name,family in COUPONS.items()}}

def main():
    out={}
    for name, model in shapes(P).items():
        shape=model.val(); assert shape.isValid() and len(shape.Solids())==1 and shape.Volume()>0, name
        st=ROOT/'exports/STL'/f'{name}.stl'; step=ROOT/'exports/STEP'/f'{name}.step'
        st.parent.mkdir(parents=True,exist_ok=True);step.parent.mkdir(parents=True,exist_ok=True)
        cq.exporters.export(model,str(step)); cq.exporters.export(model,str(st),tolerance=.08,angularTolerance=.12)
        bb=shape.BoundingBox(); out[name]={'volume_mm3':round(shape.Volume(),3),'bounds_mm':[round(v,3) for v in (bb.xlen,bb.ylen,bb.zlen)],'solid_count':len(shape.Solids()),'brep_valid':True}
    (ROOT/'exports/geometry-report.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
