"""全コマを描画する。描画済みのコマは飛ばす。
使い方: python scripts/render.py [--full] [開始 終了]   --full で1920x1080・高画質"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
import bpy
a=[x for x in sys.argv[1:] if x!='--full']; full='--full' in sys.argv
bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender'/'christmas-tree-keychain.blend'))
sc=bpy.context.scene; r=sc.render; c=sc.cycles
if not full:
    r.resolution_x,r.resolution_y=1280,720; c.samples=4; c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=1
    c.use_light_tree=False; c.use_adaptive_sampling=False; c.denoising_quality='FAST'; c.denoising_prefilter='NONE'
    c.use_fast_gi=True; c.fast_gi_method='REPLACE'; c.ao_bounces_render=1; sc.world.light_settings.distance=8
r.image_settings.file_format='JPEG'; r.image_settings.quality=96
out=WORK/'frames'; out.mkdir(exist_ok=True)
mk=sorted(sc.timeline_markers,key=lambda k:k.frame); hero=mk[-1].frame
f0,f1=(int(a[0]),int(a[1])) if len(a)==2 else (sc.frame_start,sc.frame_end)
for f in range(f0,f1+1):
    p=out/f'{f:04d}.jpg'
    if p.exists(): continue
    sc.frame_set(f); sc.camera=[k for k in mk if k.frame<=f][-1].camera
    bpy.data.collections['Hero'].hide_render=f<hero
    for n in ('Printer','Print_layers','Environment'): bpy.data.collections[n].hide_render=f>=hero
    t=out/f'_{f:04d}.jpg'; r.filepath=str(t); bpy.ops.render.render(write_still=True); t.rename(p); print(f,'/',f1,flush=True)
