import cairocffi as cairo, math, random
from PIL import Image, ImageFilter, ImageEnhance
SRC='/mnt/user-data/uploads/d6355436-exec-71b51905-1a0d-4580-a95d-52a39bba6848.png'
base=Image.open(SRC).convert('RGB'); W,H=base.size
# leggero tono invernale: un po' più freddo e meno saturo
b2=ImageEnhance.Color(base).enhance(0.92)
cool=Image.new('RGB',(W,H),(120,150,210)); base=Image.blend(b2,cool,0.10)
base.convert('RGBA').save('/tmp/_b.png')
surf=cairo.ImageSurface.create_from_png('/tmp/_b.png'); c=cairo.Context(surf)
rnd=random.Random(7)
def snowcap(x0,x1,y,h,seed=0):
    r=random.Random(seed); n=max(4,int((x1-x0)/22))
    c.new_path(); c.move_to(x0-4,y+h*0.6)
    pts=[]
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; pts.append((x,y-h*(0.35+0.65*r.random())))
    for i,(x,yy) in enumerate(pts):
        if i==0: c.line_to(x,yy)
        else:
            px,py=pts[i-1]; c.curve_to(px+(x-px)*0.5,py-h*0.25,px+(x-px)*0.5,yy-h*0.25,x,yy)
    c.line_to(x1+4,y+h*0.6)
    # bordo inferiore con colature
    k=max(3,int((x1-x0)/40))
    for i in range(k,-1,-1):
        x=x0+(x1-x0)*i/k; c.line_to(x, y+h*(0.55+0.5*r.random()))
    c.close_path()
    c.set_source_rgba(0.08,0.06,0.15,0.9); c.set_line_width(5); c.stroke_preserve()
    g=cairo.LinearGradient(0,y-h,0,y+h); g.add_color_stop_rgb(0,1,1,1); g.add_color_stop_rgb(1,0.80,0.87,0.98); c.set_source(g); c.fill()
def snowline(pts,w,seed=0):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(0.08,0.06,0.15,0.9); c.set_line_width(w+6); c.stroke_preserve()
    c.set_source_rgb(0.97,0.98,1); c.set_line_width(w); c.stroke()
    r=random.Random(seed)
    for i in range(len(pts)-1):
        (x0,y0),(x1,y1)=pts[i],pts[i+1]
        for t in [0.2,0.5,0.8]:
            x=x0+(x1-x0)*t; y=y0+(y1-y0)*t; rr=w*0.55*(0.7+0.6*r.random())
            c.arc(x,y-w*0.25,rr,0,2*math.pi); c.set_source_rgb(0.97,0.98,1); c.fill()
def hat(cx,cy,w,ang):
    c.save(); c.translate(cx,cy); c.rotate(ang)
    c.new_path(); c.move_to(-w*0.48,0); c.curve_to(-w*0.35,-w*0.6,w*0.05,-w*0.85,w*0.45,-w*0.7); c.curve_to(w*0.6,-w*0.45,w*0.5,-w*0.2,w*0.48,0); c.close_path()
    g=cairo.LinearGradient(-w*0.5,0,w*0.5,-w*0.6); g.add_color_stop_rgb(0,0.85,0.08,0.13); g.add_color_stop_rgb(1,0.55,0.02,0.06)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(0.2,0.02,0.04); c.set_line_width(w*0.035); c.stroke()
    def fur(x,y,ww,hh):
        c.new_path(); c.move_to(x+hh/2,y)
        c.arc(x+ww-hh/2,y+hh/2,hh/2,-math.pi/2,math.pi/2); c.arc(x+hh/2,y+hh/2,hh/2,math.pi/2,3*math.pi/2); c.close_path()
        c.set_source_rgb(1,1,1); c.fill_preserve(); c.set_source_rgb(0.2,0.02,0.04); c.set_line_width(w*0.03); c.stroke()
    fur(-w*0.56,-w*0.12,w*1.12,w*0.24)
    c.arc(w*0.47,-w*0.7,w*0.13,0,2*math.pi); c.set_source_rgb(1,1,1); c.fill_preserve(); c.set_source_rgb(0.2,0.02,0.04); c.stroke()
    c.restore()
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
def tree(cx,by,h):
    w=h*0.62
    c.rectangle(cx-h*0.06,by-h*0.12,h*0.12,h*0.12); c.set_source_rgb(0.35,0.2,0.1); c.fill()
    for i,(yy,ww) in enumerate([(0.12,1.0),(0.42,0.78),(0.68,0.55)]):
        c.new_path(); c.move_to(cx-w*ww/2,by-h*yy); c.line_to(cx+w*ww/2,by-h*yy); c.line_to(cx,by-h*(yy+0.42)); c.close_path()
        c.set_source_rgb(0.08,0.45,0.2); c.fill_preserve(); c.set_source_rgb(0.03,0.15,0.06); c.set_line_width(3); c.stroke()
        c.new_path(); c.move_to(cx-w*ww/2+4,by-h*yy); c.line_to(cx+w*ww/2-4,by-h*yy); c.set_source_rgb(1,1,1); c.set_line_width(4); c.stroke()
    r=random.Random(3)
    for k in range(12):
        t=r.random(); yy=0.15+0.65*t; ww=(1-t*0.75)*w*0.42; x=cx+(r.random()*2-1)*ww; y=by-h*yy
        c.arc(x,y,4.5,0,2*math.pi); c.set_source_rgb(*COLS[k%5]); c.fill()
    # stella
    c.save(); c.translate(cx,by-h*1.12); c.new_path()
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=h*0.11 if i%2==0 else h*0.045; c.line_to(rr*math.cos(a),rr*math.sin(a))
    c.close_path(); c.set_source_rgb(1,0.85,0.2); c.fill_preserve(); c.set_source_rgb(0.5,0.3,0); c.set_line_width(2); c.stroke(); c.restore()

# alberello di Natale sul solaio del palazzo diroccato a sinistra
tree(150, 688, 120)
# neve
snowcap(128,820,314,20,1)              # sopra la scritta DEMOLITION
snowcap(214,440,32,14,2)               # tratto alto della Z
snowcap(336,520,918,16,3)              # tetto della cabina
snowcap(44,218,898,10,4)               # ringhiera
snowcap(22,245,1002,15,5)              # cofano
snowline([(300,835),(360,720),(420,620),(470,532)],12,6)   # braccio
snowline([(548,520),(600,555),(660,600),(705,650)],11,7)   # avambraccio
# lucine sotto la scritta e lungo la ringhiera
garland(130,460,815,460,40,16,0)
garland(46,902,216,902,18,6,2)
# cappello di Babbo Natale sul gomito del braccio
hat(372,912,120,-0.18)
# fiocchi di neve fermi (quelli che cadono li aggiunge il gioco) e brina negli angoli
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
out.resize((470,836)).save('/tmp/cover_xmas_prev.png')
