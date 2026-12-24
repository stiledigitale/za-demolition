import cairocffi as cairo, math, random
import numpy as np
from PIL import Image, ImageEnhance
SRC='/mnt/user-data/uploads/d6355436-exec-71b51905-1a0d-4580-a95d-52a39bba6848.png'
orig=Image.open(SRC).convert('RGB'); W,H=orig.size; A=np.asarray(orig).astype(int)
b2=ImageEnhance.Color(orig).enhance(0.92); base=Image.blend(b2,Image.new('RGB',(W,H),(120,150,210)),0.10)
base.convert('RGBA').save('/tmp/_b.png')
surf=cairo.ImageSurface.create_from_png('/tmp/_b.png'); c=cairo.Context(surf)

def profile(mask, x0, x1, y0, y1):
    """per ogni colonna la prima riga (dall'alto) dove la maschera è piena"""
    out={}
    for x in range(x0,x1):
        col=np.where(mask[y0:y1,x])[0]
        if len(col): out[x]=y0+col[0]
    return out
white=(A[:,:,0]>225)&(A[:,:,1]>225)&(A[:,:,2]>225)
yellow=(A[:,:,0]>200)&(A[:,:,1]>200)&(A[:,:,2]<90)
def runs(prof, maxjump=5, minlen=8):
    xs=sorted(prof); groups=[]; cur=[]
    for x in xs:
        if cur and (x!=cur[-1]+1 or abs(prof[x]-prof[cur[-1]])>maxjump):
            if len(cur)>=minlen: groups.append(cur)
            cur=[]
        cur.append(x)
    if len(cur)>=minlen: groups.append(cur)
    return groups
def smooth(v,k=5):
    v=np.array(v,float); ker=np.ones(k)/k; p=np.pad(v,(k//2,k//2),mode='edge'); return np.convolve(p,ker,'valid')
def snow_on(prof, xs, thick, seed, drips=True, outline=3.0, over=3):
    r=random.Random(seed); xs=list(xs); n=len(xs)
    top=smooth([prof[x] for x in xs],7)
    # spessore con gobbe morbide (somma di seni), più sottile alle estremità
    ph=[r.random()*6.28 for _ in range(3)]
    th=[]
    for i,x in enumerate(xs):
        t=i/max(1,n-1); end=min(1,min(t,1-t)*n/14+0.35)
        th.append(thick*end*(0.78+0.14*math.sin(x*0.045+ph[0])+0.10*math.sin(x*0.11+ph[1])+0.05*math.sin(x*0.27+ph[2])))
    up=[(x, top[i]-th[i]) for i,x in enumerate(xs)]
    # bordo inferiore: segue il filo con piccole colature arrotondate
    lo=[]; i=0
    dr=[]
    if drips:
        k=max(1,n//55)
        for _ in range(k):
            dr.append((r.randrange(n//8, max(n//8+1, n-n//8)), r.uniform(6,13), r.uniform(6,11)))
    for i,x in enumerate(xs):
        y=top[i]+over
        for (ci,dl,dw) in dr:
            d=abs(i-ci)
            if d<dw: y+=dl*math.cos(d/dw*math.pi/2)**2
        lo.append((x,y))
    xl=xs[0]-2; xr=xs[-1]+2
    c.new_path(); c.move_to(xl, top[0]+over)
    for p in up: c.line_to(*p)
    c.line_to(xr, top[-1]+over)
    for p in reversed(lo): c.line_to(*p)
    c.close_path()
    path=c.copy_path()
    c.set_source_rgba(0.05,0.03,0.12,0.95); c.set_line_width(outline*2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    ytop=min(p[1] for p in up); ybot=max(p[1] for p in lo)
    g=cairo.LinearGradient(0,ytop,0,ybot); g.add_color_stop_rgb(0,1,1,1); g.add_color_stop_rgb(0.55,0.96,0.98,1); g.add_color_stop_rgb(1,0.70,0.80,0.96)
    c.set_source(g); c.fill()
    # luce in cima e ombra azzurra sotto
    c.new_path(); c.move_to(*up[0])
    for p in up[1:]: c.line_to(p[0], p[1]+2.2)
    c.set_source_rgba(1,1,1,0.9); c.set_line_width(2); c.stroke()
    # brillantini
    for _ in range(max(2,n//40)):
        j=r.randrange(n); x,y=up[j]; y+=th[j]*0.45
        c.set_source_rgba(1,1,1,0.95); c.set_line_width(1.2)
        for a in (0,math.pi/2):
            c.move_to(x-3.5*math.cos(a),y-3.5*math.sin(a)); c.line_to(x+3.5*math.cos(a),y+3.5*math.sin(a)); c.stroke()
    # ghiaccioli
    if drips:
        for _ in range(max(1,n//60)):
            j=r.randrange(n//6, max(n//6+1,n-n//6)); x,y=lo[j]; L=r.uniform(9,20)
            c.new_path(); c.move_to(x-3,y-1); c.line_to(x+3,y-1); c.line_to(x+0.5,y+L); c.close_path()
            gi=cairo.LinearGradient(0,y,0,y+L); gi.add_color_stop_rgba(0,0.85,0.93,1,0.95); gi.add_color_stop_rgba(1,0.85,0.93,1,0.3)
            c.set_source(gi); c.fill()

# DEMOLITION: neve sopra ogni lettera (riempimento bianco)
pd=profile(white,120,830,300,360)
for g in runs(pd,4,10): snow_on(pd,g,15,g[0])
# logo ZA: neve sopra i tratti gialli
pz=profile(yellow,190,760,15,300)
for g in runs(pz,3,14):
    if len(g)>=14: snow_on(pz,g,11,g[0]+1,drips=len(g)>60,outline=2.5,over=2)

# lucine sotto la scritta
COLS=[(1,0.23,0.23),(1,0.82,0.23),(0.23,0.86,0.42),(0.23,0.70,1),(1,0.48,0.84)]
def garland(x0,y0,x1,y1,sag,n,seed=0):
    c.new_path(); c.move_to(x0,y0); c.curve_to(x0+(x1-x0)/3,y0+sag,x0+2*(x1-x0)/3,y1+sag,x1,y1)
    c.set_source_rgb(0.06,0.18,0.08); c.set_line_width(4); c.stroke()
    for i in range(1,n):
        t=i/n; mt=1-t
        x=mt**3*x0+3*mt*mt*t*(x0+(x1-x0)/3)+3*mt*t*t*(x0+2*(x1-x0)/3)+t**3*x1
        y=mt**3*y0+3*mt*mt*t*(y0+sag)+3*mt*t*t*(y1+sag)+t**3*y1
        col=COLS[(i+seed)%len(COLS)]
        g=cairo.RadialGradient(x,y+12,0,x,y+12,30); g.add_color_stop_rgba(0,*col,0.75); g.add_color_stop_rgba(1,*col,0); c.set_source(g); c.arc(x,y+12,30,0,2*math.pi); c.fill()
        c.save(); c.translate(x,y+12); c.scale(1,1.35); c.arc(0,0,7,0,2*math.pi); c.restore(); c.set_source_rgb(*col); c.fill()
        c.save(); c.translate(x-2,y+9); c.scale(1,1.3); c.arc(0,0,2.5,0,2*math.pi); c.restore(); c.set_source_rgba(1,1,1,0.8); c.fill()
        c.rectangle(x-4,y-1,8,6); c.set_source_rgb(0.15,0.15,0.15); c.fill()
garland(130,462,815,462,40,16,0)
# alberello sul palazzo diroccato
def tree(cx,by,h):
    w=h*0.62
    c.rectangle(cx-h*0.06,by-h*0.12,h*0.12,h*0.12); c.set_source_rgb(0.35,0.2,0.1); c.fill()
    for (yy,ww) in [(0.12,1.0),(0.42,0.78),(0.68,0.55)]:
        c.new_path(); c.move_to(cx-w*ww/2,by-h*yy); c.line_to(cx+w*ww/2,by-h*yy); c.line_to(cx,by-h*(yy+0.42)); c.close_path()
        c.set_source_rgb(0.08,0.45,0.2); c.fill_preserve(); c.set_source_rgb(0.03,0.15,0.06); c.set_line_width(3); c.stroke()
        c.new_path(); c.move_to(cx-w*ww/2+4,by-h*yy); c.line_to(cx+w*ww/2-4,by-h*yy); c.set_source_rgb(1,1,1); c.set_line_width(4); c.stroke()
    r=random.Random(3)
    for k in range(12):
        t=r.random(); yy=0.15+0.65*t; ww=(1-t*0.75)*w*0.42; x=cx+(r.random()*2-1)*ww; y=by-h*yy
        c.arc(x,y,4.5,0,2*math.pi); c.set_source_rgb(*COLS[k%5]); c.fill()
    c.save(); c.translate(cx,by-h*1.12); c.new_path()
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=h*0.11 if i%2==0 else h*0.045; c.line_to(rr*math.cos(a),rr*math.sin(a))
    c.close_path(); c.set_source_rgb(1,0.85,0.2); c.fill_preserve(); c.set_source_rgb(0.5,0.3,0); c.set_line_width(2); c.stroke(); c.restore()
tree(150,688,120)
# fiocchi fermi e brina negli angoli
r=random.Random(11)
for i in range(260):
    x=r.random()*W; y=r.random()*H*0.82; rr=1+r.random()*3.2
    c.arc(x,y,rr,0,2*math.pi); c.set_source_rgba(1,1,1,0.45+0.5*r.random()); c.fill()
for (cx,cy) in [(0,0),(W,0)]:
    g=cairo.RadialGradient(cx,cy,0,cx,cy,380); g.add_color_stop_rgba(0,1,1,1,0.55); g.add_color_stop_rgba(1,1,1,1,0)
    c.set_source(g); c.rectangle(0,0,W,H); c.fill()
surf.write_to_png('/tmp/_x.png')
out=Image.open('/tmp/_x.png').convert('RGB')
out.save('/home/claude/za-demolition/gioco/img/cover_xmas.webp',quality=82,method=6)
out.crop((100,0,860,520)).save('/tmp/cv_top.png'); out.resize((470,836)).save('/tmp/cover_xmas_prev.png')
