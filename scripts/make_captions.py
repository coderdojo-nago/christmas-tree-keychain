"""字幕画像を作る(Noto Sans CJK JP が必要)"""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / "work"
WORK.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE))
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import subprocess
fp=lambda w:subprocess.check_output(['fc-match','-f','%{file}|%{index}',f'Noto Sans CJK JP:style={w}'],text=True).split('|')
def F(w,s): a,b=fp(w); return ImageFont.truetype(a,s,index=int(b)&0xffff)
def pill(n,t,right=0):
    im=Image.new('RGBA',(1280,720)); d=ImageDraw.Draw(im); f=F('Bold',34); w=d.textlength(t,font=f)
    X=1280-48-w-56 if right else 48; d.rounded_rectangle((X,32,X+w+56,92),30,fill=(10,40,22,255)); d.text((X+28,61),t,font=f,fill='white',anchor='lm'); im.save(WORK/n)

im=Image.new('RGBA',(1280,720)); d=ImageDraw.Draw(im); a='CoderDojo名護・CoderDojo恩納@OIST'; f=F('Bold',46); w=d.textlength(a,font=f)
d.rounded_rectangle((640-w/2-44,556,640+w/2+44,692),34,fill=(10,40,22,245)); d.text((640,601),a,font=f,fill='white',anchor='mm'); d.text((640,656),'ツリーのキーホルダーを3Dプリント',font=F('Medium',30),fill=(170,235,185),anchor='mm'); im.save(WORK/'c1.png')
pill('c2.png','まず輪郭、それから中を塗りつぶす'); pill('c3.png','0.4mm積むごとに、ヘッドが少し上がる',1); pill('c4.png','フィラメントを緑から白に交換',1); pill('c5.png','ロゴマークを印刷'); pill('c6.png','完成！',1)
im=Image.new('RGBA',(1280,720)); d=ImageDraw.Draw(im)
d.text((630,285),'Merry Christmas',font=F('Bold',66),fill=(255,250,240),anchor='lm'); d.text((632,366),'CoderDojo名護',font=F('Medium',42),fill=(150,225,165),anchor='lm'); d.text((632,424),'CoderDojo恩納@OIST',font=F('Medium',42),fill=(150,225,165),anchor='lm'); im.save(WORK/'c7.png')
