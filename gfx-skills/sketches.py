from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
W,H=640,800
F='/home/claude/ofek-render/assets/fonts/Heebo.ttf'
def f(s): return ImageFont.truetype(F,s)
def rtl(t): return t
def halftone(d,box,col,step=10,rmax=4.5,seed=1):
    x0,y0,x1,y1=box; r=random.Random(seed)
    for y in range(y0,y1,step):
        for x in range(x0,x1,step):
            k=(math.sin(x/37)+math.cos(y/29)+2)/4; rr=rmax*k
            d.ellipse([x-rr,y-rr,x+rr,y+rr],fill=col)
def save(im,n): im.convert('RGB').save('web/%s.jpg'%n,quality=86)
# 1 bauhaus collage
im=Image.new('RGB',(W,H),(196,220,236)); d=ImageDraw.Draw(im)
d.rectangle([60,420,580,760],fill=(244,238,226)); d.ellipse([330,90,590,350],fill=(250,200,20)); d.pieslice([40,250,360,570],180,360,fill=(20,50,140))
halftone(d,(150,300,420,700),(25,25,25),9,4,2)
d.line([0,380,640,380],fill=(0,0,0),width=3); d.line([470,0,470,800],fill=(0,0,0),width=2)
for i in range(6): d.ellipse([500+i*18,700,508+i*18,708],fill=(0,0,0))
d.polygon([(160,700),(300,470),(318,478),(190,700)],fill=(20,20,20)); d.line([300,470,420,330],fill=(20,20,20),width=10)
save(im,'sk-bauhaus')
# 2 retro birthday poster
im=Image.new('RGB',(W,H),(250,240,215)); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,190],fill=(0,170,180)); d.text((W-40,40),rtl('היום שבו נולדתי'),font=f(54),fill=(255,255,255),anchor='ra')
d.text((W//2,150),'12.12.1983',font=f(60),fill=(255,40,140),anchor='mm',stroke_width=3,stroke_fill=(20,20,20))
halftone(d,(0,190,640,800),(255,190,60),14,5,3)
d.ellipse([200,260,440,560],fill=(240,190,150),outline=(20,20,20),width=4); d.rectangle([170,540,470,800],fill=(255,40,140))
for i,(x,y) in enumerate([(30,250),(470,280),(40,600),(480,620)]):
    d.rectangle([x,y,x+140,y+110],fill=(255,255,255),outline=(20,20,20),width=3); d.rectangle([x+10,y+10,x+130,y+60],fill=(30,30,30) if i%2 else (0,170,180)); d.line([x+10,y+80,x+120,y+80],fill=(40,40,40),width=4)
save(im,'sk-birthday')
# 3 calendar
im=Image.new('RGB',(W,H),(250,246,236)); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,230],fill=(232,196,140)); d.polygon([(0,230),(120,120),(220,170),(330,90),(460,160),(640,110),(640,230)],fill=(214,170,110))
d.text((W//2,60),rtl('דצמבר 2026'),font=f(52),fill=(20,34,70),anchor='mm'); d.text((W//2,115),rtl('כסלו–טבת תשפ״ז'),font=f(26),fill=(20,34,70),anchor='mm')
cw,ch=84,100; n=0; rows=[[None,None,1,2,3,4,5],[6,7,8,9,10,11,12],[13,14,15,16,17,18,19],[20,21,22,23,24,25,26],[27,28,29,30,31,None,None]]
for r,row in enumerate(rows):
    for c,v in enumerate(row):
        x=W-30-(c+1)*cw; y=260+r*ch
        d.rectangle([x,y,x+cw-6,y+ch-6],outline=(20,34,70),width=2,fill=(255,252,244))
        if v:
            d.text((x+cw-12,y+8),str(v),font=f(18),fill=(20,34,70),anchor='ra'); d.ellipse([x+25,y+40,x+45,y+60],fill=(200,140,100)); d.rectangle([x+28,y+60,x+42,y+86],fill=(20,60,120) if 4<=v<=11 else (120,90,60))
save(im,'sk-calendar')
# 4 candle climber
im=Image.new('RGB',(W,H),(10,18,40)); d=ImageDraw.Draw(im)
glow=Image.new('L',(W,H),0); ImageDraw.Draw(glow).ellipse([200,0,440,260],fill=255); glow=glow.filter(ImageFilter.GaussianBlur(60)); im.paste((255,190,60),mask=glow)
d=ImageDraw.Draw(im); d.rectangle([230,200,410,800],fill=(30,70,190)); d.polygon([(320,40),(355,150),(320,200),(285,150)],fill=(255,210,80))
for x in (250,300,380): d.rectangle([x,200,x+18,200+random.Random(x).randint(120,300)],fill=(60,100,220))
d.line([330,200,300,520],fill=(230,230,230),width=3)
d.ellipse([268,505,292,529],fill=(230,190,160)); d.rectangle([272,529,290,565],fill=(235,225,200)); d.line([272,540,250,575],fill=(40,40,40),width=5); d.line([290,565,240,585],fill=(40,40,40),width=5)
d.rectangle([270,545,292,551],fill=(140,80,30))
save(im,'sk-candle')
# 5 superhero pizza
im=Image.new('RGB',(W,H),(250,150,80)); d=ImageDraw.Draw(im)
for i in range(8): d.rectangle([i*80,560-random.Random(i).randint(60,220),i*80+70,800],fill=(120,70,90))
d.polygon([(250,330),(120,470),(300,420)],fill=(210,30,40)); d.ellipse([260,260,380,380],fill=(40,70,180)); d.ellipse([285,180,355,250],fill=(230,190,160)); d.polygon([(300,330),(320,300),(340,330),(320,350)],fill=(250,210,30))
d.ellipse([380,230,470,320],fill=(240,190,80)); d.ellipse([392,242,458,308],fill=(220,60,40))
for x,y in ((480,180),(520,260),(150,200)): d.polygon([(x,y),(x+40,y-10),(x+20,y+15)],fill=(90,90,100))
save(im,'sk-hero')
# 6 sufganiyot street
im=Image.new('RGB',(W,H),(40,30,50)); d=ImageDraw.Draw(im)
for i in range(5): d.arc([i*140-40,250,i*140+120,450],180,360,fill=(220,190,140),width=14)
for i in range(30): x=i*22; d.ellipse([x,150+10*math.sin(i),x+6,156+10*math.sin(i)],fill=(255,220,120))
d.rectangle([260,420,380,800],fill=(190,150,100)); d.ellipse([280,320,360,410],fill=(230,190,160))
for x,y in ((140,300),(470,250),(420,480),(180,520)): d.ellipse([x,y,x+70,y+55],fill=(220,160,90)); d.ellipse([x+28,y+10,x+42,y+22],fill=(200,30,50)); d.arc([x,y,x+70,y+55],200,340,fill=(255,255,255),width=6)
d.text((W//2,90),rtl('חנוכה שמח'),font=f(56),fill=(255,220,140),anchor='mm')
save(im,'sk-sufganiyot')
# 7 cinematic reveal
im=Image.new('RGB',(W,H),(30,34,26)); d=ImageDraw.Draw(im)
d.rectangle([0,560,640,800],fill=(120,125,130)); d.ellipse([230,470,410,560],fill=(200,140,70)); d.ellipse([300,490,340,520],fill=(170,20,30))
for i in range(160): r=random.Random(i); x=r.randint(200,440); y=r.randint(250,500); d.ellipse([x,y,x+2,y+2],fill=(245,245,245))
d.rectangle([280,200,360,260],fill=(150,150,150)); d.rectangle([250,120,300,150],fill=(220,180,150))
for i in range(9): x=60+i*14; d.rectangle([x,300,x+6,360],fill=(220,180,60)); d.ellipse([x-1,288,x+7,300],fill=(255,200,80))
d.text((W//2,80),rtl('חנוכה שמח!'),font=f(52),fill=(230,190,90),anchor='mm')
save(im,'sk-reveal')
