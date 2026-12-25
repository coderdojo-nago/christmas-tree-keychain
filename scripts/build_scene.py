"""Blenderのシーン(プリンター・造形アニメーション・カメラ)を組み立てる"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
import bpy, sys, math, random
import numpy as np
from geo import *
from mathutils import Vector
random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; D=bpy.data
def coll(n):
    c=D.collections.new(n); sc.collection.children.link(c); return c
CP,CK,CE,CH=coll('Printer'),coll('Print_layers'),coll('Environment'),coll('Hero')
def mat(n,c,r=.45,m=0,em=0,coat=0):
    M=D.materials.new(n); M.use_nodes=True; b=next(x for x in M.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    b.inputs['Coat Weight'].default_value=coat
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    return M
GREEN=mat('PLA_green',(.004,.17,.018),.38); WHITE=mat('PLA_white',(.86,.86,.83),.4)
SHELL=mat('shell',(.78,.8,.8),.35); INNER=mat('inner',(.42,.45,.47),.6); DARK=mat('dark',(.025,.03,.035),.4)
TEAL=mat('accent',(.02,.32,.30),.35); STEEL=mat('steel',(.75,.76,.78),.22,1); BRASS=mat('brass',(.85,.55,.2),.25,1)
WOOD=mat('wood',(.36,.19,.09),.5); WALL=mat('wall',(.50,.40,.31),.9); LED=mat('led',(1,.97,.9),.5,em=6)
SCREEN=mat('screen',(.1,.8,.55),.4,em=1.6); RED=mat('red',(.55,.015,.02),.25,coat=.4); GOLD=mat('gold',(.9,.6,.18),.25,1)
def link(o,c,m=None,parent=None):
    c.objects.link(o)
    if m: o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def cube(n,size,loc,m,c=CP,bev=.15,parent=None):
    x,y,z=[s/2 for s in size]
    me=D.meshes.new(n); me.from_pydata([(a*x,b*y,d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    o=link(D.objects.new(n,me),c,m,parent); o.location=loc
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
        for p in me.polygons: p.use_smooth=True
        o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def cyl(n,r,h,loc,m,c=CP,r2=None,rot=(0,0,0),parent=None,seg=40):
    r2=r if r2 is None else r2; v=[];f=[]
    for i in range(seg):
        a=2*math.pi*i/seg; v+= [(r*math.cos(a),r*math.sin(a),-h/2),(r2*math.cos(a),r2*math.sin(a),h/2)]
    for i in range(seg): j=(i+1)%seg; f.append((2*i,2*j,2*j+1,2*i+1))
    f+= [tuple(range(0,2*seg,2))[::-1],tuple(range(1,2*seg,2))]
    me=D.meshes.new(n); me.from_pydata(v,[],f); o=link(D.objects.new(n,me),c,m,parent); o.location=loc; o.rotation_euler=rot
    for p in list(me.polygons)[:-2]: p.use_smooth=True
    return o
def sphere(n,r,loc,m,c):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=32,ring_count=16)
    o=bpy.context.object; o.name=n
    for x in o.users_collection: x.objects.unlink(o)
    bpy.ops.object.select_all(action='DESELECT')
    for p in o.data.polygons:p.use_smooth=True
    return link(o,c,m)
def frame(n,w,h,r,holes,d,loc,m,bev=.35):
    cu=D.curves.new(n,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=d/2-bev; cu.bevel_depth=bev; cu.bevel_resolution=3
    for (W,H,R,cx,cy) in [(w-2*bev,h-2*bev,r,0,0)]+holes:
        pts=list(box(cx-W/2+R,cy-H/2+R,cx+W/2-R,cy+H/2-R).buffer(R,12).exterior.coords)[:-1]
        s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
        for q,p in zip(s.points,pts): q.co=(*p,0,1)
    o=link(D.objects.new(n,cu),CP,m); o.location=loc; o.rotation_euler=(math.pi/2,0,0); return o
# ---- プリンター(オリジナルの箱型デザイン) ----
ZC=9.5
frame('body',35,37,4.5,[(25.6,25.6,1.6,0,1.9)],30,(0,2,ZC),SHELL,.5)
frame('front_trim',27.6,27.6,2.2,[(25.2,25.2,1.5,0,0)],1.0,(0,-13.2,ZC+1.9),TEAL,.2)
cube('back_panel',(30,1,30),(0,16.2,ZC+1.5),INNER,bev=0)
for s in(-1,1): cube('inner_side',(.3,28,25.4),(s*12.85,2.5,ZC+1.9),INNER,bev=0)
cube('inner_floor',(25.4,28,.3),(0,2.5,-1.35),INNER,bev=0)
cube('inner_top',(25.4,28,.3),(0,2.5,24.05),INNER,bev=0)
cube('led_bar',(20,.6,.3),(0,-9.5,23.7),LED,bev=0)
cube('display_frame',(9,.6,2.9),(0,-13.1,-5.4),DARK,bev=.25); 
for s in(-1,1): cube('foot',(4,20,1.4),(s*11,2,-9.5),DARK,bev=.4)
prog=cube('display_bar',(7,.1,.7),(0,-13.45,-5.4),SCREEN,bev=0)
cyl('knob',1.25,1.0,(9.5,-13.3,-5.4),TEAL,rot=(math.pi/2,0,0))
for s in(-1,1): cyl('y_rod',.3,27,(s*4,2.5,-.72),STEEL,rot=(math.pi/2,0,0))
# ベッド
bed=D.objects.new('BED',None); CP.objects.link(bed)
SHEET=mat('build_sheet',(.009,.009,.011),.62); INK=mat('ink',(.7,.7,.7),.6)
cube('bed_plate',(15,15,.2),(0,0,-.17),DARK,bev=.08,parent=bed); cube('build_sheet',(14.8,14.8,.06),(0,0,-.03),SHEET,bev=.02,parent=bed)
def txt(t,size,loc,m,par,font=None):
    c=D.curves.new('txt','FONT'); c.body=t; c.size=size; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.002
    o=link(D.objects.new('sheet_text',c),CP,m,par); o.location=loc; return o
txt('CoderDojo Nago',.85,(0,-5.0,.001),INK,bed); txt('CoderDojo Onna @ OIST',.62,(0,-6.0,.001),INK,bed); cube('bed_carrier',(13,13,.4),(0,0,-.5),STEEL,bev=.1,parent=bed)
cube('bed_handle',(4,1.6,.25),(0,-8,-.125),TEAL,bev=.1,parent=bed)
# ヘッド
gan=D.objects.new('GANTRY_Z',None); CP.objects.link(gan)
head=D.objects.new('HEAD',None); CP.objects.link(head); head.parent=gan
for z in(3.2,5.2): cyl('x_rod',.28,21.4,(0,2.6,z),STEEL,rot=(0,math.pi/2,0),parent=gan)
# Z軸機構: 左右の送りねじ・ガイド軸・モーター・昇降ブロック
screws=[]
def screw(x,y,z0,z1,p=.8):
    q=D.objects.new('Z_screw',None); CP.objects.link(q); q.location=(x,y,0)
    cyl('Z_screw_core',.24,z1-z0,(0,0,(z0+z1)/2),STEEL,parent=q)
    c=D.curves.new('Z_thread','CURVE'); c.dimensions='3D'; c.bevel_depth=.085; c.bevel_resolution=1
    n=int((z1-z0)/p*16); sp=c.splines.new('POLY'); sp.points.add(n)
    for i,pt in enumerate(sp.points): a=2*math.pi*i/16; pt.co=(.25*math.cos(a),.25*math.sin(a),z0+(z1-z0)*i/n,1)
    link(D.objects.new('Z_thread',c),CP,STEEL,q); return q
for s_ in(-1,1):
    screws.append(screw(s_*10.75,2.6,1.6,22.6))
    cyl('Z_guide',.27,23.6,(s_*12.0,2.6,10.9),STEEL)
    cube('Z_motor',(2.3,2.3,2.0),(s_*10.95,2.6,-.2),DARK,bev=.15); cube('Z_motor_cap',(2.34,2.34,.35),(s_*10.95,2.6,.75),STEEL,bev=.08)
    cyl('Z_coupling',.45,.8,(s_*10.75,2.6,1.35),BRASS)
    cube('Z_top',(2.6,2.4,.9),(s_*11.35,2.6,23.0),DARK,bev=.15)
    cube('Z_block',(2.5,2.3,3.5),(s_*11.35,2.6,4.2),TEAL,bev=.25,parent=gan)
    for z in(2.3,6.1): cyl('Z_nut',.5,.35,(s_*10.75,2.6,z),BRASS,parent=gan)
    for z in(3.2,5.2): cyl('rod_clamp',.5,.3,(s_*10.0,2.6,z),DARK,rot=(0,math.pi/2,0),parent=gan)
cube('head_body',(3.4,3.2,3.9),(0,1.5,4.1),SHELL,bev=.45,parent=head)
cyl('fan_ring',1.2,.15,(0,-.12,4.4),DARK,rot=(math.pi/2,0,0),parent=head)
for k in range(5):
    b=cube('fan_blade',(.28,.1,.95),(.5*math.sin(k*2*math.pi/5),-.22,4.4+.5*math.cos(k*2*math.pi/5)),TEAL,bev=0,parent=head); b.rotation_euler=(0,k*2*math.pi/5+.4,0)
cyl('heatblock',.55,1.0,(0,0,1.7),STEEL,parent=head); cyl('arm',.35,1.2,(0,.6,2.2),STEEL,parent=head,rot=(math.pi/2.6,0,0))
cyl('nozzle',.07,.95,(0,0,.73),BRASS,r2=.42,parent=head); cyl('nozzle_tip',.045,.26,(0,0,.13),BRASS,r2=.07,parent=head)
# チューブ
cu=D.curves.new('tube','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.16; cu.bevel_resolution=4; cu.resolution_u=24
s=cu.splines.new('BEZIER'); s.bezier_points.add(1)
for q,(co,l,r) in zip(s.bezier_points,[((0,1.5,6),(0,1.5,3),(0,1.5,14)),((9,13,20),(5,10,23),(11,15,18))]): q.co=co;q.handle_left=l;q.handle_right=r
TM=mat('tube_filament',(.004,.17,.018),.35); tube=link(D.objects.new('tube',cu),CP,TM)
# ---- 造形パス ----
T=tree(); W=white(); H=.04; GL=5; WL=3
def bead(name,paths,w,z,h,m,f0,n):
    """パスを等間隔に分割し、面を印刷順に並べる→Buildモディファイアで順に出現"""
    step=.09 if w>.05 else .05; V=[];F=[];pos=[]
    prof=[(-.52,0),(-.52,.55),(-.27,1),(.27,1),(.52,.55),(.52,0)]
    for p in paths:
        l=LineString(p); 
        if l.length<.004: continue
        k=max(1,round(l.length/step)); closed=len(p)>3 and math.dist(p[0],p[-1])<1e-6
        q=np.array([l.interpolate(i/k,normalized=True).coords[0] for i in range(k+1)])
        t=np.gradient(q,axis=0) if k>1 else np.array([q[1]-q[0]]*2)
        if closed and k>2: t[0]=t[-1]=q[1]-q[-2]
        t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nn=np.stack([-t[:,1],t[:,0]],1); b0=len(V)
        for i in range(k+1):
            for a,b in prof: V.append((q[i,0]+nn[i,0]*a*w,q[i,1]+nn[i,1]*a*w,z+b*h))
        for i in range(k):
            for j in range(5):
                a=b0+i*6+j; F.append((a,a+6,a+7,a+1))
            pos.append((q[i]+q[i+1])/2)
    me=D.meshes.new(name); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update()
    o=link(D.objects.new(name,me),CK,m,bed)
    b=o.modifiers.new('Build','BUILD'); b.frame_start=f0; b.frame_duration=n
    return np.array(pos),f0,n,o
GW=.075; WWd=.031; track=[]
def add(*a,**k):
    r=bead(*a); track.append((r[0],r[1],r[2],a[3]+a[4],k.get('fast',False))); return r[3]
layers=[]
layers.append(add('G1_outline',perims(T,GW,2),GW,0,H,GREEN,85,75))
layers.append(add('G1_fill',infill(T,GW,2,True),GW,0,H,GREEN,162,48,fast=True))
f=212
for L in range(1,GL):
    layers.append(add(f'G{L+1}_outline',perims(T,GW,2),GW,L*H,H,GREEN,f,8)); f+=8
    layers.append(add(f'G{L+1}_fill',infill(T,GW,2,L%2==0),GW,L*H,H,GREEN,f,23,fast=True)); f+=24
GEND=f
z0=GL*H; f=GEND+54
WS=f
for L,(a,b) in enumerate([(62,34),(14,22),(14,24)]):
    layers.append(add(f'W{L+1}_outline',perims(W,WWd,3),WWd,z0+L*H,H,WHITE,f,a)); f+=a+1
    layers.append(add(f'W{L+1}_fill',infill(W,WWd,3,True,45),WWd,z0+L*H,H,WHITE,f,b,fast=True)); f+=b+1
WEND=f; FEND=WEND+40; HEND=FEND+134
print('frames',GEND,WS,WEND,FEND,HEND)
# ノズル・ベッドのキー
keys={}
for P,f0,n,ztop,fast in track:
    for i in range(n+1):
        u=min(len(P)-1,int(i/n*(len(P)-1)))
        x,y=P[u]
        if fast:
            m=max(3,len(P)//n); a=max(0,u-m); y=P[a:u+m+1,1].mean()
            lo,hi=P[a:u+m+1,0].min(),P[a:u+m+1,0].max(); x=(lo+hi)/2+(hi-lo)/2*math.sin(i*1.15)
        keys[f0+i]=(x,y,ztop)
def key(f,x,y,z): keys[f]=(x,y,z)
key(1,-7,-3,6); key(30,-7,-3,6); key(56,4,2,3); p=track[0][0][0]; key(79,p[0],p[1],.5); 

key(GEND+8,1,-1,2.6); key(GEND+16,-4.2,.5,2.9); key(GEND+44,-4.2,.5,2.9)
key(WEND+4,*keys[WEND-1][:2],1.0); key(WEND+22,-7,5.5,6); key(HEND,-7,5.5,6)
for f_,(x,y,z) in sorted(keys.items()):
    head.location=(x,0,0); head.keyframe_insert('location',index=0,frame=f_)
    bed.location=(0,-y,0); bed.keyframe_insert('location',index=1,frame=f_)
    gan.location=(0,0,z); gan.keyframe_insert('location',index=2,frame=f_)
    for q in screws: q.rotation_euler=(0,0,2*math.pi*z/.8); q.keyframe_insert('rotation_euler',index=2,frame=f_)
# チューブの先端をヘッドに追従
hk=tube.modifiers.new('Hook','HOOK'); hk.object=head; hk.vertex_indices_set([0,1,2])
# フィラメント交換(チューブの色と、ノズルから出る白い糸)
b=next(x for x in TM.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color']
for f_,c_ in[(GEND+16,(.004,.17,.018,1)),(GEND+24,(.86,.86,.83,1))]: b.default_value=c_; b.keyframe_insert('default_value',frame=f_)
pg=cyl('purge',.05,1,(0,0,0),WHITE,parent=head)
for v in pg.data.vertices: v.co.z-=.5
for f_,z_,l_ in[(1,0,.001),(GEND+20,0,.001),(GEND+38,0,2.4),(GEND+39,-.2,2.4),(GEND+42,-9,.001)]:
    pg.scale=(1,1,l_) if l_>.01 else (.001,)*3
    pg.location=(0,0,z_); pg.keyframe_insert('scale',frame=f_); pg.keyframe_insert('location',frame=f_)
pg.scale=(1,1,.01); pg.keyframe_insert('scale',frame=GEND+21)
# 進捗バー
for f_,v in[(1,.02),(100,.02),(WEND,1)]: prog.scale=(v,1,1); prog.location.x=-3.5*(1-v); prog.keyframe_insert('scale',frame=f_); prog.keyframe_insert('location',frame=f_)
# ---- 周囲 ----
cube('desk',(260,120,3),(0,20,-11.7),WOOD,CE,bev=.2); cube('wall',(320,1,200),(0,62,60),WALL,CE,bev=0)
cols=[(1,.55,.15),(1,.12,.06),(.15,.9,.25),(1,.8,.4)]
Ls=[mat(f'bulb{i}',c,.4,em=7) for i,c in enumerate(cols)]
for i in range(26):
    x=-75+i*6; sphere('fairy',.75,(x,60,34+7*math.cos((i%9)/9*2*math.pi)),Ls[i%4],CE)
for i,(x,y,r,m) in enumerate([(-26,-2,3.2,RED),(-32,4,2.4,GOLD),(26,-4,2.6,GOLD),(31,3,3.4,RED)]): sphere('ornament',r,(x,y,-10.2+r),m,CE); cyl('cap',r*.22,r*.25,(x,y,-10.2+2*r+.05),GOLD,CE)
def area(n,loc,tgt,size,e,c=(1,1,1),cl=CE):
    l=D.lights.new(n,'AREA'); l.size=size; l.energy=e; l.color=c; o=D.objects.new(n,l); cl.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
area('key',(-45,-50,60),(0,0,5),30,60000,(1,.93,.84)); area('fill',(50,-55,30),(0,0,5),40,20000,(.8,.9,1))
area('led_light',(0,-9,23.3),(0,-1,0),14,5200,(1,.98,.94)); area('rim_in',(11,3,7),(0,0,0),2.5,2200,(1,.9,.75))
wd=D.worlds.new('w'); sc.world=wd; wd.use_nodes=True
bg=next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.55,.6,.7,1); bg.inputs[1].default_value=.35
# ---- 完成カット ----
OX=600; piv=D.objects.new('SWING',None); CH.objects.link(piv); piv.location=(OX,0,6.2)
kc=D.objects.new('KEYCHAIN',None); CH.objects.link(kc); kc.parent=piv; kc.rotation_euler=(math.pi/2,0,0); kc.location=(0,.1,-5.05)
for o in layers:
    c=D.objects.new('Hero_'+o.name,o.data); CH.objects.link(c); c.parent=kc
back=cube('hero_core',(.1,.1,.02),(0,0,.01),GREEN,CH,bev=0,parent=kc)
def torus(n,R,r,loc,rot,par):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=64,minor_segments=14)
    o=bpy.context.object; o.name=n
    for x in o.users_collection:x.objects.unlink(o)
    for p in o.data.polygons:p.use_smooth=True
    link(o,CH,STEEL,par); o.location=loc; o.rotation_euler=rot; return o
# 穴の中心は kc座標 y=3.15 → pivot座標 z=-1.90
torus('ring',.62,.06,(0,0,-1.42),(math.pi/2,0,math.pi/2),piv)
for i in range(7): 
    l=torus('chain',.24,.05,(0,0,-.62+i*.36),(math.pi/2,0,(i%2)*math.pi/2),piv); l.scale=(.8,1.1,1)
HB=mat('hero_bg',(.045,.012,.014),.9); cube('hero_back',(160,1,120),(OX,45,0),HB,CH,bev=0)
SN=mat('snow',(.8,.84,.9),.8); 
random.seed(8)
Hs=[mat(f'hero_bulb{i}',c,.4,em=1.5) for i,c in enumerate(cols)]
for i in range(60):
    p=(random.uniform(-26,30),random.uniform(24,38),random.uniform(-16,17)); q=random.uniform(.35,.7)
    if 1<p[0]<27 and -5<p[2]<8: continue
    sphere('bokeh',q,(OX+p[0],p[1],p[2]),Hs[i%4],CH)
area('h_key',(OX-14,-18,14),(OX,0,1),9,3800,(1,.95,.88),CH); area('h_rake',(OX-13,-3.2,9),(OX,0,1),2,1300,(1,.95,.88),CH); area('h_rim',(OX+12,8,9),(OX,0,1),6,2600,(1,.75,.5),CH); area('h_fill',(OX+14,-20,-4),(OX,0,1),14,1300,(.75,.88,1),CH)
for f_ in range(FEND,HEND+1,3):
    t=(f_-FEND)/30; piv.rotation_euler=(0,.05*math.sin(t*2.4)*math.exp(-t*.18),.95*math.exp(-t*.75)*math.cos(t*2.0)+.16*math.sin(t*1.1)); piv.keyframe_insert('rotation_euler',frame=f_)
# ---- カメラ ----
def cam(n,ks,lens,fst,f0):
    c=D.cameras.new(n); c.lens=lens; c.clip_end=1000; o=D.objects.new(n,c); sc.collection.objects.link(o); c.dof.use_dof=True; c.dof.aperture_fstop=fst
    for f_,loc,t in ks:
        o.location=loc; d=Vector(t)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        c.dof.focus_distance=d.length
        o.keyframe_insert('location',frame=f_); o.keyframe_insert('rotation_euler',frame=f_); c.dof.keyframe_insert('focus_distance',frame=f_)
    mk=sc.timeline_markers.new(n,frame=f0); mk.camera=o; return o
cams=[(1,cam('CAM1_wide',[(1,(-46,-122,34),(0,0,8.6)),(75,(-19,-74,20),(0,0,8.2))],42,8,1)),
(76,cam('CAM2_first_layer',[(76,(-5.5,-14.5,8.2),(0,-.6,.3)),(211,(-1.5,-15.5,9.6),(0,-.3,.2))],40,9,76)),
(212,cam('CAM3_timelapse',[(212,(9.5,-14,6.6),(0,-.3,.6)),(GEND+53,(4.5,-16,8.6),(-.6,-.3,.7))],38,9,212)),
(WS-1,cam('CAM4_logo',[(WS-1,(-2.6,-10.5,9.6),(0,-1.0,.2)),(WEND-1,(1.8,-11.5,10.2),(0,-.7,.2))],42,9,WS-1)),
(WEND,cam('CAM5_done',[(WEND,(5,-21,13),(0,-2.5,.4)),(FEND-1,(2.5,-17.5,14.5),(0,-5.3,0))],42,9,WEND)),
(FEND,cam('CAM6_keychain',[(FEND,(OX-.5,-21,2.0),(OX+2.6,0,2.05)),(HEND,(OX+2.4,-24.5,1.6),(OX+3.5,0,1.75))],50,2.4,FEND))]
sc.camera=cams[0][1]
sc.frame_start=1; sc.frame_end=HEND; r=sc.render; r.fps=30; r.resolution_x=1920; r.resolution_y=1080; r.engine='CYCLES'
c=sc.cycles; c.samples=64; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.use_adaptive_sampling=True; c.adaptive_threshold=.05
c.sample_clamp_indirect=4; r.use_persistent_data=True; c.use_animated_seed=False if hasattr(c,'use_animated_seed') else None
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.2
r.image_settings.file_format='PNG'; r.filepath='//../work/frames/'
for M in D.materials: M.cycles.emission_sampling='NONE'
for o in D.objects:
    if o.name.startswith(('Z_','rod_clamp')): o.visible_shadow=False
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'blender'/'christmas-tree-keychain.blend'),compress=True)
import json; json.dump(dict(GEND=GEND,WS=WS,WEND=WEND,FEND=FEND,HEND=HEND),open(WORK/'timeline.json','w'))
