# SPDX-License-Identifier: MIT
import json,pathlib
from generate import P
from kinematics import build
from label_pads import pitches
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
ROOT=pathlib.Path(__file__).resolve().parents[1]
models={}
paths=sorted((ROOT/'exports/STL').glob('*.stl'))
rows=(len(paths)+2)//3
fig,axes=plt.subplots(rows,3,figsize=(12,3.5*rows),facecolor='#101b29',squeeze=False)
for ax in axes.flat: ax.axis('off')
for ax,p in zip(axes.flat,paths):
    m=trimesh.load_mesh(p);v=m.vertices-m.bounds.mean(axis=0);f=m.faces
    models[p.stem]={'v':np.round(v,4).tolist(),'f':f.tolist()}
    a,b=np.deg2rad([35,32]); r=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);q=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]]);v=v@r.T@q.T
    tri=v[f];order=np.argsort(tri[:,:,1].mean(axis=1))[::-1]; normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-8);sh=.35+.65*np.clip(normal@np.array([.3,-.8,.5]),0,1);colors=np.array([.28,.74,.82])[None,:]*sh[:,None]
    ax.add_collection(PolyCollection(tri[order][:,:,[0,2]],facecolors=colors[order],edgecolors='none'));ax.autoscale();ax.set_aspect('equal');ax.axis('off');ax.set_title(p.stem.replace('-',' ',1).replace('-',' '),color='white',fontsize=10)
fig.suptitle('DIN RAIL COMPONENT LIBRARY / V0.6.0',color='white',fontweight='bold',fontsize=16);fig.tight_layout(pad=2);fig.savefig(ROOT/'previews/components.png',dpi=160,facecolor=fig.get_facecolor());plt.close(fig)
_,states=build(P)
# Each pitch variant shares the exact DR-003 mounting profile, but has a different
# visible axial label flange in the 3D mesh.
for name in pitches(P):
    states[name]=states['DR-005-labeled-group-divider']
template=(ROOT/'scripts/viewer.template.html').read_text();(ROOT/'index.html').write_text(template.replace('/*__MESH_DATA__*/{}',json.dumps(models,separators=(',',':'))).replace('/*__STATE_DATA__*/{}',json.dumps(states,separators=(',',':'))))
