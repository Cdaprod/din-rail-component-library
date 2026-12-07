# SPDX-License-Identifier: CERN-OHL-P-2.0
"""DR-009 device-mounted snap-in ID markers; all dimensions in millimetres."""
import math
import cadquery as cq

PREFIX = 'DR-009-'

def variants(p):
    values = [float(x) for x in p['marker_pitches']]
    nominal = float(p['marker_pitch'])
    if not values or not all(math.isfinite(x) and x > 0 for x in [nominal, *values]):
        raise ValueError('Marker pitches must be positive and finite')
    codes = [round(x*10) for x in values]
    if any(abs(x*10-c)>1e-8 for x,c in zip(values,codes)) or len(set(codes))!=len(codes):
        raise ValueError('Marker pitches require unique 0.1 mm identifiers')
    if nominal not in values:
        raise ValueError('Default marker pitch must be in marker_pitches')
    return {f'{PREFIX}P{code}':pitch for code,pitch in zip(codes,values)}

def dimensions(p, pitch):
    keys = ('edge_clearance','length','plate_thickness','clip_spacing','clip_depth',
            'leg_thickness','root_thickness','clip_width','barb_height','ramp_length',
            'text_size','text_depth')
    d = {k:float(p['marker_'+k]) for k in keys}
    pitch = float(pitch)
    if not all(math.isfinite(x) and x>0 for x in [pitch,*d.values()]):
        raise ValueError('Marker dimensions must be positive finite millimetres')
    d['width'] = pitch-d['edge_clearance']
    d['pitch'] = pitch
    d['gap'] = d['clip_spacing']-d['root_thickness']
    d['barb_span'] = d['clip_spacing']+d['leg_thickness']+2*d['barb_height']
    d['text'] = p['marker_text']
    if not isinstance(d['text'],str):
        raise ValueError('Marker text must be a string')
    if not (d['width'] > d['clip_width'] and d['gap'] > 0 and
            d['root_thickness'] >= d['leg_thickness'] and
            max(d['barb_span'],d['clip_spacing']+d['root_thickness']) < d['length'] and
            d['ramp_length'] < d['clip_depth']-.4 and
            d['text_depth'] < d['plate_thickness']/2):
        raise ValueError('Marker clips or text exceed permitted envelope')
    return d

def model(p,pitch):
    d=dimensions(p,pitch)
    t=d['plate_thickness']; length=d['length']; width=d['width']
    shape=cq.Workplane('XY').box(width,length,t,centered=(True,True,False))
    c=d['clip_spacing']/2; h=d['leg_thickness']/2; r=d['root_thickness']/2
    dep=d['clip_depth']; barb=d['barb_height']; ramp=d['ramp_length']
    # The shoulder faces the label; the outer tip ramps inward on insertion.
    profile=[(c-r,.1),(c-h,-.4),(c-h,-dep),(c+h,-dep),
             (c+h+barb,-dep+ramp),(c+h,-dep+ramp),(c+h,-.4),(c+r,.1)]
    for sign in (1,-1):
        leg=(cq.Workplane('YZ').polyline([(sign*y,z) for y,z in profile])
             .close().extrude(d['clip_width']/2,both=True))
        shape=shape.union(leg)
    if d['text']:
        # Engrave along the long axis. Keep at least half the plate thickness.
        lettering=(cq.Workplane('XY',origin=(0,0,t))
                   .text(d['text'],d['text_size'],-d['text_depth'],combine=False)
                   .rotate((0,0,0),(0,0,1),90))
        bb=lettering.vals()[0].BoundingBox()
        for obj in lettering.vals()[1:]:
            bb.add(obj.BoundingBox())
        if (bb.xmin< -width/2+.3 or bb.xmax>width/2-.3 or
                bb.ymin< -length/2+.3 or bb.ymax>length/2-.3):
            raise ValueError('Marker text does not fit with 0.3 mm edge margins')
        shape=shape.cut(lettering)
    return shape.clean()

def marker_models(p):
    return {name:model(p,pitch) for name,pitch in variants(p).items()}
