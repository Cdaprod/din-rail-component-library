# SPDX-License-Identifier: MIT
import json, pathlib
import cadquery as cq
import trimesh
from generate import P, shapes, box, group_pitches
from mechanisms import studies
from kinematics import build
ROOT=pathlib.Path(__file__).resolve().parents[1]
models=shapes(P)
report={}
for name, model in models.items():
    step=cq.importers.importStep(str(ROOT/'exports/STEP'/f'{name}.step')).val()
    mesh=trimesh.load_mesh(ROOT/'exports/STL'/f'{name}.stl')
    assert step.isValid() and len(step.Solids())==1 and mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0, name
    err=abs(mesh.volume-step.Volume())/step.Volume()
    assert err<.01, name
    report[name]={'step_valid':True,'stl_watertight':True,'stl_winding_consistent':True,'relative_volume_error':err}
    # 3MF contains bare model geometry, not slicer profile or print settings.
    d=ROOT/'exports/3MF';d.mkdir(exist_ok=True)
    path=d/f'{name}.3mf';mesh.export(path)
    m=trimesh.load(path,force='mesh');assert m.is_watertight and abs(m.volume-mesh.volume)/mesh.volume<.01,name
    report[name]['3mf_roundtrip_valid']=True
# Nominal flange envelope only; actual rail lip geometry must be measured.
w=P['rail_width']/2;t=P['flange_thickness_assumed'];rail=box(-50,50,-w,w,-t,0)
for name in models:
    if name == 'DR-005-label-insert' or name in studies() or name in group_pitches(P): continue
    assert models[name].val().intersect(rail.val()).Volume()<1e-6, name
report['nominal_flange_interference_mm3']=0
# Check source AND exported STEP for the actual thin envelope, both undercuts,
# open relief slot, and retention shoulder. These are static geometric checks.
for name, model in models.items():
    if not name.startswith('DR-003-fit-'): continue
    width=P['partition_thickness']; c=P['fit_clearance']; under=-t-c
    e=P['snap_coupon_low_engagement'] if name.endswith('low-engagement') else P['snap_engagement']
    b=P['snap_coupon_soft_beam'] if name.endswith('soft') else P['snap_beam_thickness']
    r=P['snap_root_radius']; length=P['snap_flexure_length']
    for shape in (model.val(), cq.importers.importStep(str(ROOT/'exports/STEP'/f'{name}.step')).val()):
        # OCC may enlarge tessellated bounds by mesh deflection.
        assert abs(shape.BoundingBox().xlen-width)<0.01, name
        for y0,y1 in ((-w,-w+e/2),(w-e/2,w)):
            probe=box(-width/2,width/2,y0,y1,under-P['snap_tip_flat']/2,under)
            assert abs(shape.intersect(probe.val()).Volume()-probe.val().Volume())<1e-6, name
        slot=box(-width/2,width/2,w+c-1.5*r,w+c-.5*r,c+.1,under+length-.1)
        assert shape.intersect(slot.val()).Volume()<1e-6, name
    mesh=trimesh.load_mesh(ROOT/'exports/STL'/f'{name}.stl')
    assert abs(mesh.extents[0]-width)<1e-5, name
    # Ideal straight rectangular cantilever, small-deflection estimate only.
    # Actual pivot path, root stress, nonlinear behavior and FDM anisotropy unverified.
    report[name].update({'axial_thickness_mm':width,'both_hook_shoulders_present':True,
        'relief_slot_clear':True,'idealized_tip_travel_mm':e+c,
        'idealized_root_strain_fraction':1.5*b*(e+c)/length**2,
        'physical_fit_verified':False})

mechanisms,_=build(P)
for name in dict.fromkeys([*studies(),*group_pitches(P)]):
    mesh=trimesh.load_mesh(ROOT/'exports/STL'/f'{name}.stl')
    width=P['partition_thickness']
    if name in group_pitches(P):
        pitch=group_pitches(P)[name]; projection=pitch-P['group_edge_clearance']; thick=P['group_flange_thickness']
        top=P['fit_clearance']+P['foot_height']+P['divider_height']
        half=width/2; side=P['group_flange_side']
        assert abs(mesh.extents[0]-width-projection)<1e-5,name
        group=models[name].val(); base=models['DR-003-section-divider'].val()
        assert base.cut(group).Volume()<1e-6
        added=group.cut(base)
        assert abs(added.Volume()-projection*thick*P['group_flange_length'])<1e-5
        bb=added.BoundingBox()
        assert bb.zmin>=top-thick-1e-6
        assert (bb.xmin>=half-1e-6 if side==1 else bb.xmax<=-half+1e-6)
        report[name]['unilateral_flange']={'terminal_pitch_mm':pitch,'edge_clearance_mm':P['group_edge_clearance'],'projection_mm':projection,'thickness_mm':thick,'side':side,'base_preserved':True,'neighbor_clearance_verified':False}
    else:
        assert abs(mesh.extents[0]-width)<1e-5,name
    report[name].update({'axial_thickness_mm':P['partition_thickness'],'mechanism_checks':mechanisms[name if name in mechanisms else 'DR-005-labeled-group-divider']})
(ROOT/'exports/validation-report.json').write_text(json.dumps(report,indent=2)+'\n')
print('Validated',len(models),'STEP/STL/3MF models; legacy flange envelope clear; new mechanism states checked separately.')
