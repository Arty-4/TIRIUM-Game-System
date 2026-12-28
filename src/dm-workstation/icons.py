"""48x48 workstation icons, drawn pixel by pixel in one palette with light from the top left."""
from PIL import Image,ImageDraw
import math
K='#101820';W='#ffffff';L='#d6d9dc';M='#a3a9b0';D='#646c76';NV='#1b3f6b';BL='#3f7ac0';SK='#9cc6ee';RD='#b3262b';RL='#e4645f';RK='#701216';GN='#3c7d46';GL='#79b26a';GK='#22502b';YE='#f2c545';YL='#fbe49a';YK='#a87a16';BR='#8f5f34';BB='#c1905a';BK='#573617';TN='#ead9ac';TK='#c5ab74'
A={}
KS=8
class SM:
    """the same drawing calls, redrawn large and smooth (for the Aero and Modern sets)"""
    def __init__(s,d,ol,ow): s.d,s.ol,s.ow=d,ol,ow
    def c(s,o): return s.ol if o==K else o
    def pt(s,p): return [((x+.5)*KS,(y+.5)*KS) for x,y in p]
    def line(s,p,fill=None,width=1):
        q=s.pt(p); w=int((width if width>1 else .9)*KS); f=s.c(fill); s.d.line(q,fill=f,width=w,joint='curve'); r=w/2-.5
        for x,y in(q[0],q[-1]): s.d.ellipse((x-r,y-r,x+r,y+r),fill=f)
    def loop(s,q,o):
        if o: s.d.line(q+[q[0],q[1]],fill=s.c(o),width=max(1,int(s.ow*KS)),joint='curve')
    def polygon(s,p,fill=None,outline=None): q=s.pt(p); s.d.polygon(q,fill=s.c(fill) if fill else None); s.loop(q,outline)
    def rectangle(s,b,fill=None,outline=None,width=1):
        x0,y0,x1,y1=b; r=min(1.6,(x1-x0+1)/4,(y1-y0+1)/4)*KS; s.d.rounded_rectangle((x0*KS,y0*KS,(x1+1)*KS-1,(y1+1)*KS-1),r,fill=s.c(fill) if fill else None,outline=s.c(outline) if outline else None,width=max(1,int(s.ow*KS)))
    def bx(s,b): return (b[0]*KS,b[1]*KS,(b[2]+1)*KS-1,(b[3]+1)*KS-1)
    def ellipse(s,b,fill=None,outline=None,width=1): s.d.ellipse(s.bx(b),fill=s.c(fill) if fill else None,outline=s.c(outline) if outline else None,width=max(1,int(s.ow*KS)))
    def arc(s,b,a0,a1,fill=None,width=1): s.d.arc(s.bx(b),a0,a1,fill=s.c(fill),width=int(max(.9,width)*KS))
    def pieslice(s,b,a0,a1,fill=None,outline=None): s.d.pieslice(s.bx(b),a0,a1,fill=s.c(fill) if fill else None,outline=s.c(outline) if outline else None,width=max(1,int(s.ow*KS)))
    def point(s,p,fill=None):
        for x,y in([p] if isinstance(p[0],(int,float)) else p): s.d.ellipse(s.bx((x,y,x,y)),fill=s.c(fill))
FN={}
def ic(f):
    FN[f.__name__]=f; im=Image.new('RGBA',(48,48)); d=ImageDraw.Draw(im); d.fontmode='1'; f(d,im); s=Image.new('RGBA',(48,48)); a=im.getchannel('A'); s.paste((0,0,0,85),(2,2),a.crop((0,0,46,46))); s.alpha_composite(im); A[f.__name__]=s; return f
P=lambda d,p,f,o=K:(d.polygon(p,fill=f,outline=o))
R=lambda d,b,f,o=K,w=1:d.rectangle(b,fill=f,outline=o,width=w)
C=lambda d,x,y,r,f,o=K,w=1:d.ellipse((x-r,y-r,x+r,y+r),fill=f,outline=o,width=w)
ln=lambda d,p,c,w=1:d.line(p,fill=c,width=w)
@ic
def combat(d,im): # crosshair over a target board
    C(d,23,23,20,W);C(d,23,23,16,RD,RK);C(d,23,23,11,W,RK);C(d,23,23,6,RD,RK)
    d.arc((4,4,42,42),180,270,fill=L,width=2)
    for a in((21,1,25,14),(21,32,25,45),(1,21,14,25),(32,21,45,25)): R(d,a,NV)
    ln(d,[(22,3),(22,13)],BL);ln(d,[(22,34),(22,43)],BL);ln(d,[(3,22),(13,22)],BL);ln(d,[(34,22),(43,22)],BL);R(d,(22,22,24,24),YE,YE)
@ic
def enemies(d,im): # soldier: helmet, face wrap, shoulders
    P(d,[(5,45),(8,35),(17,31),(30,31),(39,35),(42,45)],GN);P(d,[(9,43),(11,37),(18,33),(20,33),(17,43)],GL,GL)
    R(d,(17,31,30,45),GK);R(d,(19,35,22,42),D);R(d,(25,35,28,42),D);R(d,(17,26,30,32),BK)
    P(d,[(13,17),(34,17),(34,24),(30,30),(17,30),(13,24)],'#d9a47b');P(d,[(13,23),(34,23),(33,27),(30,31),(17,31),(14,27)],D);ln(d,[(16,25),(31,25)],M)
    R(d,(16,19,21,21),K);R(d,(26,19,31,21),K);d.point([(17,19),(27,19)],W)
    P(d,[(10,17),(11,9),(17,3),(30,3),(36,9),(37,17)],GN);P(d,[(13,14),(14,9),(18,5),(24,5),(18,9),(16,14)],GL,GL);R(d,(9,15,38,18),GK);R(d,(20,7,27,12),D);R(d,(21,8,23,9),M,M)
@ic
def maps(d,im): # folded map with a pin
    P(d,[(3,12),(16,7),(16,39),(3,44)],TN);P(d,[(16,7),(30,12),(30,44),(16,39)],TK);P(d,[(30,12),(44,7),(44,39),(30,44)],TN)
    P(d,[(4,30),(16,24),(16,33),(4,39)],GL,GL);P(d,[(17,24),(29,30),(29,38),(17,33)],GN,GN);P(d,[(31,33),(43,26),(43,38),(31,42)],SK,SK)
    ln(d,[(5,20),(16,16),(23,21),(30,20),(43,15)],RD,2);ln(d,[(16,7),(16,39)],K);ln(d,[(30,12),(30,44)],K)
    P(d,[(25,14),(33,28),(41,14)],RD);C(d,33,11,8,RD);P(d,[(27,15),(33,26),(39,15)],RD,RD);C(d,33,11,3,W);d.arc((27,5,39,17),180,265,fill=RL,width=2)
@ic
def party(d,im): # three people
    def man(x,y,c,l,s=1):
        P(d,[(x-10,y+25),(x-9,y+16),(x-5,y+12),(x+5,y+12),(x+9,y+16),(x+10,y+25)],c);ln(d,[(x-7,y+23),(x-7,y+17),(x-4,y+14)],l,2);C(d,x,y+5,6,'#e2b48d');d.pieslice((x-6,y-2,x+6,y+10),180,360,fill=BK,outline=K);d.point((x-3,y+4),W)
    man(12,8,GN,GL);man(35,8,RD,RL);man(23,17,NV,BL)
@ic
def loot(d,im): # open crate
    P(d,[(4,20),(23,27),(23,45),(4,37)],BB);P(d,[(23,27),(43,20),(43,37),(23,45)],BR);P(d,[(4,20),(24,13),(43,20),(23,27)],BK)
    P(d,[(4,20),(24,13),(20,4),(1,11)],BB);ln(d,[(6,16),(22,9)],BR)
    ln(d,[(5,28),(22,35)],BK);ln(d,[(24,35),(42,28)],BK);R(d,(11,24,14,40),YK);R(d,(32,24,35,41),YK)
    P(d,[(17,21),(20,10),(26,8),(29,17),(28,24),(23,25)],GN);P(d,[(29,18),(37,8),(41,12),(34,22)],M);ln(d,[(31,17),(37,10)],W);C(d,17,19,3,YE,YK)
@ic
def messages(d,im): # envelope and reply bubble
    R(d,(3,14,37,38),W);P(d,[(3,14),(20,28),(37,14)],L);ln(d,[(3,38),(15,25)],M);ln(d,[(37,38),(25,25)],M);ln(d,[(4,15),(36,15)],W);R(d,(3,14,37,38),None)
    P(d,[(20,4),(44,4),(44,20),(33,20),(28,26),(28,20),(20,20)],BL);ln(d,[(22,6),(42,6)],SK);[R(d,(x,11,x+3,14),W,W) for x in(25,31,37)]
@ic
def npcs(d,im): # personnel file with photo
    P(d,[(3,9),(17,9),(20,13),(44,13),(44,43),(3,43)],YK);P(d,[(3,16),(44,16),(44,43),(3,43)],YE);ln(d,[(4,17),(43,17)],YL);R(d,(11,4,39,37),W);ln(d,[(12,5),(38,5)],W)
    R(d,(14,8,25,22),SK);C(d,19,13,3,'#e2b48d');P(d,[(15,21),(16,17),(23,17),(24,21)],NV,NV)
    for y,x in((9,36),(13,34),(17,36),(26,36),(30,31)): ln(d,[(28 if y<20 else 14,y),(x,y)],D,2)
    P(d,[(3,26),(44,26),(44,43),(3,43)],YE);ln(d,[(4,27),(43,27)],YL);R(d,(15,32,33,38),W);ln(d,[(18,35),(30,35)],D)
@ic
def traders(d,im): # market stall
    R(d,(8,20,39,43),BB);R(d,(12,24,35,33),K);R(d,(13,28,18,32),RD,RD);R(d,(20,26,25,32),YE,YE);R(d,(27,29,33,32),GL,GL)
    P(d,[(4,34),(43,34),(41,43),(6,43)],BR);ln(d,[(6,35),(42,35)],BB)
    for i in range(5):
        x=3+i*8+(1 if i else 0);c=RD if i%2==0 else W;P(d,[(9+i*6,6),(15+i*6,6),(x+8,18),(x,18)],c);d.pieslice((x,13,x+8,23),0,180,fill=c,outline=K)
    ln(d,[(10,7),(38,7)],RL);C(d,34,38,6,YE,YK);ln(d,[(34,35),(34,41)],YK,2)
@ic
def world(d,im): # cloud, sun and a truck
    C(d,33,12,9,YE,YK);[ln(d,[(33+11*math.cos(a),12+11*math.sin(a)),(33+14*math.cos(a),12+14*math.sin(a))],YE,2) for a in(-2.6,-1.9,-1.1,-.3,.4)]
    C(d,12,17,7,W);C(d,21,13,8,W);C(d,29,18,6,W);R(d,(9,16,32,23),W,W);ln(d,[(9,24),(31,24)],K);ln(d,[(10,22),(31,22)],L,2)
    P(d,[(4,41),(4,29),(27,29),(27,33),(34,33),(40,37),(44,38),(44,41)],GN);ln(d,[(6,31),(25,31)],GL);P(d,[(29,35),(33,35),(37,38),(29,38)],SK);C(d,13,41,5,K);C(d,13,41,2,L);C(d,35,41,5,K);C(d,35,41,2,L)
@ic
def sound(d,im): # speaker
    P(d,[(4,17),(12,17),(23,6),(23,42),(12,31),(4,31)],M);P(d,[(13,17),(22,9),(22,14),(13,21)],L,L);R(d,(4,17,12,31),D);ln(d,[(6,19),(6,29)],M,2)
    for r,c in((8,NV),(14,NV),(20,NV)): d.arc((22-r,24-r,22+r,24+r),-48,48,fill=c,width=3)
    for r in(8,14,20): d.arc((23-r,25-r,21+r,23+r),-44,20,fill=BL,width=1)
@ic
def cinema(d,im): # clapper board
    R(d,(4,19,43,43),'#2c333c');R(d,(7,24,40,40),'#404954','#404954');P(d,[(4,12),(41,3),(43,10),(6,19)],W)
    for i in range(4): x=7+i*10;P(d,[(x,12-int(i*2.4)),(x+5,11-int(i*2.4)),(x+7,17-int(i*2.4)),(x+2,18-int(i*2.4))],K)
    R(d,(4,19,43,24),W);[P(d,[(8+i*10,19),(13+i*10,19),(10+i*10,24),(5+i*10,24)],K) for i in range(4)]
    P(d,[(19,27),(19,38),(29,32)],YE,YK)
@ic
def intel(d,im): # classified document under a magnifier
    P(d,[(6,3),(28,3),(36,11),(36,44),(6,44)],W);P(d,[(28,3),(28,11),(36,11)],L);R(d,(10,8,23,12),RD)
    for y in(17,21,25,29,33,37): ln(d,[(10,y),(31,y)],M)
    R(d,(14,20,27,22),K);R(d,(10,28,19,30),K);C(d,29,28,10,SK,K,1);C(d,29,28,8,'#cfe4f8',D);d.arc((23,22,35,34),180,270,fill=W,width=2);P(d,[(35,37),(38,34),(46,42),(43,45)],BR);ln(d,[(38,36),(44,42)],BB)
@ic
def sharing(d,im): # two computers linked
    def pc(x,y):
        R(d,(x,y,x+21,y+16),L);R(d,(x+3,y+3,x+18,y+13),NV);P(d,[(x+4,y+4),(x+11,y+4),(x+4,y+10)],BL,BL);R(d,(x+7,y+16,x+14,y+18),M);R(d,(x+2,y+19,x+19,y+22),L);ln(d,[(x+1,y+1),(x+20,y+1)],W)
    ln(d,[(12,27),(12,38),(24,38)],YK,3);ln(d,[(12,27),(12,38),(24,38)],YE,1);ln(d,[(34,20),(34,9),(24,9)],YK,3);ln(d,[(34,20),(34,9),(24,9)],YE,1);pc(2,3);pc(24,21)
@ic
def display(d,im): # monitor with a slider panel
    R(d,(3,4,40,33),L);ln(d,[(4,5),(39,5)],W);ln(d,[(4,5),(4,32)],W);R(d,(7,8,36,28),NV);P(d,[(8,9),(24,9),(8,22)],BL,BL);R(d,(33,30,37,31),GN,GN);R(d,(16,33,27,37),M);R(d,(10,37,33,41),L)
    R(d,(26,22,45,45),L);ln(d,[(27,23),(44,23)],W)
    for x,y in((30,36),(35,28),(40,33)): R(d,(x,26,x+1,41),D,D);R(d,(x-1,y,x+2,y+3),RD)
import base64,io,json,numpy as np
from PIL import ImageFilter,ImageEnhance,ImageChops
def smooth(f,ol,ow):
    im=Image.new('RGBA',(48*KS,48*KS)); f(SM(ImageDraw.Draw(im),ol,ow),im); return im
def sh(im,off,blur,alpha,col=(10,40,80)):
    a=im.getchannel('A').filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*alpha)); s=Image.new('RGBA',im.size); m=Image.new('L',im.size); m.paste(a,(0,off)); o=Image.new('RGBA',im.size,col+(0,)); o.putalpha(m); o.alpha_composite(im); return o
def aero(f):
    im=smooth(f,'#17456e',.8); rgb=ImageEnhance.Color(im.convert('RGB')).enhance(1.35); rgb=ImageEnhance.Brightness(rgb).enhance(1.08); a=im.getchannel('A'); N=48*KS
    y=np.linspace(0,1,N)[:,None]*np.ones((1,N)); x=np.linspace(-1,1,N)[None,:]*np.ones((N,1)); edge=.5+.09*x*x
    g=np.where(y<edge,.46-.5*y,.0)+np.clip((y-.78)*1.1,0,.24); g=(np.clip(g,0,1)*np.asarray(a)/255*255).astype('uint8'); hi=Image.new('RGBA',(N,N),(255,255,255,0)); hi.putalpha(Image.fromarray(g))
    o=rgb.convert('RGBA'); o.putalpha(a); o.alpha_composite(hi); return sh(o,14,10,.5).resize((96,96),Image.LANCZOS)
TINT=dict(combat='#fbe3e1',enemies='#e2efe0',maps='#fdf0cf',party='#e0eafa',world='#dff0fb',traders='#fde7dc',sound='#e6e3f8',messages='#d9e8fb',loot='#f3e6d6',npcs='#e4e8ee',cinema='#e3e5ea',intel='#e8eef4',sharing='#dcf0ee',display='#e2e7f3')
def modern(k,f):
    N=48*KS; g=smooth(f,'#33415a',.55).resize((int(N*.66),)*2,Image.LANCZOS); t=Image.new('RGBA',(N,N)); d=ImageDraw.Draw(t); d.rounded_rectangle((6,6,N-7,N-7),88,fill=TINT[k]); p=(N-g.width)//2; t.alpha_composite(g,(p,p)); return t.resize((96,96),Image.LANCZOS)
def division(k,f):
    N=48*KS; g=smooth(f,'#0a0b0c',.7); rgb=ImageEnhance.Color(g.convert('RGB')).enhance(.55).convert('RGBA'); rgb.putalpha(g.getchannel('A')); g=rgb.resize((int(N*.68),)*2,Image.LANCZOS)
    t=Image.new('RGBA',(N,N)); d=ImageDraw.Draw(t); c=62; pts=[(6,6),(N-6,6),(N-6,N-6-c),(N-6-c,N-6),(6,N-6)]; d.polygon(pts,fill='#24272b'); d.line(pts+[pts[0],pts[1]],fill='#565a61',width=7,joint='curve'); d.rectangle((6,6,96,18),fill='#ffe600'); p=(N-g.width)//2; t.alpha_composite(g,(p,p)); return t.resize((96,96),Image.LANCZOS)
def crt(im):
    a=np.asarray(im).astype(float); l=(a[...,0]*.35+a[...,1]*.5+a[...,2]*.15)/255; q=np.digitize(l,[.14,.34,.6,.86]); pal=np.array([[26,4,4],[112,14,14],[214,32,30],[255,96,84],[255,240,236]]); o=np.dstack([pal[q],a[...,3]]).astype('uint8'); sh=(a[...,3]<120)&(a[...,3]>0); o[sh]=[0,0,0,0]
    b=Image.fromarray(o,'RGBA'); w=Image.new('RGBA',b.size); m=b.getchannel('A').point(lambda v:255 if v>128 else 0); g=ImageChops.subtract(m.filter(ImageFilter.MaxFilter(3)),m); w.paste((255,42,42,255),(0,0),g); w.alpha_composite(b); return w
S={'div':{k:division(k,f) for k,f in FN.items()},'crt':{k:crt(i) for k,i in A.items()},'ws':A,'aero':{k:aero(f) for k,f in FN.items()},'modern':{k:modern(k,f) for k,f in FN.items()}}
u=lambda im:(lambda b:(im.save(b,'PNG'),'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode())[1])(io.BytesIO())
open('ws/icons.js','w').write('window.WK_ICONS='+json.dumps({s:{k:u(i) for k,i in m.items()} for s,m in S.items()})+';')
v=Image.new('RGB',(14*108,5*112),(255,255,255)); d=ImageDraw.Draw(v); d.rectangle((0,0,1512,224),fill=(12,10,10)); d.rectangle((0,224,1512,336),fill=(56,83,107)); d.rectangle((0,336,1512,448),fill=(120,195,238))
for r,(s,m) in enumerate(S.items()):
    for i,im in enumerate(m.values()): x=im.resize((96,96),Image.NEAREST); v.paste(x,(6+i*108,8+r*112),x)
v.save('icoview.png'); print({s:len(m) for s,m in S.items()})
