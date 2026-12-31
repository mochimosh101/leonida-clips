"""The same ten seconds, animated the way the first four stories were: separate blocks, keyed poses, sine walk."""
from look import *
from rigtest import *
def old():
    C=make_barry(); C.watch.scale=(.001,)*3; g,h,p,sp,hd=gift(); g0=Vector((TX-.50,TY,1.95)); g.location=g0; P=POP
    act(C,N,loc=[(1,(-4.7,.6,0)),(80,(1.0,TY,0)),(122,(1.0,TY,0)),(160,(STX,STY-.72,0)),(168,(STX,STY-.72,0)),(188,(STX,STY-.1,-.98))],root=[(1,(0,0,90)),(122,(0,0,90)),(150,(0,0,0))],
        torso=[(1,(4,0,0)),(80,(4,0,0)),(98,(26,0,0)),(112,(0,0,0)),(188,(0,0,0)),(P,(8,0,0)),(P+6,(-14,0,0)),(P+40,(0,0,0))],head=[(1,(0,0,0)),(98,(10,0,0)),(120,(0,0,0)),(190,(20,0,0)),(P,(20,0,0)),(P+5,(-12,0,0)),(P+42,(0,0,0))],
        shL=[(1,(10,0,-6)),(82,(6,0,-6)),(98,(-62,0,12)),(P,(-50,0,12)),(P+6,(-150,-20,0)),(P+28,(-140,-20,0)),(P+42,(-20,0,-8))],shR=[(1,(-10,0,6)),(82,(6,0,6)),(98,(-62,0,-12)),(P,(-50,0,-12)),(P+6,(-150,20,0)),(P+28,(-140,20,0)),(P+42,(-20,0,8))],elL=[(1,(-14,0,0)),(98,(-20,0,0)),(P,(-34,0,0)),(P+6,(-30,0,0))],elR=[(1,(-14,0,0)),(98,(-20,0,0)),(P,(-34,0,0)),(P+6,(-30,0,0))],
        hpL=[(1,(0,0,0)),(168,(0,0,0)),(188,(-86,0,0))],hpR=[(1,(0,0,0)),(168,(0,0,0)),(188,(-86,0,0))],knL=[(1,(4,0,0)),(168,(4,0,0)),(188,(82,0,0))],knR=[(1,(4,0,0)),(168,(4,0,0)),(188,(82,0,0))],
        mood=MOOD,gaze=GAZE,mouth=MOUTH,blink=[(1,.2)],hold_=[(1,'relax'),(86,'open'),(100,'grip'),(200,'grip'),(P+3,'open'),(P+34,'relax')])
    walk(C,1,78,30,.36,4); pose(C.J,79,dict(hpL=(0,0,0),hpR=(0,0,0),knL=(4,0,0),knR=(4,0,0),hip=(0,0,0))); walk(C,124,158,18,.36,2); pose(C.J,159,dict(hpL=(0,0,0),hpR=(0,0,0),knL=(4,0,0),knR=(4,0,0),hip=(0,0,0)))
    for f,l,r_ in((1,g0,90),(100,g0,90),(112,g0+Vector((0,0,.45)),90),(122,g0+Vector((0,0,.45)),90)): key(g,'location',l,f); key(g,'rotation_euler',(0,0,D(r_)),f)
    for f in range(122,N+1): u=ease((f-122)/38); a=D(90)*(1-ease((f-122)/28)); q=Vector((1.0,TY,0)).lerp(Vector((STX,STY-.72,0)),u); d=1.48; v=ease((f-168)/20); key(g,'location',(q.x+math.sin(a)*d,q.y-math.cos(a)*d+.35*v,2.40-.62*v),f); key(g,'rotation_euler',(0,0,a),f)
    puppet(h,p,sp,hd); key(C.hat,'location',(0,0,1.33),1); [key(C.hat,'location',(0,0,1.33+.62*max(0,math.sin(math.pi*min(1,(f-P-2)/15)))),f) for f in range(P+2,P+18)]; return C
