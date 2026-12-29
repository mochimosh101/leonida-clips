"""'Price tags', the long version: whoever can pay your price owns you, and the Collector only takes two of a thing. Rainy lantern night."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from world import *
waxm=mat('waxm',(.86,.70,.42),.32,coat=.5); blankm=mat('blankm',(.50,.55,.60),.35,emit=.12); stamp=mat('stamp',(.55,.01,.01),.5); keysw=mat('keysw',(.85,.83,.78),.25,coat=.5); lacq=mat('lacq',(.008,.007,.01),.08,coat=1); goldw=mat('goldw',(.95,.55,.10),.3,.8,emit=.6)
HOLD=dict(shL=[(1,(-44,0,8))],elL=[(1,(-40,0,0))],shR=[(1,(-44,0,-8))],elR=[(1,(-40,0,0))])
SAD=dict(brow=[(1,.15)],tilt=[(1,14)]); MAD=dict(brow=[(1,.0)],tilt=[(1,-13)],blink=[(1,.2)])
T3=lambda e:(D(90),0,0)
def tag2(C,txt,wipe=None,z=None,y=-.70,s=None):
    """A price tag with a second line nobody has seen, under the dirt. wipe: frames over which it comes clean (0 = clean already)"""
    z=z or (1.12 if C.kind=='pip' else .95); s=s or (.86 if C.kind=='pip' else 1); p=C.J['torso']; e=empty('tag2',(0,y,z),p); e.scale=(s,)*3; box((1.66,.07,1.12),cream,(0,0,-.1),e,.05,2); tube([(-.36,.02,.4),(0,.05,.95),(.36,.02,.4)],.025,leather,e); ball(.06,gold,(0,-.03,.36),e)
    text(txt,ink,.44 if len(txt)<6 else .44*5.6/len(txt),e,(0,-.045,.10),(D(90),0,0),.008,.002); text('ONE OF ONE',ink,.225,e,(0,-.045,-.34),(D(90),0,0),.008,.002); sm=empty('sm',(0,-.06,-.40),e)
    for i in range(24): r_=random.Random(i+5); b=ball(r_.uniform(.09,.13),smud,(-.62+1.24*i/23,0,r_.uniform(-.07,.09)),sm,(1.4,.15,1),10); (hideon(b,[(1,False),(int(wipe[0]+(wipe[1]-wipe[0])*i/23),True)]) if wipe else (hideon(b,[(1,True)]) if wipe==0 else None))
    return e
def soldmark(C,f,z=1.0,y=-.86,s=1.25):
    """The red SOLD stamp slams on"""
    x=empty('sold',(0,y,z),C.J['torso']); box((1.5,.05,.56),stamp,(0,0,0),x,.04,1); text('SOLD',white2,.48,x,(0,-.035,-.01),(D(90),0,0),.008,.002); x.rotation_euler=(0,D(-13),0)
    for q,v in((max(1,f-2),3.2),(f,.9),(f+3,1)): key(x,'scale',(v*s,)*3,q)
    for q,h in(((1,True),(f-2,False)) if f>3 else ((1,False),)): [ (setattr(c,'hide_render',h),c.keyframe_insert('hide_render',frame=q)) for c in x.children]
    return x
EY=dict(barry=(.34,-.76,.84,(1.02,.42,1.42)),pip=(.3,-.74,.72,(.95,.4,1.38)),noob=(.23,-.665,.78,(.62,.3,.98)))
def blank(C,ks):
    """Eyes go out (1) and come back (0)"""
    a,y,z,sc=EY.get(C.kind,EY['noob'])
    for s in(-1,1):
        o=ball(.17,blankm,(s*a,y,z),C.J['head'],(1,1,1),14)
        for f,v in ks: key(o,'scale',tuple(max(.001,q*v) for q in sc),f)
def waxen(C):
    for o in C.J['root'].children_recursive:
        if o.type=='MESH' and o.data.materials and o.data.materials[0] not in(black,white,mouthm,cream,ink,leather,gold,smud): remat(o,waxm)
    r_=random.Random(3); [ball(r_.uniform(.06,.11),waxm,(r_.uniform(-.9,.9),-.56,r_.uniform(-.1,.7)),C.J['torso'],(1,.6,r_.uniform(2,4)),10) for _ in range(9)]; return C
def daystreet(n,at=(0,4),back=False,mid="BARRY'S",walk_=True,deep=True):
    F=street(n,0,deep,at,back,False,0,mid,False,False); world(at=(0,4),snow=False,keep=(30,-19 if not back else -30,24))
    clean(F); S.view_settings.exposure=.05
    if walk_: walkers(n)
    return F
def clean(F,wet_=False):
    cw=bpy.data.materials['cobsnow']
    for o in list(S.objects):
        if o.type!='MESH' or not o.material_slots: continue
        m=o.material_slots[0].material
        if m==cw: remat(o,wet() if wet_ else COB[0])
        elif m==snowm: bpy.data.objects.remove(o)
        elif m and m.name.startswith('roofsnow'): remat(o,slate if wet_ else roof)
def nightstreet(n,at=(0,4),back=False,**k):
    F=rainstreet(n,at,back=back,**k); world(at=(0,4),snow=False,keep=(30,-19 if not back else -30,24)); return F
def rim(x,y,z=5,cool=1,warm=1): light('AREA',(x-4.2,y-4,z+2.2),(x,y,z-.6),260*cool,(.32,.55,1),1.8); light('AREA',(x+3.6,y+4,z+3),(x,y,z-.4),800*warm,(1,.47,.15),1.5); light('AREA',(x+2.6,y-5,z),(x,y,z-.5),55*warm,(1,.72,.48),1.2)
def bar(n,x=0,y=0,yaw=0,hat_=True,**T):
    B=make_barry(); B.watch.scale=(.001,)*3; B.hat.scale=(.001,)*3 if not hat_ else B.hat.scale; act(B,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return B
def bartag(B,wipe=None):
    B.tag=tag(B.J['torso'],'1 OF 1',(0,-.76,.95),1.0,smudge=wipe!=0)
    if wipe:
        for i,c in enumerate(B.tag[1].children): hideon(c,[(1,False),(int(wipe[0]+(wipe[1]-wipe[0])*i/19),True)])
    return B
def pp(n,x=0,y=0,yaw=0,**T):
    C=make_pip()
    if T.get('hpL',[(1,(0,0,0))])[0][1][0]<-60: q=[o for o in C.J['torso'].children if o.type=='MESH' and o.material_slots[0].material==pink][-1]; q.scale=(1.06,1.42,1.0); q.location.z+=.30; q.location.y-=.28
    act(C,n,**A(REST,dict(loc=[(1,(x,y,0))],root=[(1,(0,0,yaw))]),T)); return C
def guy(kind,n,x=0,y=0,yaw=0,tag_=True,wipe=None,**T):
    m,p=dict(mayor=(('mayor',mayorc,mayorc,suit,pskin),'1,000,000'),teacher=(('teach',tweed,tweed,navy,skin),'900'),baker=(('baker',nB,white2,navy,pskin),'310'),kev=(('kev',nB,nB,navy,nY),'120'),tom=(('tom',mat('t2',(.05,.35,.33),.6),mat('t2',(.05,.35,.33),.6),tweed,skin),'88'),zed=(('zed',mat('t4',(.25,.1,.4),.6),mat('t4',(.25,.1,.4),.6),navy,mat('sk2',(.36,.19,.10),.45)),'560'))[kind]
    C=man(*m,x,y,yaw,1.05 if kind=='mayor' else 1,None,wear=kind if kind in('mayor','teacher','baker') else None); act(C,n,**A(REST,T)); 
    if tag_: tag2(C,p,wipe)
    return C
def sand(p,loc,s=1): return sandwich(p,loc,s)
# ------------------------------------------------------------ the town, by day
def s1(n,L):
    k=int(n*.42); j=int(n*.68); F=daystreet(n,(0,2)); cs=[guy(q,n,x,y,yw,head=[(1,(0,0,h)),(k,(0,0,-h))],mouth=[(1,.5)]) for q,x,y,yw,h in(('kev',-3.4,3.0,16,14),('tom',-1.1,1.6,4,-10),('zed',1.4,2.4,-8,12),('mayor',3.9,3.4,-18,-10),('teacher',5.9,5.4,-20,8),('baker',-5.7,5.2,20,8))]
    soldmark(cs[1],j,1.0); blank(cs[1],[(1,0),(j+3,0),(j+5,1)])
    vw(n,((-1.5,-8.4,2.7),(-.9,2.4,3.5)),((.9,-5.0,2.8),(-.1,2.4,3.4)),22,2.2,end=k,roll=(-4,2),push=0); vw(n,((-.3,-6.0,4.0),(-1.05,1.6,3.6)),((-.6,-2.9,4.1),(-1.1,1.6,3.95)),38,1.6,start=k+1,roll=(3,-3),sh=(j,.10))
def s2(n,L):
    k=int(n*.5); F=daystreet(n,(0,0)); m=guy('mayor',n,0,0,0,shR=[(1,(6,0,8)),(8,(-150,0,26)),(16,(-140,0,18)),(24,(-150,0,30))],head=[(1,(-8,0,-10)),(20,(-10,0,8))],mouth=[(1,.6)]); t=guy('teacher',n,14,0,8,shR=[(1,(-60,0,0)),(k+8,(-116,0,10)),(k+14,(-100,0,0)),(k+20,(-116,0,10))],elR=[(1,(-50,0,0))],head=[(1,(0,0,16)),(k+12,(6,0,-6))],mouth=[(1,.5),(k+10,1),(k+20,.4)])
    vw(n,((-1.6,-7.4,1.9),(0,0,4.0)),((-1.0,-5.8,2.1),(0,0,4.1)),36,1.8,end=k,roll=(4,1)); vw(n,((15.8,-6.4,3.6),(14.1,0,3.9)),((15.2,-5.2,3.6),(14.1,0,3.8)),38,1.6,start=k+1,roll=(-3,0))
def s3(n,L):
    a,b=L['ta4']; k=a+int((b-a)*.45); F=daystreet(n,(0,0)); B=bartag(bar(n,0,0,0,head=[(1,(24,0,0)),(k,(24,0,0)),(k+8,(0,0,0))],blink=[(1,.05),(k+8,.05),(k+11,-.15),(k+15,.05)],brow=[(1,.10)],tilt=[(1,10)],shL=[(1,(-46,0,34))],elL=[(1,(-84,0,0))]))
    vw(n,((-.5,-4.2,3.2),(0,-.7,3.0)),((-.25,-3.2,3.1),(.1,-.7,2.95)),46,1.3,end=k); vw(n,((-.9,-6.6,4.1),(0,0,4.3)),((-.5,-5.4,4.2),(0,0,4.4)),44,1.4,start=k+1,roll=(-2,1))
def s4(n,L):
    k=int(n*.52); F=daystreet(n,(0,2)); stall(0,2.4); B=bar(n,0,4.5,0,head=[(1,(0,0,-24)),(14,(0,0,-24)),(24,(0,0,20)),(k,(10,0,0)),(k+10,(16,0,6))],shL=[(1,(-44,0,8))],elL=[(1,(-40,0,0))],shR=[(1,(-44,0,-8)),(k,(-60,0,-8)),(k+8,(-104,0,-4)),(k+12,(-72,0,-4)),(k+18,(-100,0,-4)),(k+22,(-72,0,-4))],elR=[(1,(-40,0,0)),(k,(-24,0,0))],brow=[(1,.03),(k,.1)],tilt=[(1,-5),(k,10)],mouth=[(1,.3)]); loaf(B.J['hdR']).scale=(.9,)*3
    vw(n,((-3.2,-7.8,3.2),(0,3.4,3.7)),((-1.0,-5.6,3.6),(0,4,3.9)),34,2.2,roll=(-3,1),end=k); vw(n,((2.2,-1.8,3.6),(-.1,4.2,4.0)),((1.6,-.9,3.6),(-.1,4.2,4.1)),36,1.6,start=k+1,roll=(4,0),sh=(k+13,.08))
def s5(n,L):
    a,b=L['tp1']; F=daystreet(n,(0,0)); stall(0,2.4); bar(n,0,4.5,0,**A(HOLD,head=[(1,(10,0,0)),(12,(18,0,0))],brow=[(1,.1)])); P=pp(n,0,-.6,0,loc=[(1,(-3.4,-1.2,0)),(10,(0,-.7,0)),(n,(0,-.7,0))],root=[(1,(0,0,70)),(8,(0,0,60)),(13,(0,0,6))],shL=[(1,(-20,0,0)),(a-3,(-20,0,0)),(a+4,(-70,0,34))],elL=[(1,(-20,0,0)),(a+4,(-70,0,0))],shR=[(1,(-20,0,0)),(b-12,(-20,0,0)),(b-6,(-160,0,24))],head=[(1,(0,0,0)),(a,(-10,-8,0)),(b,(-12,8,0))],mouth=[(1,.5)]+tk(L,'tp1')); tag2(P,'40'); walk(P,1,9,40,.8,4); SHARP.update(range(1,16))
    vw(n,((-1.4,-7.6,2.8),(-.3,0,2.9)),((-.2,-5.8,2.5),(0,-.6,2.6)),36,1.8,roll=(-3,1),end=a-1); vw(n,((1.9,-5.4,2.0),(.1,-.7,2.4)),((1.5,-4.5,2.2),(.1,-.7,2.5)),40,1.5,start=a,roll=(2,-1))
def bench(x=0,y=1):
    e=empty('bench',(x,y,0)); box((5.6,1.4,.25),wood,(0,0,1.25),e,.05,2); [box((.3,1.2,1.2),wood,(q,0,.6),e,.04,1) for q in(-2.4,2.4)]; box((5.6,.2,.8),wood,(0,.7,2.3),e,.05,2)
SITB=dict(hpL=[(1,(-86,-4,0))],hpR=[(1,(-86,4,0))],knL=[(1,(84,0,0))],knR=[(1,(84,0,0))])
def pair(n,bT={},pT={},px=1.5):
    F=daystreet(n,(0,0)); bench(); B=bartag(bar(n,-1.3,0,4,**A(SITB,dict(loc=[(1,(-1.3,.7,-.62))]),bT))); P=pp(n,px,.4,-6,**A(SITB,dict(loc=[(1,(px,.3,.14))]),pT)); tag2(P,'40'); return B,P
def s6(n,L):
    a,b=L['tp2']; r_=int(a*.62); B,P=pair(n,dict(head=[(1,(6,0,24)),(a,(12,0,30))],shR=[(1,(-20,0,0)),(a+4,(-20,0,0)),(a+16,(-72,0,-10))],elR=[(1,(-30,0,0))],**SAD),dict(shL=[(1,(-74,0,20)),(r_,(-74,0,20)),(r_+4,(-66,0,-22)),(a-4,(-66,0,-22)),(a+6,(-84,0,-30))],elL=[(1,(-46,0,0)),(r_+4,(-20,0,0))],shR=[(1,(-74,0,-20)),(r_,(-74,0,-20)),(r_+4,(-62,0,16))],elR=[(1,(-46,0,0)),(r_+4,(-40,0,0))],head=[(1,(20,0,0)),(a-6,(20,0,0)),(a+2,(-10,0,-34))],mouth=[(1,.3)]+tk(L,'tp2')))
    sand(P.J['hdL'],(0,-.45,-.55),1.15); sand(P.J['hdR'],(0,-.4,-.45),.5); vw(n,((.7,-6.6,3.2),(.1,0,3.1)),((.3,-6.2,3.1),(.1,0,3.0)),26,1.7,roll=(-2,1),end=a-2); vw(n,((1.4,-7.0,3.2),(.2,0,3.1)),((1.3,-6.2,3.1),(.2,0,3.1)),27,1.4,start=a-1,roll=(3,0))
def s7(n,L):
    a,b=L['tb1']; B,P=pair(n,dict(head=[(1,(20,0,24)),(a-6,(20,0,24)),(a+2,(6,0,20)),(n,(4,0,-16))],shR=[(1,(6,0,8)),(a-12,(6,0,8)),(a-3,(-62,0,-36)),(n,(-58,0,-34))],elR=[(1,(-20,0,0)),(a-3,(-78,0,0))],mouth=[(1,.2)]+tk(L,'tb1'),**SAD),dict(root=[(1,(0,0,-34))],shL=[(1,(-86,0,-20))]+[(5+5*i,(-92 if i%2 else -82,0,-32+14*(i%2))) for i in range(max(1,(a-12)//5))]+[(a+2,(-40,0,0))],elL=[(1,(-16,0,0))],head=[(1,(4,0,-10)),(a,(-20,0,-12))],mouth=[(1,.4)]),.75)
    vw(n,((.5,-5.4,3.2),(-.9,-.3,3.3)),((.1,-4.5,3.2),(-1.0,-.3,3.2)),32,1.4,end=a-6); vw(n,((1.0,-5.6,3.6),(-.8,0,3.2)),((.6,-4.8,3.6),(-.9,0,3.35)),40,1.4,start=a-5,roll=(-3,0))
# ------------------------------------------------------------ the Collector
def s8(n,L):
    k=int(n*.40); F=nightstreet(n,(0,2)); C=collector(n,0,2,4,loc=[(1,(0,8,0)),(n,(0,1.2,0))],head=[(1,(10,0,3))],mouth=[(1,.2)],blink=[(1,.8)],shR=[(1,(-20,0,10))]); walk(C,1,n,22,.34,2); cane(C.J['hdR']).rotation_euler=(D(196),0,0); rim(0,2.5,5.2,1.1,1.4)
    vw(n,((3.4,-5.0,5.4),(1.0,7.2,6.8)),((2.4,-5.6,4.4),(.4,7.0,6.4)),30,2.8,end=k,roll=(-4,-1)); vw(n,((1.1,-12.0,.7),(0,2,4.0)),((.6,-9.0,.8),(0,1.6,4.5)),32,3.4,start=k+1,roll=(5,2))
def s9(n,L):
    a,b=L['tc1']; F=nightstreet(n,(0,1)); C=collector(n,0,0,6,head=[(1,(14,0,24)),(a-8,(14,0,24)),(a,(8,0,-4))],mouth=[(1,.2)]+[(f,v*.7) for f,v in tk(L,'tc1')],blink=[(1,.55),(a-6,.55),(a,1)],shL=[(1,(-20,0,-10)),(a-4,(-20,0,-10)),(a+4,(-120,0,-20))],elL=[(1,(-30,0,0)),(a+4,(-50,0,0))]); beads(C.J['head'],24); rim(0,0,6.4)
    vw(n,((-3.4,-6.6,3.0),(0,0,6.0)),((-2.4,-6.0,3.2),(0,0,6.1)),36,1.8,end=a-3,roll=(-4,0)); vw(n,((1.0,-5.4,5.9),(0,0,6.5)),((.7,-4.2,6.1),(0,0,6.6)),40,1.5,start=a-2,roll=(3,-2))
def s10(n,L):
    c1,c2=int(n*.30),int(n*.55); F=nightstreet(n,(0,0)); cuts=[]
    for i,(q,f0,f1) in enumerate((('mayor',1,c1),('teacher',c1+1,c2),('baker',c2+1,n))):
        x=(i-1)*12; h=f0+int((f1-f0)*(.72 if i<2 else .36)); C=guy(q,n,x,2,[-6,8,0][i],head=[(1,(-6,0,0)),(h,(-14,0,0)),(h+6,(10,0,0))],mouth=[(1,1.0),(h,1.6),(h+5,.12)],shL=[(1,(-30,0,-14)),(h+4,(6,0,-8))],shR=[(1,(-30,0,14)),(h+4,(6,0,8))] if q!='baker' else [(1,(-70,0,20))],elR=[(1,(-14,0,0))]); beads(C.J['head'],14,i); soldmark(C,h); blank(C,[(1,0),(h+2,0),(h+4,1)]); rim(x,2,4.4,.8,.8)
        OX=.35
        if q=='baker': box((2.3,.09,1.5),card,(OX,-.52,-.7),C.J['hdR'],.03,1); [box((2.3 if q else .09,.26,.09 if q else 1.5),card,(OX if q else OX+e*1.12,-.62,-.7+(e*.72 if q else 0)),C.J['hdR'],.02,1) for q in(0,1) for e in(-1,1)]; [ball(.33,bread,(OX-.6+.6*j,-.82,-.7+.12*(-1)**j),C.J['hdR'],(1.1,.9,1.1),12) for j in range(3)]
        x+=1.0*(q=='baker'); vw(n,((x+1.0,-6.6,3.0),(x,2,4.0)),((x+.5,-3.6,3.3),(x,2,4.1)),28 if q=='baker' else 36,1.6,start=f0,end=f1,roll=((-4,4,-3)[i],0),sh=(h,.14))
def s11(n,L):
    F=nightstreet(n,(0,2),back=True); W=collector(n,0,0,90,loc=[(1,(-1,1.0,0)),(n,(5.0,1.0,0))],blink=[(1,.8)],mouth=[(1,.3)]); walk(W,1,n,20,.34,2); cane(W.J['hdR']).rotation_euler=(D(196),0,0)
    for i,q in enumerate(('mayor','teacher','baker','kev','tom','zed')):
        x=-4.6-i*2.6; C=guy(q,n,0,0,90,head=[(1,(14,0,0))],shL=[(1,(2,0,-4))],shR=[(1,(2,0,4))]); walk(C,1,n,20,.34,3); go(C,1,n,(x,1.0,0),(x+6.0,1.0,0)); blank(C,[(1,1)]); soldmark(C,1)
    light('AREA',(-6,-9,8),(-5,1,3),700,(.32,.55,1),4); light('AREA',(-8,7,8),(-6,1,3),900,(1,.47,.15),4); light('AREA',(6,-9,5),(-2,1,4),700,(1,.68,.42),3)
    vw(n,((3.4,-9.6,3.0),(-3.6,1,3.9)),((9.6,-8.4,2.6),(1.4,1,4.0)),24,3.6,roll=(-4,2),push=0)
def s12(n,L):
    a,b=L['tc2']; F=nightstreet(n,(0,0)); P=pp(n,-.9,-.4,40,head=[(1,(-26,0,14))],mouth=[(1,.7)],**A(SAD,dict(shL=[(1,(-40,0,20))],shR=[(1,(-40,0,-20))],elL=[(1,(-80,0,0))],elR=[(1,(-80,0,0))]))); tag2(P,'40'); beads(P.J['head'],12)
    C=collector(n,1.7,.9,-46,torso=[(1,(0,0,0)),(a-14,(0,0,0)),(a-2,(40,0,0))],head=[(1,(20,0,0)),(a-2,(-4,0,0))],mouth=[(1,.2)]+tk(L,'tc2'),blink=[(1,.8)],shR=[(1,(-20,0,8)),(a-6,(-20,0,8)),(a+4,(-66,0,30))]); beads(C.J['head'],14); rim(.4,0,3.6)
    vw(n,((-4.6,-5.0,1.5),(.3,.2,3.6)),((-3.4,-4.4,1.7),(.2,.2,3.4)),32,2.2,roll=(4,-2),end=a-3); vw(n,((-1.7,-4.6,2.2),(.6,.1,3.9)),((-1.3,-4.0,2.2),(.6,.1,3.8)),32,1.8,start=a-2,roll=(-5,0))
def s13(n,L):
    k=int(n*.5); F=nightstreet(n,(0,0)); B=bartag(bar(n,0,0,6,loc=[(1,(0,0,-1.45))],hpL=[(1,(-8,0,0))],hpR=[(1,(-8,0,0))],knL=[(1,(92,0,0))],knR=[(1,(92,0,0))],torso=[(1,(26,0,0))],head=[(1,(18,0,0)),(k,(18,0,0)),(k+8,(-16,0,0))],shL=[(1,(-60,0,-10)),(6,(-74,0,10)),(12,(-60,0,-10)),(18,(-74,0,10))],shR=[(1,(-74,0,-10)),(6,(-60,0,10)),(12,(-74,0,-10)),(18,(-60,0,10))],mouth=[(1,.4),(k+8,.9)],**SAD)); beads(B.J['head'],24); r_=random.Random(2)
    for i in range(39): lathe([(1e-4,0),(.15,0),(.16,.03),(1e-4,.045)],goldw,(r_.gauss(0,.8),-2.2+r_.gauss(0,.45),.01+.02*(i%3)),seg=14,rot=(D(r_.uniform(-6,6)),D(r_.uniform(-6,6)),0))
    e=empty('till',(2.0,-1.9,.62)); e.rotation_euler=(D(8),D(104),D(24)); box((1.7,1.5,1.0),brass,(0,0,0),e,.08,2); box((1.5,.12,.7),black,(0,-.74,.05),e,.02,1); box((1.45,1.3,.34),leather,(0,-1.0,-.62),e,.03,1); [ball(.07,cream,(-.5+.33*i,-.2,.52),e,(1,1,.6),10) for i in range(4)]
    rim(0,0,3.4,1.2,1.2); light('AREA',(-1.8,-5.5,1.6),(0,-.6,2.6),230,(1,.66,.32),1.6); vw(n,((1.7,-9.2,3.6),(.4,-1.2,1.7)),((1.2,-8.0,3.4),(.4,-1.2,1.8)),33,2.4,end=k,roll=(-4,0)); vw(n,((-.8,-8.6,2.6),(.35,-1.0,2.1)),((-.5,-7.4,2.6),(.3,-1.0,2.2)),35,2.2,start=k+1,roll=(3,0))
def s14(n,L):
    a,b=L['tp3']; h=b+6; F=nightstreet(n,(0,0)); P=pp(n,0,0,0,head=[(1,(-8,0,6)),(b-14,(-10,-6,0)),(h+4,(12,0,0))],mouth=[(1,.4)]+tk(L,'tp3',7)+[(h+2,.1)],blink=[(1,1),(b-10,1),(b-7,.1),(b-3,1)],**A(SAD,dict(shL=[(1,(-50,0,26))],shR=[(1,(-50,0,-26))],elL=[(1,(-80,0,0))],elR=[(1,(-80,0,0))]))); tag2(P,'40'); beads(P.J['head'],26); blank(P,[(1,0),(h,0),(h+3,1)]); soldmark(P,h,1.0); rim(0,0,3.0,.8,.8)
    vw(n,((.6,-4.8,2.5),(0,0,3.0)),((.2,-3.1,2.8),(0,0,3.1)),42,1.5,roll=(-3,2),sh=(h,.10))
def s15(n,L):
    k=int(n*.55); F=nightstreet(n,(0,4),deep=True); f=F[2]; [key(f.h,'rotation_euler',(0,0,D(v)),q) for q,v in((1,0),(5,100),(n,92))]; B=bartag(bar(n,0,8,0,root=[(1,(0,0,8)),(k,(0,0,8)),(k+1,(0,0,90))],mouth=[(1,1)],brow=[(1,.02)],tilt=[(1,-10)])); sprint(B,1,k,(0,9.6,.0),(1.0,.6,0),50,.6); sprint(B,k+1,n,(-3,1,0),(-3+.36*(n-k),1,0),54,.62); rim(0,3,4,1.2,1); light('AREA',(6,-8,6),(1.5,1,3.5),500,(1,.6,.3),3)
    vw(n,((-2.6,-5.4,1.5),(0,7,4.2)),((-1.6,-6.6,1.4),(.4,5,4.0)),28,3,end=k,roll=(-4,2)); q=lambda g:-3+.36*(g-k); vw(n,((q(k)+6.4,-7.4,2.2),(q(k)+.6,1,3.6)),((q(n)+5.6,-7.0,2.2),(q(n)+.6,1,3.7)),28,3.4,start=k+1,roll=(3,-1),push=0)
# ------------------------------------------------------------ the house of two
def hall(n,off=None,at=(0,0),lid=None):
    S.view_settings.exposure=-.55; night([(1,1),(n,1)],at); box((70,70,.2),lacq,(0,10,-.1),None,0); [box((70,.03,.02),gold,(0,y,.005),None,0) for y in range(-12,40,3)]; [box((.03,70,.02),gold,(x,10,.005),None,0) for x in range(-24,25,3)]
    box((70,.4,40),velvet,(0,36,10),None,0); [box((.4,70,40),velvet,(s*17,8,10),None,0) for s in(-1,1)]; box((70,70,.4),lid or lacq,(0,10,16),None,0); ls=[]; box((70,.4,40),velvet,(0,-24,10),None,0)
    for s in(-1,1):
        for y in range(-10,34,7): lathe([(.9,0),(.9,.5),(.55,.7),(.5,14.6),(.9,15),(.9,16)],white2,(s*7.4,y,0),seg=24); lantern((s*5.9,y+.4,7.6),1,0); ls.append((light('POINT',(s*5.6,y-.4,7.0),(0,0,0),0,(1,.46,.14),.4),300))
        lathe([(3.0,.0),(3.2,.16),(3.0,.3)],gold,(s*3.5,35.6,9.5),seg=60,rot=(D(90),0,0)); bigmoon((s*3.5,36.4,9.5),2.9,.9,False)
        for k in range(5): C=make_shape(s*12.5,-4+k*8,-s*90)
    ls+=[(light('AREA',(at[0]-6,at[1]-6,8),(at[0],at[1],3),0,(.32,.55,1),2.5),420),(light('AREA',(at[0]+6,at[1]+5,9),(at[0],at[1],3.5),0,(1,.48,.16),2.5),520),(light('AREA',(at[0]+4,at[1]-7,5),(at[0],at[1],3.5),0,(1,.7,.45),2),150)]
    for l,e in ls: le(l,[(1,e)]+([(off,e),(off+3,e*.03)] if off else []))
    if off:
        b=paper.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; [(setattr(b,'default_value',v),b.keyframe_insert('default_value',frame=f)) for f,v in((1,1.9),(off,1.9),(off+3,.02))]
def make_shape(x,y,yaw):
    """A pair of the same thing on a plinth"""
    for d in(-1.6,1.6): box((2.2,2.2,1.6),lacq,(x,y+d,.8),None,.06,2); lathe([(.5,1.6),(.3,1.8),(.75,2.6),(.9,3.3),(.5,4.0),(.35,4.4),(.5,4.7)],[gold,blueE,red,mat('jade',(.04,.35,.18),.2,coat=1)][int(abs(y))%4],(x,y+d,0),seg=32)
def piano(x,y,yaw):
    light('AREA',(x,y-3,8.5),(x,y,3),420,(1,.72,.42),2.5)
    e=empty('piano',(x,y,0)); e.rotation_euler=(0,0,D(yaw)); box((5,3.6,.7),lacq,(0,0,2.9),e,.12,3); [lathe([(.22,0),(.16,2.6)],lacq,(a,b_,0),e,seg=14) for a,b_ in((-2,-1.3),(2,-1.3),(0,1.4))]; box((5,3.4,.12),lacq,(-.9,.5,4.9),e,.04,2,rot=(D(0),D(-38),0)); box((4.3,.8,.14),keysw,(0,-1.9,3.05),e,.02,1); [box((.16,.5,.12),black,(-1.95+i*.3,-1.76,3.16),e,.02,1) for i in range(14) if i%7 not in(2,6)]; return e
def s16(n,L):
    c0,c1,c2=int(n*.42),int(n*.61),int(n*.78); hall(n,at=(0,4),lid=velvet); [piano(s*3.6,4,s*-14) for s in(-1,1)]; [guy('mayor',n,s*1.7,18,s*-8,head=[(1,(4,0,0))]) for s in(-1,1)]; ms=[o for o in S.objects if o.name.startswith('mayor')]
    B=bar(n,0,-7,180,head=[(1,(-6,0,-20)),(c1,(-6,0,20))]); walk(B,1,c0,26,.4,4); go(B,1,c0,(0,-3.5,0),(0,.5,0)); gone(B,c0,n); light('AREA',(0,-3,9),(0,3.4,3),700,(1,.74,.45),3)
    light('AREA',(0,12,8),(0,18,4),420,(.6,.75,1),3); vw(n,((0,-15.0,3.4),(0,6,4.6)),((0,-11.4,3.2),(0,6,4.5)),24,5,end=c0,foc=11); vw(n,((-.5,-5.6,10.4),(0,3.2,2.6)),((.5,-5.0,9.8),(0,3.2,2.6)),17.5,6,start=c0+1,end=c1); vw(n,((-1.0,8.0,6.2),(0,36,8.9)),((.6,9.0,6.4),(0,36,8.9)),24,6,start=c1+1,end=c2); vw(n,((0,8.0,3.4),(0,18,4.3)),((0,9.6,3.7),(0,18,4.3)),25,2.4,start=c2+1)
def s17(n,L):
    k=int(n*.45); hall(n,at=(0,0)); A_=guy('teacher',n,-1.6,0,10,head=[(1,(8,0,0))]); blank(A_,[(1,1)]); W=waxen(guy('teacher',n,1.6,0,-10,head=[(1,(8,0,0))]))
    e=empty('vat',(1.6,0,0)); lathe([(1.5,0),(1.9,.3),(2.1,2.0),(2.25,2.05),(2.25,2.2),(1.95,2.2),(1.8,.5),(1e-4,.4)],brass,(1.6,0,0),seg=40); lathe([(1e-4,1.7),(1.9,1.7)],waxm,(1.6,0,0),seg=32); [key(W.J['root'],'location',(1.6,0,z),f) for f,z in((1,-2.6),(k,.3),(n,1.0))]
    C=collector(n,0,4.6,0,s=1.25,head=[(1,(16,0,-20)),(k,(16,0,-20)),(k+10,(16,0,20))],blink=[(1,.8)],mouth=[(1,.35)],shL=[(1,(-30,0,-40))],shR=[(1,(-30,0,40))])
    vw(n,((-2.4,-8.4,3.2),(-.1,0,3.9)),((-1.2,-7.8,3.2),(0,0,4.0)),25,2.4,end=k,roll=(-3,1)); vw(n,((2.6,-5.4,4.8),(1.2,0,4.6)),((1.6,-4.8,5.0),(1.0,0,4.9)),34,1.8,start=k+1,roll=(3,-1))
def two(n,L,at=(0,0),**k):
    """Pip on the left, the copy on the right"""
    P=pp(n,-1.55,0,10,**k.get('P',{})); Q=pp(n,1.55,0,-10,**k.get('Q',{})); tag2(P,'40'); tag2(Q,'40'); return P,Q
def s18(n,L):
    a,b=L['tp4'];c,d=L['tq1']; hall(n); two(n,L,P=A(SAD,dict(mouth=[(1,.4)]+tk(L,'tp4',2),head=[(1,(-6,0,0))],shL=[(1,(-20,0,-10)),(a,(-20,0,-10)),(a+5,(-86,0,-20))],shR=[(1,(-20,0,10)),(a,(-20,0,10)),(a+5,(-86,0,20))])),Q=A(SAD,dict(mouth=[(1,.4)]+tk(L,'tq1',2),head=[(1,(-6,0,0))],shL=[(1,(-20,0,-10)),(c,(-20,0,-10)),(c+5,(-86,0,-20))],shR=[(1,(-20,0,10)),(c,(-20,0,10)),(c+5,(-86,0,20))]))); B=bar(n,-3.3,-5.6,170); gone(B,a-2,n)
    vw(n,((1.6,-14.6,4.6),(-.3,0,3.7)),((1.2,-12.4,4.4),(-.2,0,3.5)),30,4,end=a-3,foc=11); vw(n,((-1.9,-4.4,2.6),(-1.5,0,2.9)),((-1.8,-3.7,2.7),(-1.5,0,2.95)),38,1.5,start=a-2,end=c-2,roll=(-3,0)); vw(n,((1.9,-4.4,2.6),(1.5,0,2.9)),((1.8,-3.7,2.7),(1.5,0,2.95)),38,1.5,start=c-1,roll=(3,0))
def s19(n,L):
    a,b=L['ta20']; hall(n,at=(0,-4)); B=bartag(bar(n,0,-4,180,head=[(1,(0,0,26)),(16,(0,0,26)),(24,(0,0,-26)),(a-10,(0,0,-26)),(a,(10,0,0))],blink=[(1,.05),(a,.3)],shR=[(1,(6,0,8)),(a-4,(6,0,8)),(a+8,(-46,0,10))],elR=[(1,(-20,0,0)),(a+8,(-26,0,0))],mouth=[(1,.4)],**SAD)); light('AREA',(2.5,1.5,5.5),(0,-4,4.4),160,(1,.7,.45),1.5); s_=sand(B.J['hdR'],(0,-.4,-.5),1.4); hideon(s_,[(1,True),(a-2,False)])
    [pp(n,q*1.55,1.0,q*-10) for q in(-1,1)] if 0 else None; vw(n,((.9,1.6,4.2),(0,-4,4.4)),((.5,.8,4.3),(0,-4,4.5)),38,1.6,end=a-3,roll=(-3,2)); vw(n,((-1.4,2.6,3.6),(.2,-4.6,3.5)),((-1.0,2.0,3.6),(.2,-4.6,3.5)),34,1.8,start=a-2,roll=(4,0))
CUTT=dict(shL=[(1,(-70,0,16))],shR=[(1,(-70,0,-16))],elL=[(1,(-46,0,0))],elR=[(1,(-46,0,0))])
def s20(n,L):
    a,b=L['ta21']; hall(n); Q=pp(n,0,0,0,**A(CUTT,dict(head=[(1,(-14,0,0)),(a-4,(-14,0,0)),(a+4,(22,0,0)),(b-6,(22,0,0)),(b+2,(-4,0,0))],mouth=[(1,.25)],blink=[(1,1.25)],shR=[(1,(-70,0,-10)),(a+4,(-84,0,-10)),(a+12,(-56,0,-10)),(a+18,(-72,0,6))],shL=[(1,(-54,0,16)),(a+14,(-54,0,16)),(a+20,(-58,0,-6))]))); tag2(Q,'40'); k=a+13; S1=sandwich(Q.J['hdL'],(0,-.5,-.5),1.15,False); S2=sandwich(Q.J['hdR'],(0,-.5,-.5),.8); S3=sandwich(Q.J['hdL'],(0,-.5,-.5),.8); hideon(S1,[(1,False),(k,True)]); hideon(S2,[(1,True),(k,False)]); hideon(S3,[(1,True),(k,False)])
    bl=box((.05,.5,1.5),steel,(0,-.6,-.9),Q.J['hdR'],.01,1); hideon(bl,[(1,True),(a-2,False),(k,True)]); vw(n,((1.0,-7.4,3.5),(0,-.6,2.5)),((.4,-6.0,3.4),(0,-.6,2.5)),38,1.6,roll=(3,-1))
def s21(n,L):
    a,b=L['tp5']; k=int(a*.66); hall(n); P=pp(n,0,0,0,**A(SAD,dict(head=[(1,(-14,0,0)),(k-12,(-14,0,0)),(k-4,(20,0,0)),(a-6,(20,0,0)),(a+2,(-12,0,8))],mouth=[(1,.3)]+tk(L,'tp5'),shL=[(1,(-74,0,20)),(k,(-74,0,20)),(k+4,(-66,0,-26)),(a-4,(-66,0,-26)),(a+6,(-92,0,-6))],shR=[(1,(-74,0,-20)),(k,(-74,0,-20)),(k+4,(-60,0,26))],elL=[(1,(-46,0,0)),(k+4,(-20,0,0))],elR=[(1,(-46,0,0)),(k+4,(-40,0,0))]))); tag2(P,'40'); sand(P.J['hdL'],(0,-.45,-.55),1.3); sand(P.J['hdR'],(0,-.4,-.45),.45); r_=random.Random(1)
    for i in range(12): q=ball(r_.uniform(.03,.06),bread,(0,0,-50),seg=6); fly(q,k,k+14,(0,-1.0,2.4),(r_.uniform(-.8,.8),-1.4-r_.uniform(0,.5),.1),.25); hideon(q,[(1,True),(k,False)])
    vw(n,((-1.0,-7.2,3.4),(0,-.6,2.5)),((-.6,-6.2,3.3),(0,-.6,2.5)),38,1.6,end=a-4,roll=(-3,0)); vw(n,((.7,-6.6,3.2),(0,-.6,2.6)),((.4,-5.6,3.1),(0,-.6,2.65)),38,1.4,start=a-3)
def s22(n,L):
    hall(n,at=(0,2)); B=bar(n,-.9,0,0,hat_=True,mouth=[(1,1.5)],**MAD); sprint(B,1,n,(-.9,12,0),(-.9,12-.36*n,0)); P=pp(n,1.0,0,0,mouth=[(1,1.3)],blink=[(1,1.3)]); sprint(P,1,n,(1.0,11.4,0),(1.0,11.4-.36*n,0),56,.82,14,True,.3); C=collector(n,0,20,0,mouth=[(1,1)],loc=[(1,(0,24,0)),(n,(0,24-.40*n,0))],shR=[(1,(-150,0,10))]); cane(C.J['hdR']); walk(C,1,n,34,.5,10)
    y=lambda f:12-.36*f; vw(n,((.4,y(1)-9,1.4),(0,y(1),3.6)),((-.2,y(n)-7.4,1.3),(0,y(n),3.8)),26,3,roll=(-6,5),push=0,foc=8)
# ------------------------------------------------------------ the roofs
def roofs(n,at=(0,0),moon=(1.6,70,34),rain_=True):
    roofset(n,at,moon=moon); world(at=(0,4),snow=False,keep=(24,-16,20),z=-13.2,seed=2)
    if rain_: rainfall(n,(at[0],at[1]-2),3600)
    light('AREA',(at[0]-6,-7,7),(at[0],0,4),520,(.3,.5,1),3); light('AREA',(at[0]+5,-7,5),(at[0],0,4),200,(1,.55,.25),2)
def s23(n,L):
    k=int(n*.5); q_=lambda f:-10+.27*f; roofs(n,(-4,0),(-2,70,32)); B=bar(n,-6,0,90,mouth=[(1,1.2)],head=[(1,(0,0,0)),(k-14,(0,0,-40)),(k,(0,0,0))]); sprint(B,1,n,(q_(1),0,.15),(q_(n),0,.15)); P=pp(n,0,0,90,mouth=[(1,1.2)],blink=[(1,1.3)]); sprint(P,1,n,(q_(1)+2.0,0,.15),(q_(n)+2.0,0,.15),56,.82,14,True,.3)
    C=collector(n,0,0,90,s=1.18,mouth=[(1,.8)],blink=[(1,.8)],shR=[(1,(-20,0,10)),(k-1,(-20,0,10)),(k,(-128,0,8)),(k+9,(-134,0,10)),(k+16,(-100,0,0)),(k+20,(-96,0,0))],torso=[(1,(16,0,0))]); sprint(C,1,n,(q_(1)-9,0,.15),(q_(n)-5.6,0,.15),46,.5,12,False,.5); w=cane(C.J['hdR'])
    for o_,e_,c_ in(((4.5,-6.5,8.5),620,(.45,.62,1)),((5.5,-3.5,5),420,(1,.55,.25))):
        light('AREA',o_,(-6,0,5.6),e_,c_,2.5); l_=[o for o in S.objects if o.type=='LIGHT'][-1]
        for f in range(1,n+1): key(l_,'location',(q_(f)+o_[0],o_[1],o_[2]),f)
    vw(n,((q_(1)-1,-13,2.2),(q_(1)-1.6,0,5.0)),((q_(k)-1,-12,2.2),(q_(k)-1.4,0,5.0)),28,4,end=k,roll=(-6,-2),push=0); vw(n,((q_(k)+.6,-8.4,3.2),(q_(k)-5.2,0,5.8)),((q_(n)+.4,-8.0,3.4),(q_(n)-4.6,0,6.0)),24,2.4,start=k+1,roll=(6,2),push=0)
def duel(n,hits,**k):
    B=bartag(bar(n,-2.7,0,72,torso=[(1,(8,0,0))],shR=k.get('bR'),elR=[(1,(-18,0,0))],shL=[(1,(-40,0,-24)),(8,(30,0,-34))],hpL=[(1,(-38,0,0))],hpR=[(1,(32,0,0))],knL=[(1,(34,0,0))],knR=[(1,(24,0,0))],loc=k.get('bloc',[(1,(-2.7,0,0))]),**{'mouth':[(1,1.3)],**MAD,**k.get('bx',{})})); loaf(B.J['hdR'])
    C=collector(n,3.3,0,-72,1.16,loc=k.get('cloc',[(1,(3.3,0,.1))]),torso=[(1,(10,0,0))],mouth=k.get('cm',[(1,.6)]),blink=[(1,.75)],shL=k.get('cL'),elL=[(1,(-14,0,0))],shR=[(1,(34,0,24))],head=k.get('ch',[(1,(0,0,0))]),hpL=[(1,(-36,0,0))],hpR=[(1,(32,0,0))],knL=[(1,(30,0,0))],knR=[(1,(20,0,0))]); cane(C.J['hdL'])
    for i,h in enumerate(hits): clash((.25,-.5,6.4-.5*(i%2)),h,3+i,56,3.2)
    return B,C
def s24(n,L):
    roofs(n); B=bartag(bar(n,-1,0,40,shR=[(1,(-20,0,10)),(6,(-20,0,10)),(16,(-128,0,-10))],elR=[(1,(-20,0,0))],mouth=[(1,.5)],head=[(1,(0,0,20))],**MAD)); loaf(B.J['hdR']); beads(B.J['head'],24)
    vw(n,((2.6,-6.4,2.0),(-1,0,4.6)),((2.0,-5.2,2.2),(-1,0,4.8)),32,2,roll=(-6,-2))
def s25(n,L):
    a,b=L['tc3'];c,d=L['tb3']; h=[8,20,31]; roofs(n); sw=lambda u,r_:[(1,u)]+[q for t in h for q in((t-5,u),(t,r_),(t+4,r_))]+[(h[-1]+8,r_)]
    duel(n,h,bR=sw((-150,0,10),(-74,0,-14)),cL=sw((-150,0,0),(-72,0,12)),cloc=[(1,(3.3,0,.1)),(h[-1]+2,(3.3,0,.1)),(h[-1]+8,(4.4,0,.1))],cm=[(1,.6)]+tk(L,'tc3'),ch=[(1,(0,0,0)),(a-4,(0,0,0)),(a+2,(16,0,0))],bx=dict(mouth=[(1,1.3),(a,.3)]+tk(L,'tb3',2)))
    vw(n,((.6,-16.4,1.6),(.2,0,6.3)),((.3,-14.4,1.7),(.2,0,6.2)),32,4,end=a-5,roll=(-7,-3),sh=[(t,.2) for t in h]); vw(n,((-3.6,-4.0,5.2),(3.8,0,6.2)),((-2.6,-3.8,5.2),(3.9,0,6.4)),34,1.8,start=a-4,end=c-4,roll=(4,1)); vw(n,((1.6,-5.0,4.6),(-2.5,0,4.6)),((1.0,-4.4,4.6),(-2.5,0,4.8)),36,1.6,start=c-3,roll=(-4,0))
EX=12.4      # where the roof ends
def hang(n,pT={},bT={},wipe=None):
    """Barry flat on the ridge with one arm over the edge, Pip on the end of it"""
    B=bartag(bar(n,0,0,0,**A(dict(loc=[(1,(EX-4.0,0,.62))],root=[(1,(84,0,90))],hpL=[(1,(4,0,0))],hpR=[(1,(-4,0,0))],shR=[(1,(-86,0,4))],elR=[(1,(-4,0,0))],shL=[(1,(-150,0,-30))],elL=[(1,(-30,0,0))],head=[(1,(-34,0,0))],mouth=[(1,1)]),SAD,bT)),wipe)
    P=pp(n,0,0,0,**A(dict(loc=[(1,(EX+1.0,-.55,-5.6))],root=[(1,(0,0,34))],shR=[(1,(-174,0,0))],elR=[(1,(0,0,0))],shL=[(1,(-20,0,-20))],hpL=[(1,(-8,0,0)),(20,(12,0,0)),(40,(-8,0,0)),(60,(12,0,0)),(80,(-8,0,0))],hpR=[(1,(12,0,0)),(20,(-8,0,0)),(40,(12,0,0)),(60,(-8,0,0)),(80,(12,0,0))],head=[(1,(-30,0,0))],mouth=[(1,1)]),SAD,pT)); beads(B.J['head'],22); beads(P.J['head'],18)
    for _ in range(2):
        S.frame_set(1); bpy.context.view_layer.update(); d=B.J['hdR'].matrix_world@Vector((0,0,-.62))-P.J['hdR'].matrix_world@Vector((0,0,-.55)); p=P.J['root'].location.copy()+d; [key(P.J['root'],'location',(p.x,p.y,p.z),f) for f in range(1,n+1)]
    light('AREA',(EX+5.5,-6,3.5),(EX,0,-.8),420,(1,.72,.48),2.5); light('AREA',(EX+4,3,-3),(EX+.8,0,-2.5),320,(.4,.6,1),2); P.at=p; return B,P
def s26(n,L):
    a,b=L['th2']; k=a-3; roofs(n,(EX-3,0),(9,70,30)); x=lambda f:EX-10+.3*f; m_=int(k*.8)
    P=pp(n,0,0,90,mouth=[(1,1.4)],blink=[(1,1.4)]); sprint(P,1,m_,(x(1),0,.15),(EX+.4,0,.15),56,.82,14,True,.3); [key(P.J['root'],'location',(EX+.4+.1*q,0,.15-.035*q*q),m_+q) for q in range(1,16)]; [pose(P.J,m_+q,dict(shL=(-56+16*(q%6>2),0,-20),shR=(-60+16*(q%6>2),0,24),elL=(-10,0,0),elR=(-10,0,0),hpL=(-46,0,0),hpR=(18,0,0),knL=(50,0,0),knR=(36,0,0),torso=(-6,0,0),head=(-14,0,-30))) for q in range(2,16)]; gone(P,k+1,n)
    B2=bar(n,0,0,90,mouth=[(1,1.3)]); sprint(B2,1,k,(x(1)-3,0,.15),(EX-2.6,0,.15)); gone(B2,k+1,n); B,Q=hang(n,bT=dict(mouth=[(1,1)]+tk(L,'th2'))); hideon(B.J['root'],[(1,True),(k+1,False)]); hideon(Q.J['root'],[(1,True),(k+1,False)])
    for i in range(16): r_=random.Random(i); t=box((.8,1.0,.11),mat('slateb',(.045,.06,.10),.95),(0,0,-90),None,.05,1); fly(t,m_,m_+34,(EX-.4+r_.uniform(-.8,.6),r_.uniform(-2,2),-.2),(EX+r_.uniform(1,6),r_.uniform(-4,3),-12),.3,(r_.uniform(-6,6),4,2)); hideon(t,[(1,True),(m_,False)])
    vw(n,((EX-1,-12.5,2.4),(EX-3.0,0,3.4)),((EX+1.0,-11,1.8),(EX-1,0,2.4)),28,4,end=k,roll=(-5,-2),push=0); vw(n,((EX+5.2,-5.6,-2.4),(EX+.3,0,-1.6)),((EX+4.6,-5.0,-2.8),(EX+.3,0,-1.4)),28,2.6,start=k+1,roll=(7,3))
def loom(n,**T): return collector(n,0,0,0,s=1.18,**A(dict(loc=[(1,(EX-6.6,0,.2))],root=[(1,(0,0,70))],torso=[(1,(30,0,0))],blink=[(1,.75)],mouth=[(1,.4)]),T))
def s27(n,L):
    k=int(n*.5); roofs(n,(EX-3,0),(4,70,30)); hang(n); C=loom(n,mouth=[(1,.3),(k+10,1.2),(k+16,.6),(k+22,1.2),(k+28,.6)],head=[(1,(20,0,0)),(k+8,(20,0,0)),(k+14,(-14,0,0))],shR=[(1,(-60,0,8))]); beads(C.J['head'],16)
    vw(n,((EX+4.4,-7.4,2.8),(EX-3.6,0,3.0)),((EX+3.6,-7.0,3.0),(EX-3.8,0,3.4)),28,3,end=k,roll=(-5,-1)); vw(n,((EX-1.6,-3.4,2.6),(EX-5.6,0,6.4)),((EX-2.0,-3.4,2.8),(EX-5.6,0,6.5)),32,1.8,start=k+1,roll=(4,1))
def s28(n,L):
    a,b=L['tc4']; roofs(n,(EX-5,0),(2,70,30)); C=loom(n,mouth=[(1,.3)]+tk(L,'tc4'),head=[(1,(4,0,-30)),(b-12,(8,8,-30))],shL=[(1,(-60,0,-10)),(a+14,(-60,0,-10)),(a+22,(-118,0,0))],elL=[(1,(-40,0,0))]); beads(C.J['head'],22)
    vw(n,((EX+.6,-4.6,4.2),(EX-5.0,-.2,6.4)),((EX+.0,-4.2,4.4),(EX-5.0,-.2,6.5)),36,1.5,roll=(4,-2))
glove_=mat('glove_',(.75,.75,.8),.6); coat__=mat('coat__',(.03,.035,.10),.7)
def s29(n,L):
    k=int(n*.45); h=int(n*.78); roofs(n,(EX-3,0),(4,70,30)); B,P=hang(n,bT=dict(blink=[(1,.05),(h,.05)],mouth=[(1,.8),(h+2,.12)],shL=[(1,(-120,0,-62))],elL=[(1,(-20,0,0))])); blank(B,[(1,0),(h,0),(h+3,1)]); w=empty('co'); 
    [hideon(q.J['root'],[(1,True),(k+1,False)]) for q in(B,P)]; X=Vector((EX-1,-3.0,3.0)); hand=empty('palm',X); box((1.15,1.15,.8),skin,(0,0,0),hand,.2,5); box((1.2,11,1.1),white2,(0,6.1,-.05),hand,.18,4); hand.rotation_euler=(D(-6),0,D(-66)); hideon(hand,[(1,False),(k+1,True)])
    [ (key(hand,'location',(X.x,X.y,X.z-(.16 if f==t+1 else 0)),f)) for t in(3,11) for f in(t-1,t+1,t+4)]
    for i,t in enumerate((3,11)): c=lathe([(1e-4,-.04),(.30,-.04),(.32,0),(.30,.04),(1e-4,.04)],goldw,(0,0,-60),seg=28); [(key(c,'location',(X.x-.12+.26*i,X.y-.10+.12*i,X.z+.46+.09*i+max(0,(t-f)*.34)),f),key(c,'rotation_euler',(f*.6*(f<t)+.06*i,.1*(1-i),0),f)) for f in range(1,n+1)]; hideon(c,[(1,False),(k+1,True)])
    g_=empty('drop',(X.x-.4,X.y+.2,X.z+2.5)); box((1.1,1.1,.8),glove_,(0,0,0),g_,.2,5); box((1.2,11,1.1),coat__,(0,6.1,.05),g_,.18,4); g_.rotation_euler=(D(10),0,D(66)); hideon(g_,[(1,False),(k+1,True)]); [key(g_,'location',(X.x-.4,X.y+.2,X.z+2.4+h_),f) for f,h_ in((1,0),(14,0),(k,1.2))]
    light('AREA',(X.x-3,X.y-4,X.z+3.5),tuple(X),260,(1,.74,.48),1.6); light('AREA',(X.x+4,X.y+1,X.z+3),tuple(X),260,(.45,.62,1),2)
    x=empty('st',(EX+2.8,-2.3,-.42)); x.rotation_euler=(0,D(-8),D(52)); box((1.5,.05,.56),stamp,(0,0,0),x,.04,1); text('SOLD',white2,.48,x,(0,-.035,-.01),(D(90),0,0),.008,.002); [key(x,'scale',(v,)*3,q) for q,v in((1,.001),(h-3,.001),(h-2,2.6),(h,.92),(h+3,1),(n,1))]
    vw(n,((X.x+1.2,X.y-7.4,X.z+2.6),(X.x,X.y+.3,X.z+1.1)),((X.x+.8,X.y-6.2,X.z+2.6),(X.x,X.y+.3,X.z+.8)),34,2.4,end=k,roll=(5,1)); vw(n,((EX+5.8,-4.6,-.4),(EX+.2,-.2,1.0)),((EX+5.0,-4.0,-.4),(EX+.2,-.2,1.1)),34,1.8,start=k+1,roll=(-4,0),sh=(h,.10))
def tagshot(n,x=0): pass
def s30(n,L):
    a=int(n*.42); roofs(n,(0,0),(3,70,30)); B=bartag(bar(n,0,0,0,**SAD),(a,n-4)); 
    for i in range(14): r_=random.Random(i); q=ball(r_.uniform(.02,.035),bead,(0,0,-60),B.tag[0],(1,.6,2.4),8); t0=r_.uniform(1,n*.8); [key(q,'location',(r0,-.1,.5-(f-t0)*.05 if t0<f<t0+22 else -60),f) for r0 in [r_.uniform(-.7,.7)] for f in range(1,n+1)]
    rim(0,0,3.6,.8,.7); vw(n,((.9,-6.6,3.6),(0,-.7,3.75)),((.08,-4.9,3.4),(0,-.7,3.5)),34,1.4,roll=(-3,1))
def s31(n,L):
    a,b=L['tp6']; k=int(a+(b-a)*.40); roofs(n,(0,0),(3,70,30)); P=pp(n,0,0,0,head=[(1,(-30,0,0))],mouth=[(1,.6)]+tk(L,'tp6',9),shR=[(1,(-174,0,0))],elR=[(1,(0,0,0))],blink=[(1,1.1),(k,1.4)],**SAD); beads(P.J['head'],26); B=bartag(bar(n,10,0,0,**SAD),0); rim(0,0,2.8,.8,.7); rim(10,0,3.6,.8,.7)
    j=int(k+(b-k)*.62); vw(n,((.8,-4.2,4.0),(0,0,3.0)),((.5,-3.4,4.0),(0,0,3.1)),38,1.5,end=k,roll=(4,1)); vw(n,((10.1,-4.4,3.0),(10,-.7,2.95)),((10.05,-3.3,2.95),(10,-.7,2.95)),44,1.4,start=k+1,end=j); vw(n,((.4,-3.5,3.9),(0,0,3.1)),((.3,-3.0,3.9),(0,0,3.15)),40,1.4,start=j+1,roll=(-3,0))
def s32(n,L):
    a,b=L['tb4']; roofs(n,(0,0),(2,70,34)); B=bartag(bar(n,-1.6,0,58,head=[(1,(20,0,0)),(a-16,(20,0,0)),(a-6,(-6,0,6))],mouth=[(1,.2)]+tk(L,'tb4'),blink=[(1,.1)],shR=[(1,(6,0,8)),(a,(6,0,8)),(a+8,(-84,0,-4))],elR=[(1,(-10,0,0))],brow=[(1,.02)],tilt=[(1,-10)]),0); beads(B.J['head'],24); blank(B,[(1,1),(a-14,1),(a-11,0)]); P=pp(n,-3.3,-.6,50,head=[(1,(-8,0,10))],**SAD); C=collector(n,5.0,0,-70,s=1.18,mouth=[(1,.5),(a+10,1.3)],blink=[(1,1.1),(a+10,1.7)],torso=[(1,(4,0,0)),(a+10,(-12,0,0))],shL=[(1,(-20,0,-10)),(a+12,(-60,0,-30))],shR=[(1,(-20,0,10)),(a+12,(-60,0,30))])
    vw(n,((1.0,-4.8,4.4),(-1.6,0,4.5)),((.6,-4.0,4.4),(-1.6,0,4.7)),38,1.5,end=a+int((b-a)*.62),roll=(-3,0)); vw(n,((-.8,-15.6,2.0),(1.5,0,5.0)),((-.2,-14.6,2.0),(1.5,0,5.1)),26,4,start=a+int((b-a)*.62)+1,roll=(5,2))
def s33(n,L):
    h=int(n*.62); hall(n,off=h,at=(0,4)); [guy('mayor',n,s*1.6,4,s*-8) if s<0 else waxen(guy('mayor',n,s*1.6,4,s*-8)) for s in(-1,1)]; [piano(s*4.6,8,s*-14) for s in(-1,1)]
    vw(n,((0,-12.0,3.0),(0,4,5.0)),((0,-9.8,3.0),(0,4,4.9)),28,3.4)
def s34(n,L):
    a,b=L['ta31']; k=int(n*.38); F=nightstreet(n,(0,1)); cs=[]
    for i,(q,x,y,yw) in enumerate((('teacher',0,0,4),('kev',-3.6,2.6,14),('tom',3.4,2.2,-12),('zed',-7.0,3.6,20),('baker',6.6,3.8,-20),('mayor',.4,5.0,0))):
        h=10+i*3; C=guy(q,n,x,y,yw,head=[(1,(24,0,0)),(h,(24,0,0)),(h+7,(-12,0,0)),(k+4,(-6,0,0)),(k+14,(20,0,0))],mouth=[(1,.1),(h+6,.9),(k+12,.5)],shR=[(1,(4,0,8)),(k+6,(4,0,8))]+[(k+14+6*j,(-66 if j%2 else -76,0,-34+8*(j%2))) for j in range(max(1,(n-k-14)//6))],elR=[(1,(-10,0,0)),(k+14,(-72,0,0))]); blank(C,[(1,1),(h,1),(h+3,0)]); beads(C.J['head'],10,i)
    rim(0,0,4.4); light('AREA',(-8,-6,8),(-3,2,3),500,(.32,.55,1),3); light('AREA',(8,6,8),(2,2,3),700,(1,.47,.15),3); vw(n,((.9,-5.6,3.8),(0,0,4.0)),((.5,-4.6,3.9),(0,0,4.1)),38,1.6,end=k,roll=(-3,0)); vw(n,((-3.2,-11.0,5.4),(0,2,3.4)),((1.6,-11.6,5.0),(0,2,3.4)),27,4,start=k+1,roll=(3,-1))
def s35(n,L):
    a,b=L['ta32']; q=[1,int(n*.20),int(n*.38),int(n*.54),n]; F=nightstreet(n,(0,0)); 
    for i,w in enumerate(('mayor','teacher','pip')):
        x=(i-1)*9; f0,f1=q[i],q[i+1]; T=dict(shR=[(1,(-66,0,-34))]+[(f0+5*j,(-66 if j%2 else -80,0,-30+10*(j%2))) for j in range(1,max(2,(f1-f0)//5))],elR=[(1,(-74,0,0))],head=[(1,(20,0,0))])
        if w=='pip': C=pp(n,x,0,0,**T); tag2(C,'40',(f0,f1-4)); rim(x,0,3,.7,.6); z=2.6;d=4.0
        else: C=guy(w,n,x,0,0,True,(f0,f1-4),**T); rim(x,0,3.6,.7,.6); z=3.6;d=5.2
        vw(n,((x+.7,-d-.7,z+.3),(x,-.6,z)),((x+.3,-d,z+.1),(x,-.6,z)),38,1.6,start=f0,end=f1-1 if i<2 else q[3],roll=((-3,3,-2)[i],0))
    for i,w in enumerate(('kev','baker','tom','zed')): C=guy(w,n,24+(i-1.5)*3.9,(i%2)*1.4,(i-1.5)*-7,True,0,shL=[(1,(-90,0,-60))],shR=[(1,(-90,0,60))],head=[(1,(-14,(-1)**i*6,0))],mouth=[(1,1.4)]); beads(C.J['head'],10,i)
    light('AREA',(19,-7,8),(24,0,3.5),600,(.4,.6,1),3); light('AREA',(29,6,8),(24,0,4),900,(1,.47,.15),3); light('AREA',(26,-8,4),(24,0,3.5),220,(1,.72,.48),3)
    vw(n,((22.6,-11.6,2.8),(24,0,3.7)),((24.8,-9.8,3.0),(24,0,3.8)),29,2.8,start=q[3]+1,roll=(-3,2))
SITR=dict(hpL=[(1,(-74,-8,0))],hpR=[(1,(-74,8,0))],knL=[(1,(60,0,0))],knR=[(1,(60,0,0))])
def s36(n,L):
    roofs(n,(0,0),(4,70,30)); C=collector(n,0,0,-20,s=1.18,**A(SITR,dict(loc=[(1,(0,0,-1.9))],torso=[(1,(18,0,0))],head=[(1,(26,0,0))],mouth=[(1,.1)],blink=[(1,.6)],shL=[(1,(-40,0,6))],shR=[(1,(-40,0,-6))]))); vw(n,((5.0,-12.4,2.6),(.4,0,4.6)),((4.0,-13.4,3.0),(.6,0,5.0)),30,3.4,roll=(-2,0))
def colltag(C,wipe): return tag2(C,'?',wipe,.95,-.78,1.0)
def s37(n,L):
    a,b=L['tp7']; roofs(n,(0,0),(4,70,30)); C=collector(n,0,0,-20,s=1.18,**A(SITR,dict(loc=[(1,(0,0,-1.9))],torso=[(1,(4,0,0))],head=[(1,(8,0,-16))],mouth=[(1,.2)],blink=[(1,.9)]))); colltag(C,(6,n-4)); P=pp(n,-2.5,-2.0,118,loc=[(1,(-2.3,-1.9,.0))],shR=[(1,(-90,0,-10))]+[(6*j,(-98 if j%2 else -82,0,-14+10*(j%2))) for j in range(1,max(2,n//6))],elR=[(1,(-10,0,0))],head=[(1,(-14,0,-30))],mouth=[(1,.5)]+tk(L,'tp7')); rim(-.4,-1.4,3.4,.9,.8)
    vw(n,((1.2,-9.9,3.4),(-1.35,-.8,3.9)),((.7,-9.2,3.4),(-1.35,-.8,3.9)),29,1.8,roll=(3,0))
def s38(n,L):
    k=int(n*.36); roofs(n,(0,0),(4,70,30)); C=collector(n,0,0,0,s=1.18,mouth=[(1,.2),(k+20,.35)],blink=[(1,1.2),(n-20,1.2),(n-14,.3)],head=[(1,(26,0,0)),(k+4,(26,0,0)),(k+16,(2,0,0))]); colltag(C,0); beads(C.J['head'],26); [ (ball(.06,bead,(s*.3,-.66,.55),C.J['head'],(1,.5,2.2),10)) for s in(-1,1)]; rim(0,0,5.6,.8,.8)
    vw(n,((.6,-4.6,3.4),(0,-.8,3.5)),((.2,-3.6,3.4),(0,-.8,3.45)),40,1.5,end=k); vw(n,((-.9,-5.0,5.6),(0,0,5.7)),((-.5,-3.9,5.7),(0,0,5.8)),40,1.5,start=k+1,end=int(n*.70),roll=(-2,1)); vw(n,((-3.6,-15.5,3.4),(.4,0,5.2)),((-3.0,-17.5,3.8),(.5,0,5.6)),30,4,start=int(n*.70)+1)
def trio(n,**k):
    roofs(n,(0,0),k.get('moon',(0,70,36)),False); [setattr(o,'hide_render',False) for o in ()]
    B=bartag(bar(n,0,0,0,**A(SITR,dict(loc=[(1,(-2.7,0,-1.7))]),k.get('B',{}))),0); P=pp(n,0,0,0,**A(SITR,dict(loc=[(1,(0,-.2,-.95))]),k.get('P',{}))); tag2(P,'40',0); C=collector(n,2.9,0,0,s=1.12,**A(SITR,dict(loc=[(1,(2.9,0,-1.85))]),k.get('C',{}))); colltag(C,0); return B,P,C
def s39(n,L):
    k=int(n*.55); h=lambda q:[(1,(-60,0,-q*8)),(k-6,(-70,0,-q*14)),(k,(-62,0,q*26))]; B,P,C=trio(n,B=dict(head=[(1,(12,0,30))]),C=dict(head=[(1,(20,0,-34))],mouth=[(1,.2)],blink=[(1,1.1)]),P=dict(shL=h(-1),shR=h(1),elL=[(1,(-46,0,0))],elR=[(1,(-46,0,0))],head=[(1,(22,0,0))],mouth=[(1,.5)])); sand(P.J['hdL'],(0,-.45,-.55),1.3); sand(P.J['hdR'],(0,-.4,-.45),.55); r_=random.Random(1)
    for i in range(12): q=ball(r_.uniform(.03,.06),bread,(0,0,-50),seg=6); fly(q,k,k+14,(0,-1.6,1.9),(r_.uniform(-.8,.8),-2.2,.1),.25); hideon(q,[(1,True),(k,False)])
    rim(0,-.4,2.6,.8,.5); vw(n,((.9,-6.4,2.6),(0,0,2.0)),((.4,-4.9,2.5),(0,0,1.9)),34,1.9,roll=(-2,1))
def s40(n,L):
    k=int(n*.5); e=[q for t in range(8,n,16) for q in((t,(-112,0,-6)),(t+8,(-84,0,-6)))]; B,P,C=trio(n,B=dict(shR=[(1,(-70,0,-10))],elR=[(1,(-50,0,0))],head=[(1,(0,0,0)),(k,(0,0,0)),(k+8,(0,0,44))],brow=[(1,.02)],tilt=[(1,-8)],blink=[(1,.35)],mouth=[(1,.2)]),P=dict(shR=[(1,(-84,0,-6))]+e,elR=[(1,(-60,0,0))],mouth=[(1,.6)],head=[(1,(0,0,0))]),C=dict(shL=[(1,(-84,0,6))]+[(t_,(v_[0],0,6)) for t_,v_ in e],elL=[(1,(-56,0,0))],mouth=[(1,.8)],blink=[(1,1)],head=[(1,(4,0,0))])); sand(C.J['hdL'],(0,-.45,-.75),1.7); sand(B.J['hdR'],(0,-.4,-.7),.8); sand(P.J['hdR'],(0,-.4,-.7),.8)
    vw(n,((.2,-10.4,3.0),(.1,0,3.2)),((0,-13.6,3.2),(.1,0,4.2)),24,4,roll=(0,0))
# ------------------------------------------------------------ one problem
def waxbarry(n,x,y,yaw,**T):
    W=bar(n,x,y,yaw,mouth=[(1,1.5)],blink=[(1,.2)],brow=[(1,.16)],tilt=[(1,0)],**T); H=W.J['head']; [ball(r,waxm,p,H,s,12) for r,p,s in((.12,(.55,-.70,.1),(1,.5,2.4)),(.09,(-.6,-.70,.2),(1,.5,2.6)),(.10,(.2,-.70,-.02),(1,.5,2.0)))]
    for o in W.J['root'].children_recursive:
        if o.type=='MESH' and o.material_slots and o.material_slots[0].material in(skin,lidm): remat(o,waxm)
    return W
def s41(n,L):
    k=int(n*.5); F=daystreet(n,(0,2)); stall(0,2.4); waxbarry(n,0,4.5,0,shR=[(1,(-150,0,20)),(k,(-150,0,20))]+[(k+7*i,(-150+18*(i%2),0,20)) for i in range(1,6)],shL=[(1,(-44,0,8))],elL=[(1,(-40,0,0))]); B=bartag(bar(n,-2.5,-.4,118,head=[(1,(0,0,0))],mouth=[(1,.2)],brow=[(1,.02)],tilt=[(1,-8)]),0); P=pp(n,2.4,-.6,-124,mouth=[(1,.8)]); gone(B,k+1,n); gone(P,k+1,n)
    vw(n,((.5,-10.8,3.6),(0,2,3.7)),((.2,-10.0,3.6),(0,2,3.8)),26,4,end=k,foc=12,roll=(-2,0)); vw(n,((.9,-2.8,3.7),(0,4.4,4.1)),((.5,-1.4,3.9),(0,4.4,4.3)),36,1.7,start=k+1,roll=(3,0))
def s42(n,L):
    a,b=L['tw1']; F=daystreet(n,(0,2)); stall(0,2.4); W=waxbarry(n,0,4.5,0,head=[(1,(0,-10,0)),(a+20,(0,10,0)),(a+40,(0,-10,0)),(b,(0,10,0))],shL=[(1,(-90,0,-60))],shR=[(1,(-90,0,60))]) ; act_=None
    for f,v in tk(L,'tw1',9): key(W.mouth,'scale',(1.35,1,max(.6,v*1.25)),f)
    vw(n,((-1.2,-1.6,4.0),(0,4.4,4.05)),((-.6,-.4,4.1),(0,4.4,4.15)),35,1.7,roll=(-4,3))
def s43(n,L):
    a,b=L['ta38']; k=b+4; F=daystreet(n,(0,0),back=True); B=bartag(bar(n,-1.4,0,0,brow=[(1,(.0,.1))],tilt=[(1,-4)],blink=[(1,.01),(k+6,.01),(k+9,-.15),(k+13,.01)],mouth=[(1,.2)],head=[(1,(0,0,0))],shL=[(1,(-52,0,34))],shR=[(1,(-52,0,-34))],elL=[(1,(-84,0,0))],elR=[(1,(-84,0,0))]),0); P=pp(n,1.0,-.4,-6,head=[(1,(0,0,0)),(k,(0,0,0)),(k+8,(-14,0,34))],mouth=[(1,.5),(k+10,1.1)]); tag2(P,'40',0)
    [guy(q,n,x,y,yw,True,0,mouth=[(1,.3)],head=[(1,(0,0,(-1)**i*6))]) for i,(q,x,y,yw) in enumerate((('kev',-4.4,2.4,10),('teacher',3.2,2.6,-6),('mayor',5.8,2.0,-14),('tom',-6.8,1.6,16),('zed',.7,3.6,0)))]; C=collector(n,-2.0,4.6,0,s=1.1,blink=[(1,1)],mouth=[(1,.3)]); sand(P.J['hdR'],(0,-.4,-.45),.6)
    vw(n,((.6,-9.4,3.2),(-.2,0,3.6)),((.0,-8.2,3.4),(-.3,0,3.6)),32,2.4,roll=(-2,0))
SCRIPT=[('s1',s1,[('ta1',.08)],.2),('s2',s2,[('ta2',.05)],.15),('s3',s3,[('ta3',.05),('ta4',.3)],.25),('s4',s4,[('ta5',.05)],.2),('s5',s5,[('ta6',.05),('tp1',.15)],.15),('s6',s6,[('ta7',.05),('tp2',.1)],.2),('s7',s7,[('ta8',.05),('tb1',.15)],.3),
('s8',s8,[('ta9',.35)],.4),('s9',s9,[('ta10',.05),('tc1',.2)],.3),('s10',s10,[('ta11',.05)],.15),('s11',s11,[('ta12',.05)],.35),('s12',s12,[('ta13',.05),('tc2',.35)],.3),('s13',s13,[('ta14',.1)],.3),('s14',s14,[('tp3',.1)],.7),('s15',s15,[('ta15',.05)],.2),
('s16',s16,[('ta16',.1)],.2),('s17',s17,[('ta17',.05)],.2),('s18',s18,[('ta18',.05),('tp4',.15),('tq1',.15)],.25),('s19',s19,[('ta19',.05),('ta20',.15)],.2),('s20',s20,[('tb2',.05),('ta21',.25)],.3),('s21',s21,[('ta22',.05),('tp5',.15)],.3),('s22',s22,[('th1',.1)],.9),
('s23',s23,[('ta23',.05)],.2),('s24',s24,[('ta24',.05)],.2),('s25',s25,[('tc3',1.9),('tb3',.3)],.3),('s26',s26,[('ta25',.05),('th2',.55)],.2),('s27',s27,[('ta26',.05)],.25),('s28',s28,[('tc4',.05)],.2),('s29',s29,[('ta27',.05)],.55),
('s30',s30,[('ta28',.1)],.2),('s31',s31,[('tp6',.05)],.25),('s32',s32,[('ta29',.05),('tb4',.25)],.35),('s33',s33,[('ta30',.05)],.45),('s34',s34,[('ta31',.05)],.2),('s35',s35,[('ta32',.05)],.35),('s36',s36,[('ta33',.1)],.3),('s37',s37,[('tp7',.15)],.2),('s38',s38,[('ta34',.1)],.25),
('s39',s39,[('ta35',.05)],.15),('s40',s40,[('ta36',.05)],.4),('s41',s41,[('ta37',.05)],.15),('s42',s42,[('tw1',.05)],.2),('s43',s43,[('ta38',.1)],1.2)]
if __name__=='__main__': run(SCRIPT)
