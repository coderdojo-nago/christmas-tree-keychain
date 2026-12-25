"""BGM(ジングルベル)と動作音を合成する"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
# ジングルベル(1857年, パブリックドメイン)のオルゴール風+プリンターの小さな動作音
import numpy as np,json,wave
t=json.load(open(WORK/'timeline.json'));SR=44100;D=t['HEND']/30;N=int(D*SR);o=np.zeros((N+SR*3,2))
hz=lambda m:440*2**((m-69)/12)
def pl(m,s,v=.2,dec=1.1,pan=0):
    n=int(SR*2.2);x=np.arange(n)/SR;f=hz(m)
    y=(np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*f*3.01*x)*np.exp(-x*6)+.18*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*14))*np.exp(-x/dec*3)*np.minimum(1,x*400)*v
    i=int(s*SR)
    if i+n<len(o): o[i:i+n,0]+=y*(1-pan*.5);o[i:i+n,1]+=y*(1+pan*.5)
E,F,G,C,Dn,A=76,77,79,72,74,81
A1=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C,1.5),(Dn,.5),(E,4)]
B1=[(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(Dn,1),(Dn,1),(E,1),(Dn,2),(G,2)]
B2=[(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(G,1),(G,1),(F,1),(Dn,1),(C,4)]
mel=A1+B1+A1+B2; bt=(D-1.6)/64; s=.3
for m,l in mel: pl(m,s,.2,1.2,.2); s+=l*bt
ch=[(48,52,55)]*4+[(53,57,60),(48,52,55),(50,54,57),(55,59,62)]+[(48,52,55)]*4+[(53,57,60),(48,52,55),(55,59,62),(48,52,55)]
for b,c in enumerate(ch):
    for q in range(4):
        w=.3+(b*4+q)*bt
        if q%2==0: pl(c[0],w,.13,1.0,-.2)
        else: [pl(k+12,w,.05,.5,-.2) for k in c]
r=np.random.default_rng(1)
for q in range(128): # 鈴
    n=int(.09*SR);x=np.arange(n)/SR;y=np.diff(r.normal(size=n+1))*np.exp(-x*45)*(.018 if q%2==0 else .009);i=int((.3+q*bt/2)*SR);o[i:i+n]+=y[:,None]
x=np.arange(N)/SR; f=x*30
on=((f>80)&(f<t['GEND']))|((f>t['WS'])&(f<t['WEND'])); g=np.convolve(on.astype(float)[::441],np.ones(20)/20,'same').repeat(441)[:N]; g=np.pad(g,(0,N-len(g)))
fr=190+70*np.sin(2*np.pi*.9*x)+40*np.sign(np.sin(2*np.pi*2.1*x)); mo=np.sin(2*np.pi*np.cumsum(fr)/SR)+.4*np.sin(4*np.pi*np.cumsum(fr)/SR)
o[:N]+=(mo*g*.012)[:,None]
d=int(.19*SR);o[d:]+=.22*o[:-d,::-1]
o=o[:N]; o[-int(.6*SR):]*=np.linspace(1,0,int(.6*SR))[:,None]; o*=.75/abs(o).max()
w=wave.open(str(WORK/'music.wav'),'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes());print(D,bt,s)
