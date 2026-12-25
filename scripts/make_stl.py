"""印刷用STLを作る"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
import trimesh
from geo import *
T=tree(); W=white()
def ex(g,h,z):
    m=[]
    for p in polys(g):
        a=trimesh.creation.extrude_polygon(p.simplify(.002),h);a.apply_translation((0,0,z));m.append(a)
    return m
# 上段は0.2mm食い込ませて確実に一体化
b=ex(T,.2,0);w=ex(W,.14,.18)
m=trimesh.util.concatenate(b+w);m.apply_scale(10);m.export(str(ROOT/'stl'/'christmas-tree-keychain.stl'))
print(m.extents,m.is_watertight)
