import skia,math
from host import *
s=skia.Surface(800,800); c=s.getCanvas(); c.drawRect(skia.Rect(0,0,800,800),skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,800)],[col(255,214,92),col(246,158,56)])))
c.save(); c.translate(400,400)
import random; R=random.Random(4)
pts=[((372+R.uniform(-22,14))*math.cos(a),(372+R.uniform(-22,14))*math.sin(a)) for a in [2*math.pi*i/15 for i in range(15)]]
shape(c,path(pts,True),col(128,98,74),16)
for x,y in ((-300,-60),(-230,-235),(20,-325),(262,-190),(310,60),(-290,150)): c.drawPath(path([(x-22,y-8),(x+4,y+6),(x+26,y-4)]),line(col(84,62,48),9))
c.drawCircle(0,0,262,fill(col(66,40,34))); c.drawCircle(0,0,262,skia.Paint(Shader=skia.GradientShader.MakeRadial((0,0),262,[col(255,196,100,1),col(230,130,50,.55),col(120,60,36,.0)]))); 
clip=skia.Path(); clip.addCircle(0,0,262); clip.addRect(skia.Rect(-262,-420,262,0)); c.save(); c.clipPath(clip,skia.ClipOp.kIntersect,True)
c.scale(470,470); host(c,-.02,-1.13,1,dict(hip=.54,hl=(-.40,.42),hr=(.14,-.42),bend=-1,eye='open',mouth='grin',look=(.012,.0)),1.0); c.restore()
c.drawCircle(0,0,262,line(INK,20)) if 0 else c.drawArc(skia.Rect(-262,-262,262,262),0,180,False,line(INK,20))
[c.drawArc(skia.Rect(-262,-262,262,262),a,b,False,line(INK,20)) for a,b in ((180,34),(326,34))]
c.restore(); s.makeImageSnapshot().save('avatar.png')
from film import im,SMP,FB,FX
W,H=2560,1440; s=skia.Surface(W,H); c=s.getCanvas(); i=im('c4'); 
# cover crop on the room
sw=1500; sh=sw*H/W; c.drawImageRect(i,skia.Rect.MakeXYWH(60,1290+.0,sw,sh),skia.Rect(0,0,W,H),SMP); c.drawRect(skia.Rect(0,0,W,H),fill(col(18,12,22,.45)))
k=W/sw
def t(txt,y,size,f,cc):
    ff=skia.Font(f,size); w=ff.measureText(txt); x=1130; c.drawString(txt,x,y,ff,line(INK,size*.2)); c.drawString(txt,x,y,ff,fill(cc))
t('ODD ADDRESS',720,150,FB,col(255,206,72)); t('Homes in places nobody should live',800,46,FX,WHITE)
c.save(); c.translate(975,905); c.scale(200,200); host(c,0,0,1,dict(hip=.54,hl=(-.40,.40),hr=(.14,-.42),bend=-1,eye='open',mouth='grin'),1.0); c.restore(); s.makeImageSnapshot().save('banner.jpg',skia.kJPEG) if 0 else s.makeImageSnapshot().save('banner.png')
