"""描画したコマに字幕と音楽を付けてMP4にする(ffmpegが必要)"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
import json,subprocess
t=json.load(open(WORK/'timeline.json'));H=t['HEND']/30
c=[(6,72),(84,205),(216,t['GEND']-2),(t['GEND']+2,t['WS']-4),(t['WS']+4,t['WEND']-4),(t['WEND']+6,t['FEND']-4),(t['FEND']+20,t['HEND']+30)]
cmd=['ffmpeg','-y','-v','error','-framerate','30','-i',str(WORK/'frames'/'%04d.jpg')]
for i in range(7): cmd+=['-framerate','30','-loop','1','-t',str(H),'-i',str(WORK/f'c{i+1}.png')]
cmd+=['-i',str(WORK/'music.wav')]; f='';p='0:v'
for i,(a,b) in enumerate(c):
    a/=30;b/=30; d=.6 if i==6 else .25
    f+=f"[{i+1}:v]format=rgba,fade=in:st={a:.3f}:d={d}:alpha=1"+("" if i==6 else f",fade=out:st={b-.25:.3f}:d=0.25:alpha=1")+f"[c{i}];[{p}][c{i}]overlay=enable='between(t,{a:.3f},{b:.3f})'[v{i}];";p=f'v{i}'
f+=f"[{p}]fade=out:st={H-.5:.3f}:d=0.5,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
cmd+=['-filter_complex',f,'-map','[v]','-map','8:a','-c:v','libx264','-crf','23','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-t',str(H),'-movflags','+faststart',str(ROOT/'video'/'christmas-tree-keychain.mp4')]
subprocess.run(cmd,check=True)
