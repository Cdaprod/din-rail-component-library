# SPDX-License-Identifier: MIT
import json, pathlib
import cadquery as cq
import trimesh
from generate import P, shapes, box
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
for name in ('DR-001-end-bracket','DR-001-clamp-jaw','DR-003-section-divider','DR-004-label-carrier','DR-005-labeled-group-divider'):
    assert models[name].val().intersect(rail.val()).Volume()<1e-6, name
report['nominal_flange_interference_mm3']=0
(ROOT/'exports/validation-report.json').write_text(json.dumps(report,indent=2)+'\n')
print('Validated',len(models),'STEP/STL/3MF models; nominal flange envelope clear.')
