# SPDX-License-Identifier: CERN-OHL-P-2.0
"""Authoritative parametric hardware geometry. Units mm; rail axis X; outward Z."""
import json, pathlib, math
import cadquery as cq
ROOT = pathlib.Path(__file__).resolve().parents[1]
P = json.loads((ROOT / 'cad/parameters.json').read_text())

def box(x0,x1,y0,y1,z0,z1):
    assert x1>x0 and y1>y0 and z1>z0
    return cq.Workplane('XY').box(x1-x0,y1-y0,z1-z0).translate(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))

def bore_y(y0,y1,z,diameter):
    return cq.Workplane(obj=cq.Solid.makeCylinder(diameter/2,y1-y0,cq.Vector(0,y0,z),cq.Vector(0,1,0)))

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
    # Divider face lies along YZ, and is deliberately supplemental, not a rated end cover.
    d=p['divider_depth']/2; s=p['divider_thickness']/2; top=z1+p['divider_height']
    divider=base.union(box(-s,s,-d,d,z1-0.5,top))
    # Two simple stiffening ribs, constrained to the foot footprint.
    divider=divider.union(box(-s-2,s+2,-w+2,-w+7,z1-0.5,z1+10))
    divider=divider.union(box(-s-2,s+2,w-7,w-2,z1-0.5,z1+10))
    def deck(solid,deck_z):
        a=p['label_width']/2; b=p['label_length']/2; r=p['label_border']; thick=p['label_deck_thickness']; recess=p['label_recess']
        solid=solid.union(box(-a-r,a+r,-b-r,b+r,deck_z-0.5,deck_z+thick))
        return solid.cut(box(-a,a,-b,b,deck_z+thick-recess,deck_z+thick+0.1))
    marker=deck(base.union(box(-s,s,-10,10,z1-0.5,z1+22)),z1+22)
    group=deck(divider,top)
    a=p['label_width']/2-c; b=p['label_length']/2-c
    label=box(-a,a,-b,b,0,p['label_recess'])
    # Simple calibration coupon: identical rail fit geometry to bracket, not an electrical barrier.
    return {'DR-001-end-bracket':base,'DR-001-clamp-jaw':jaw,'DR-003-section-divider':divider,'DR-004-label-carrier':marker,'DR-005-labeled-group-divider':group,'DR-005-label-insert':label}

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
