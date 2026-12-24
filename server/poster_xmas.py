import cairocffi as cairo, math, random, io
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F9='/tmp/fnt/package/files/barlow-latin-900-italic.woff'; F8='/tmp/fnt/package/files/barlow-latin-800-normal.woff'
COVER=Image.open('/home/claude/za-demolition/gioco/img/cover_xmas.webp').convert('RGB')
def build(W,H,out):
    s=W/COVER.width; bg=COVER.resize((W,int(COVER.height*s)),Image.LANCZOS).crop((0,0,W,H))
    bg.convert('RGBA').save('/tmp/_p.png'); surf=cairo.ImageSurface.create_from_png('/tmp/_p.png'); c=cairo.Context(surf)
    # sfumatura scura in basso per i testi
    y0=H-640
    g=cairo.LinearGradient(0,y0,0,H); g.add_color_stop_rgba(0,0.03,0.02,0.1,0); g.add_color_stop_rgba(0.35,0.03,0.02,0.1,0.75); g.add_color_stop_rgba(1,0.03,0.02,0.1,0.95)
    c.set_source(g); c.rectangle(0,y0,W,H-y0); c.fill()
    # nastro rosso
    rx,ry,rw,rh=70,H-500,W-140,150
    def rr(x,y,w,h,r):
        c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
    c.save(); c.translate(W/2,ry+rh/2); c.rotate(-0.035); c.translate(-W/2,-(ry+rh/2))
    rr(rx+8,ry+12,rw,rh,30); c.set_source_rgba(0,0,0,0.45); c.fill()
    rr(rx,ry,rw,rh,30); gg=cairo.LinearGradient(0,ry,0,ry+rh); gg.add_color_stop_rgb(0,0.88,0.12,0.18); gg.add_color_stop_rgb(1,0.62,0.04,0.10); c.set_source(gg); c.fill_preserve()
    c.set_source_rgb(1,1,1); c.set_line_width(6); c.stroke()
    # neve sul nastro
    r=random.Random(5); c.new_path(); c.move_to(rx+20,ry+4)
    n=24
    for i in range(n+1):
        x=rx+20+(rw-40)*i/n; c.line_to(x, ry-6-10*abs(math.sin(i*1.3+r.random())))
    c.line_to(rx+rw-20,ry+4)
    for i in range(n,-1,-1):
        x=rx+20+(rw-40)*i/n; c.line_to(x, ry+6+(9 if i%5==2 else 2))
    c.close_path(); c.set_source_rgba(0.05,0.03,0.12,0.9); c.set_line_width(4); c.stroke_preserve(); c.set_source_rgb(0.98,0.99,1); c.fill()
    # alberelli ai lati del nastro
    def tree(cx,by,h):
        w=h*0.62
        for (yy,ww) in [(0.05,1.0),(0.38,0.78),(0.64,0.55)]:
            c.new_path(); c.move_to(cx-w*ww/2,by-h*yy); c.line_to(cx+w*ww/2,by-h*yy); c.line_to(cx,by-h*(yy+0.42)); c.close_path()
            c.set_source_rgb(0.12,0.62,0.28); c.fill_preserve(); c.set_source_rgb(0.02,0.18,0.07); c.set_line_width(3); c.stroke()
        for k,(dx,dy) in enumerate([(-0.18,0.2),(0.2,0.3),(-0.08,0.5),(0.12,0.62),(0,0.78)]):
            c.arc(cx+dx*w,by-h*dy,4.5,0,2*math.pi); c.set_source_rgb(*[(1,.85,.2),(1,.3,.3),(.3,.7,1),(1,1,1),(1,.5,.85)][k]); c.fill()
        c.save(); c.translate(cx,by-h*1.08); c.new_path()
        for i in range(10):
            a=-math.pi/2+i*math.pi/5; q=h*0.12 if i%2==0 else h*0.05; c.line_to(q*math.cos(a),q*math.sin(a))
        c.close_path(); c.set_source_rgb(1,0.85,0.2); c.fill(); c.restore()
    tree(rx+64,ry+rh-26,96); tree(rx+rw-64,ry+rh-26,96)
    c.restore()
    surf.write_to_png('/tmp/_p2.png'); im=Image.open('/tmp/_p2.png').convert('RGBA'); d=ImageDraw.Draw(im)
    def ctext(t,y,font,fill,stroke=6,sc=(10,5,25),rot=0):
        bb=d.textbbox((0,0),t,font=font,stroke_width=stroke); tw=bb[2]-bb[0]; th=bb[3]-bb[1]
        L=Image.new('RGBA',(tw+40,th+40),(0,0,0,0)); ImageDraw.Draw(L).text((20-bb[0],20-bb[1]),t,font=font,fill=fill,stroke_width=stroke,stroke_fill=sc)
        if rot: L=L.rotate(rot,expand=True,resample=Image.BICUBIC)
        im.alpha_composite(L,((W-L.width)//2,int(y-L.height/2)))
    def fit(t,f,size,maxw):
        while size>20:
            ft=ImageFont.truetype(f,size)
            if d.textlength(t,font=ft)<=maxw: return ft
            size-=2
        return ImageFont.truetype(f,size)
    ctext("Buon Natale e Buone Feste!", ry-62, fit("Buon Natale e Buone Feste!",F9,72,W-110), (255,214,64), 7, (90,5,15), 2)
    ctext("SFIDA DI NATALE", ry+rh/2+4, fit("SFIDA DI NATALE",F9,92,rw-230), (255,255,255), 5, (90,5,15), 2)
    ctext("Demolisci il palazzo di Bolzano", ry+rh+62, fit("Demolisci il palazzo di Bolzano",F9,52,W-120), (255,255,255), 5)
    ctext("stesso palazzo per tutti · fino al 6 gennaio", ry+rh+122, fit("stesso palazzo per tutti · fino al 6 gennaio",F8,36,W-140), (255,220,90), 4)
    # pulsante "GIOCA ANCHE TU"
    pw,ph=520,92; px,py=(W-pw)//2, H-105
    b=Image.new('RGBA',(pw+20,ph+20),(0,0,0,0)); bd=ImageDraw.Draw(b)
    bd.rounded_rectangle((10,14,pw+10,ph+14),radius=46,fill=(0,0,0,120)); bd.rounded_rectangle((6,6,pw+6,ph+6),radius=46,fill=(255,230,0,255),outline=(17,17,17,255),width=6)
    im.alpha_composite(b,(px-6,int(py-ph/2-6)))
    ctext("GIOCA ANCHE TU!", py+2, fit("GIOCA ANCHE TU!",F9,54,pw-60), (17,17,17), 0)
    im.convert('RGB').save(out,quality=90)
build(1080,1350,'/home/claude/xmas/za_sfida_natale_post.jpg')
build(1080,1920,'/home/claude/xmas/za_sfida_natale_storia.jpg')
