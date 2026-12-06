# SPDX-License-Identifier: CERN-OHL-P-2.0
"""Original planar mechanism studies; units mm, rail axis X, outward Z.
State shapes prescribe displacement, not elastic equilibrium or FEA.
"""
import json, pathlib
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.affinity import scale, translate, rotate
import cadquery as cq
ROOT=pathlib.Path(__file__).resolve().parents[1]
FAMILIES=('dual_cantilever','folded_flexure','opposed_lever','single_side_lever')
COUPONS={f'DR-003-mechanism-{f.replace("_","-")}':f for f in FAMILIES}

def profiles():
    return json.loads((ROOT/'cad/profiles/mechanisms.json').read_text())

def strip(points, width):
    return LineString(points).buffer(width/2, cap_style=1, join_style=1, quad_segs=8)

def rail_profile(p,q):
    w=p['rail_width']/2; t=p['flange_thickness_assumed']; h=p['rail_height']; v=q['rail_web_half_width']
    assert 0<v<w-t and h>2*t
    return unary_union([box(-w,-t,-v,0),box(v,-t,w,0),box(-v,-h,-v+t,0),box(v-t,-h,v,0),box(-v,-h,v,-h+t)])

def section(p,q,family,*,coupon=False,labeled=False,opening=0.,seating=0.):
    if family=='single_side_lever':
        return single_side(p,q,coupon=coupon,labeled=labeled,opening=opening,seating=seating)
    assert 0<=opening<=1 and 0<=seating<=1
    w=p['rail_width']/2; t=p['flange_thickness_assumed']; d=p['divider_depth']/2
    c=p['fit_clearance']; e=q['engagement']; b=q['beam']; y=w+c+b/2
    under=-t-q['shoulder_clearance']; tip=w-e; bottom=under-q['toe_height']
    top=26 if coupon else p['fit_clearance']+p['foot_height']+p['divider_height']
    roof=q['roof_z']; assert top>roof and d>y+5
    fixed=[box(-d,roof,d,top),box(-4,2.4,4,roof+.2)]
    if labeled: fixed.append(box(-p['snap_label_length']/2,top-.2,p['snap_label_length']/2,top+p['snap_label_height']))
    positive_fixed=[]
    # Separate low seating spring, with flange pad and rigid overhead stop.
    sy=w-2.; z=q['seat_beam_z']; sb=q['seat_beam']; lift=q['seat_preload']*seating
    seat=unary_union([strip([(3,z),(8,z),(12,z+lift*.5),(sy,z+lift)],sb),box(sy-q['pad_width']/2,-q['seat_preload']+lift,sy+q['pad_width']/2,z+lift)])
    seat_stop=box(3,z+sb/2+q['seat_preload']+q['seat_stop_extra'],sy+1,z+sb/2+q['seat_preload']+q['seat_stop_extra']+1.2)
    positive_fixed.append(seat_stop)
    hook=Polygon([(tip,under),(y+b/2,under),(y+b/2,bottom),(y-.3,bottom),(tip,under-.25)])
    if family=='dual_cantilever':
        root=q['dual_root_z']; shift=q['release_travel']*opening
        positive_fixed.append(box(y-b/2,root,y+b/2,roof+.2))
        stopz=2.; ratio=(root-stopz)/(root-under); stopx=y+b/2+q['release_travel']*ratio+.12
        jaw_stop=box(stopx,stopz,stopx+1.5,roof+.2)
        arm=strip([(y,root+.2),(y+shift*.22,root-(root-under)*.45),(y+shift*.75,root-(root-under)*.82),(y+shift,under)],b)
        jaw=unary_union([arm,translate(hook,xoff=shift),box(y+shift-.5,under-.15,y+shift+2.,under+.65)])
        root_point=[y,root]; actuator=[y+shift+1.5,under+.3]
    elif family=='folded_flexure':
        root=q['folded_root_z']; shift=q['release_travel']*opening
        positive_fixed.append(box(3,root-b/2,5,roof+.2))
        arm=strip([(4,root),(10,root),(y+shift*.6,root-1.5),(y+shift,under)],b)
        jaw=unary_union([arm,translate(hook,xoff=shift),box(y+shift-.4,under-.15,y+shift+2,under+.65)])
        jaw_stop=box(y+b/2+q['release_travel']+.12,under+.7,y+b/2+q['release_travel']+1.5,roof+.2)
        root_point=[4,root]; actuator=[y+shift+1.5,under+.3]
    elif family=='opposed_lever':
        pivot=(y,q['lever_pivot_z']); angle=q['lever_angle_deg']*opening
        positive_fixed.append(box(3,pivot[1]-.7,q['lever_root_y'],pivot[1]+1.1))
        hinge=strip([(q['lever_root_y']-.3,pivot[1]),(pivot[0],pivot[1])],q['hinge_beam'])
        lever=unary_union([strip([(y,under),(y,pivot[1]),(y,q['lever_handle_z'])],b),hook,box(y-.4,q['lever_handle_z']-1.2,y+2.1,q['lever_handle_z']+.3)])
        moving=rotate(lever,angle,origin=pivot)
        stopx=rotate(lever,q['lever_angle_deg'],origin=pivot).intersection(box(0,q['lever_handle_z']-1.7,30,q['lever_handle_z']+2)).bounds[0]-.12
        jaw_stop=box(stopx-1.5,q['lever_handle_z']-1.5,stopx,roof+.2)
        jaw=unary_union([hinge,moving]); root_point=list(pivot)
        a=rotate(Polygon([(y,q['lever_handle_z']),(y+.01,q['lever_handle_z']),(y,q['lever_handle_z']+.01)]),angle,origin=pivot).centroid
        actuator=[a.x,a.y]
    else: raise ValueError(family)
    positive_fixed.append(jaw_stop)
    mirror=lambda g: scale(g,xfact=-1,yfact=1,origin=(0,0))
    rigid=unary_union(fixed+positive_fixed+[mirror(g) for g in positive_fixed])
    jaws=unary_union([jaw,mirror(jaw)]); seats=unary_union([seat,mirror(seat)])
    solid=unary_union([rigid,jaws,seats])
    assert solid.geom_type=='Polygon' and solid.is_valid,(family,solid.geom_type)
    return {'shape':solid,'rigid':rigid,'jaws':jaws,'seats':seats,'root':root_point,'actuator':actuator,'jaw_stop':jaw_stop,'seat_stop':seat_stop,'positive_jaw':jaw,'positive_seat':seat}

def single_side(p,q,*,coupon=False,labeled=False,opening=0.,seating=0.):
    """One exterior actuator, one rigid passive toe, two independent seating pads."""
    assert 0<=opening<=1 and 0<=seating<=1
    w=p['rail_width']/2; t=p['flange_thickness_assumed']; d=p['divider_depth']/2
    c=p['fit_clearance']; e=q['engagement']; b=q['beam']; y=w+c+b/2
    under=-t-q['shoulder_clearance']; tip=w-e; bottom=under-q['toe_height']
    roof=q['roof_z']; top=26 if coupon else c+p['foot_height']+p['divider_height']
    assert top>roof and d>y+5
    fixed=[box(-d,roof,d,top),box(-4,2.4,4,roof+.2)]
    if labeled: fixed.append(box(-p['snap_label_length']/2,top-.2,p['snap_label_length']/2,top+p['snap_label_height']))
    sy=w-2; z=q['seat_beam_z']; sb=q['seat_beam']; lift=q['seat_preload']*seating
    seat=unary_union([strip([(3,z),(8,z),(12,z+lift*.5),(sy,z+lift)],sb),box(sy-q['pad_width']/2,-q['seat_preload']+lift,sy+q['pad_width']/2,z+lift)])
    seat_stop=box(3,z+sb/2+q['seat_preload']+q['seat_stop_extra'],sy+1,z+sb/2+q['seat_preload']+q['seat_stop_extra']+1.2)
    mirror=lambda g:scale(g,xfact=-1,yfact=1,origin=(0,0))
    fixed.extend([seat_stop,mirror(seat_stop)])
    hook=Polygon([(tip,under),(y+b/2,under),(y+b/2,bottom),(y-.3,bottom),(tip,under-.25)])
    passive=unary_union([mirror(hook),box(-y-b/2,bottom,-w-c,roof+.2)])
    fixed.append(passive)
    pivot=(y,q['lever_pivot_z']); angle=q['lever_angle_deg']*opening
    fixed.append(box(3,pivot[1]-.7,q['lever_root_y'],pivot[1]+1.1))
    hinge=strip([(q['lever_root_y']-.3,pivot[1]),(pivot[0],pivot[1])],q['hinge_beam'])
    hz=q['lever_handle_z']; edge=d-q['single_handle_inset']
    assert edge>y+2
    # Wide exterior press face is in the divider plane; no additional X footprint.
    lever=unary_union([strip([(y,under),(y,pivot[1]),(y,hz)],b),hook,box(y-.4,hz-1.2,edge,hz+.3)])
    moving=rotate(lever,angle,origin=pivot)
    stopx=rotate(lever,q['lever_angle_deg'],origin=pivot).intersection(box(0,hz-1.7,d+5,hz+2)).bounds[0]-.12
    stop=box(stopx-1.5,hz-1.5,stopx,roof+.2); fixed.append(stop)
    jaw=unary_union([hinge,moving]); rigid=unary_union(fixed); seats=unary_union([seat,mirror(seat)])
    solid=unary_union([rigid,jaw,seats]); assert solid.geom_type=='Polygon' and solid.is_valid
    act=rotate(Point(edge,hz-.45),angle,origin=pivot)
    return {'shape':solid,'rigid':rigid,'jaws':jaw,'seats':seats,'root':list(pivot),'actuator':[act.x,act.y],
      'passive_pivot':[-tip,under],'passive':passive,'jaw_stop':stop,'seat_stop':seat_stop,'positive_jaw':jaw,'positive_seat':seat}

def extrude(poly,width):
    wp=cq.Workplane('YZ',origin=(-width/2,0,0))
    for ring in [poly.exterior,*poly.interiors]:
        wp=wp.polyline(list(ring.coords)[:-1]).close()
    return wp.extrude(width)

def model(p,q,family,**kwargs):
    return extrude(section(p,q,family,**kwargs)['shape'],p['partition_thickness'])

def studies():
    return {**{name:(family,True,False) for name,family in COUPONS.items()},
            'DR-003-section-divider':('single_side_lever',False,False),
            'DR-005-labeled-group-divider':('single_side_lever',False,False)}
