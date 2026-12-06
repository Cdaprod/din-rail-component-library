# SPDX-License-Identifier: MIT
"""Prescribed geometric displacement studies, not a mechanical solver."""
import json
from shapely.geometry import box
from shapely.affinity import translate
from mechanisms import ROOT,profiles,rail_profile,section,studies,extrude

def polygons(g):
    parts=[g] if g.geom_type=='Polygon' else list(g.geoms)
    return [[[[round(x,4),round(y,4)] for x,y in ring.coords] for ring in [part.exterior,*part.interiors]] for part in parts]

def evaluate(p,name,family,coupon,labeled):
    q=profiles(); rail=rail_profile(p,q); w=p['rail_width']/2; t=p['flange_thickness_assumed']
    def at(o,s): return section(p,q,family,coupon=coupon,labeled=labeled,opening=o,seating=s)
    free=at(0,0); seated=at(0,1); released=at(1,1)
    overlap=free['shape'].intersection(rail).area
    assert abs(overlap-2*q['pad_width']*q['seat_preload'])<1e-7,name
    assert free['jaws'].intersection(rail).area<1e-7 and free['rigid'].intersection(rail).area<1e-7,name
    assert seated['shape'].intersection(rail).area<1e-7,name
    # Both preload pads touch the top flange after prescribed spring lift.
    assert seated['seats'].boundary.intersection(rail.boundary).length>=2*q['pad_width']-1e-6,name
    # Both hooks undercut rail flange at rest; release must clear the flange.
    z=-t-q['shoulder_clearance']
    for a,b in [(w-q['engagement']*.75,w-q['engagement']*.25),(-w+q['engagement']*.25,-w+q['engagement']*.75)]:
        probe=box(a,z-.10,b,z)
        assert abs(seated['jaws'].intersection(probe).area-probe.area)<1e-7,name
    for i in range(21):
        a=at(i/20,1)
        assert a['shape'].intersection(rail).area<1e-7,name
        assert a['jaws'].intersection(a['seats']).area<1e-7,name
        assert a['positive_jaw'].intersection(a['jaw_stop']).area<1e-7,name
        assert a['positive_seat'].intersection(a['seat_stop']).area<1e-7,name
    for i in range(41):
        assert released['shape'].intersection(translate(rail,yoff=-i/4)).area<1e-7,name
    # Check additional actual CAD states, not only the planar union.
    for a in (free,seated,released):
        s=extrude(a['shape'],p['partition_thickness']).val()
        assert s.isValid() and len(s.Solids())==1,name
    if family=='opposed_lever':
        assert released['actuator'][0]<seated['actuator'][0],name
    frames=[]
    def frame(label,o,s,offset):
        a=at(o,s)
        frames.append({'label':label,'rigid':polygons(a['rigid']),'jaws':polygons(a['jaws']),'seats':polygons(a['seats']),
          'rail':polygons(translate(rail,yoff=offset)),'root':a['root'],'actuator':a['actuator']})
    frame('Free / preload interference reference',0,0,0)
    frame('Approach / both jaws opened',1,0,-10)
    for i in range(5): frame('Insertion / prescribed approach',1,1,-10+2.5*i)
    for i in range(3,-1,-1): frame('Seating / jaw closure',i/4,1,0)
    frame('Seated / pads displaced',0,1,0)
    for i in range(1,5): frame('Release / prescribed actuation',i/4,1,0)
    for i in range(1,5): frame('Withdrawal / jaws opened',1,1,-2.5*i)
    report={'family':family,'free_preload_overlap_mm2':overlap,'prescribed_pad_travel_mm':q['seat_preload'],
        'seated_collision_mm2':0,'both_hooks_engaged':True,'seating_pad_contact':True,'sampled_opening_states':21,
        'sampled_withdrawal_states':41,'jaw_stop_clearance_at_release_mm':released['positive_jaw'].distance(released['jaw_stop']),
        'seat_stop_clearance_at_seating_mm':seated['positive_seat'].distance(seated['seat_stop']),
        'physical_fit_verified':False,'force_equilibrium_verified':False,'fatigue_verified':False}
    return report,frames

def build(p):
    reports={}; frames={}
    for name,(family,coupon,labeled) in studies().items():
        reports[name],frames[name]=evaluate(p,name,family,coupon,labeled)
    (ROOT/'exports/mechanism-report.json').write_text(json.dumps(reports,indent=2)+'\n')
    return reports,frames
