"""The long way home: a song told in a block world.
lw.py shot@frame ...   stills into $OUT      FR=1,2,3 lw.py   film frames into $OUT/0001.jpg    LIST=1 lw.py   the cut"""
from places import *
import places,bw,sys,json
V=.95*2/30; HERE=os.path.dirname(os.path.abspath(__file__))
TJ=json.load(open(os.path.join(HERE,'times.json' if os.path.exists(os.path.join(HERE,'times.json')) else 'times_guess.json'))); T_=TJ['t']; fr=lambda t:round(t*24); END=fr(TJ['end']); V=.95/(TJ.get('beat',.625)*24)
GP=lambda f:(f/24-TJ.get('t0',0))/(2*TJ.get('beat',.625)); PH=[0]                # where in the double step the song is at a film frame
LAP=12                                                                # frames that two places share while one wipes over the other
def pair(n,X,her=lambda f:(6+8*math.sin(f*.05),-3),him=lambda f:(-34+10*math.sin(f*.04),0),b1=(20,60),b2=(38,82),dx=(-.75,.80),dy=(-.78,.82),hold=False,m1=((0,'smile'),),m2=((0,'smile'),),x1=None,x2=None):
    A=Person('mika'); T=Person('theo'); walk(A,n,lambda f:(X(f)+dx[0],dy[0]),gait=lambda f:X(f)-X(0),ph0=PH[0],look=her,hold=('L',1) if hold else None,extra=x1); walk(T,n,lambda f:(X(f)+dx[1],dy[1]),gait=lambda f:X(f)-X(0),ph0=PH[0]+(.5 if not hold else .0),look=him,hold=('R',-1) if hold else None,extra=x2); blink(A,n,b1); blink(T,n,b2); mouth(A,n,m1); mouth(T,n,m2); return A,T
HX=3.0                                                                # where the walk passes in their own street at the first and the last frame
BX=5.0; BT=6.3; BD=lambda:M()['dark']
def boards(n,p1,p2,u=None): p=lit('WALK ME',.16,WHITE,p1,(BX,3.7,11.3),n=n,light=170,back=BD(),until=u); q=lit('HOME',.25,YEL,p2,(BX,3.7,8.95),n=n,light=200,back=BD(),until=u); return p,q
PAIRCAM=((4.4,-11.9,3.2),(.75,0,4.2))
OM=(('ONCE',.18,9.0),('MORE',.18,7.3))
def s_home(n,k):
    X=lambda f:HX+V*f; home(n,None); u=k('take')-1; boards(n,max(2,k('walk')),max(3,k('home')),u); [lit(t,q,PINK,1,(-1.0,3.7,z),n=n,light=150,back=BD()) for t,q,z in OM]; hidden(lit('TAKE THE',.165,WHITE,k('take'),(BT,3.7,11.3),n=n,light=170,back=BD()),u); hidden(lit('LONG WAY',.175,YEL,k('long'),(BT,3.7,8.8),n=n,light=200,back=BD()),u); pair(n,X); return follow(X,n=n),30
def s_market(n,k): X=lambda f:V*f; market(n,(k('past'),k('lights'),V*n*.5+.0)); pair(n,X,m1=((0,'smile'),(k('lights'),'laugh'),(k('lights')+22,'smile'))); return follow(X,n=n),30
def s_rain(n,k): X=lambda f:V*f; rainy(n,(k('through'),k('rain'),V*n*.5-.2)); pair(n,X,her=lambda f:(4,-9+3*math.sin(f*.2)),him=lambda f:(-30,-6)); return follow(X,n=n),30
def s_bridge(n,k): X=lambda f:V*f; bridge(n,(k('over1'),k('bridge'),V*n*.5+1.4)); pair(n,X); return follow(X,(4.0,-14.5,1.0),(.7,0,.8),n=n),30
def s_snow(n,k): X=lambda f:V*f; snowy(n,(k('over2'),k('snow'),V*n*.5-.3)); pair(n,X,him=lambda f:(-24,-14+3*math.sin(f*.08)),her=lambda f:(8,-12)); return follow(X,n=n),30
def s_dont(n,k):                                                       # close on both faces: she would rather not arrive
    X=lambda f:14+V*f; m=snowy(n,(1,1,3)); a,c=k('dont'),k('togo'); p=empty((14+V*n*.5-3.7,4.7,0)); p.rotation_euler=(0,0,D(43)); b=B(); [b.c(g*3.5,0,-.2,.26,.26,8.7,m['wood']) for g in(-1,1)]; string(b,(-3.5,-.1,8.5),(3.5,-.1,8.5),m,12,.5); b.done(p)
    lit("I DON'T WANT",.098,WHITE,a,(0,-.2,7.2),p,n=n,light=70,back=BD()); lit('TO GO',.17,CYAN,c,(0,-.2,5.95),p,n=n,light=90,back=BD())
    pair(n,X,dx=(-.1,.1),dy=(-.80,.80),her=lambda f:(lerp(-20,8,ss(c,c+14,f)),lerp(17,0,ss(c-2,c+14,f))),him=lambda f:(lerp(-14,-52,ss(a+6,a+20,f)),lerp(0,3,ss(a+6,a+20,f))),m1=((0,'sad'),(c+14,'smile')),b1=(8,c+6),b2=(a+24,)); return follow(X,(6.1,-6.5,3.2),(.0,0,3.75),(5.5,-5.9,3.2),(.0,0,3.75),n=n),32
def s_arch(n,k):                                                       # towards us, hand in hand
    X=lambda f:V*f; a,b=k('street0'),k('song0'); xs=(V*b+.2,)*2; arches(n,([('ONE MORE','STREET'),('ONE MORE','SONG')],xs,(a,b),(k('street'),k('song')))); swap=k('song0')
    pair(n,X,dx=(0,0),dy=(-.76,.76),hold=True,her=lambda f:(lerp(4,26,ss(b-12,b+4,f)),lerp(-4,4,ss(b-12,b+4,f))),him=lambda f:(lerp(-24,-4,ss(b,b+16,f)),0),m1=((0,'smile'),(b,'laugh')),m2=((0,'smile'),(b+8,'laugh')))
    def cam(f): u=f/n; d=lerp(12.5,10.2,ss(0,1,u)); return (X(f)+d,-.6+.9*math.sin(u*2.6),2.6+.7*u),(X(f),0,4.6-.5*u),lerp(-1.2,1.2,u)
    return cam,30
def s_moon(n,k):
    X=lambda f:V*f; c=V*n*.5-2.2; u=k('towalk')-1; moonhill(n,(k('moon0'),k('moon'),c,-9.5+V*n*.5,k('towalk'),k('along')))
    pair(n,X,her=lambda f:(lerp(2,44,ss(u-10,u+10,f)),-16),him=lambda f:(8,-18)); return follow(X,(3.4,-13.4,1.6),(.8,0,5.3),(3.2,-14.6,1.5),(.6,0,5.9),n=n),30
def S_(): return bpy.context.scene
def s_door(n,k):
    """Their doors are side by side. She crosses to him and they set off again; the last frame is the first one"""
    home(n,None); kn,li,do,bu,me,on,mo=[k(q) for q in('know1','live','door','but','mehome','once','more')]; cx=-1.0; z1,z2=9.0,7.3
    lit('I KNOW',.175,WHITE,kn,(cx,3.7,z1),n=n,light=150,back=BD(),until=li); lit('I KNOW',.175,YEL,k('know2'),(cx,3.7,z2),n=n,light=150,back=BD(),until=li); hidden(lit('I LIVE',.19,WHITE,li,(cx,3.7,z1),n=n,light=150,back=BD(),until=bu),li-1); hidden(lit('NEXT DOOR',.15,YEL,do,(cx,3.7,z2),n=n,light=170,back=BD(),until=bu),li-1); [hidden(o,bu) for o in boards(n,n+9,n+9)]; hidden(lit('WALK ME',.13,WHITE,me,(cx,3.7,z1),n=n,light=150,back=BD(),until=on),bu); hidden(lit('HOME',.20,YEL,k('hm'),(cx,3.7,z2-.1),n=n,light=170,back=BD(),until=on),bu); [hidden(lit(t,q,PINK,w,(cx,3.7,z),n=n,light=150,back=BD()),on) for (t,q,z),w in zip(OM,(on,mo))]
    ax,tx=-3.05,1.05; ex=HX+dxA; tx1=HX+dxT                          # end places
    vT=V; startT=n+1-(tx1-tx)/vT-5; startA=n+1-(ex-ax)/vT-5              # both arrive in full step on the last frame
    def track(x0,start,x1):
        def x(f):                                                       # eases into the walk over ten frames
            t=f-start
            if t<=0: return x0
            return x0+V*(t*t/20 if t<10 else t-5)
        off=x1-x(n+1); return lambda f:x(f)+off*ss(start,n+1,f)
    xa,xt=track(ax,startA,ex),track(tx,startT,tx1); ya=lambda f:lerp(1.75,-.78,ss(startA,startA+46,f)); yt=lambda f:lerp(1.85,.82,ss(startT,startT+34,f)); am=lambda s0:lambda f:ss(s0-1,s0+9,f); yw=lambda s0,a0,a1:lambda f:lerp(lerp(-90,a1,ss(a0,a0+12,f)),0,ss(s0-2,s0+12,f))
    A=Person('mika'); T=Person('theo'); sh=lambda f,a,b:ss(a,a+7,f)*(1-ss(b,b+8,f))
    def ea(f,Q):                                                       # shy shoulders, then she points at her door
        q=sh(f,li,do+20); w=sh(f,kn,li-6); Q['aR']=(-4-88*q,Q['aR'][1]-6*q,0) if q>0 else Q['aR']; Q['head']=(Q['head'][0]+7*w*math.sin(f*.26),Q['head'][1]-5*w,Q['head'][2])
    def et(f,Q): q=sh(f,bu-4,startT+4); Q['aR']=(Q['aR'][0]-10*q,Q['aR'][1]-62*q,0); Q['fR']=(0,Q['fR'][1]-14*q,0); Q['head']=(Q['head'][0]-5*sh(f,k('know2'),li),Q['head'][1],Q['head'][2])
    walk(A,n,lambda f:(xa(f),ya(f)),gait=lambda f:xa(f)-ex,ph0=GP(0),amp=am(startA),yaw=yw(startA,li-8,-40),look=lambda f:(lerp(lerp(18,30,ss(li,li+10,f)),6+8*math.sin((f-n-1)*.05),ss(startA+20,n,f)),-3),extra=ea,breathe=1)
    walk(T,n,lambda f:(xt(f),yt(f)),gait=lambda f:xt(f)-tx1,ph0=GP(0)+.5,amp=am(startT),yaw=yw(startT,kn-4,-138),look=lambda f:(lerp(-14,-34+10*math.sin((f-n-1)*.04),ss(startT,n,f)),0),extra=et)
    blink(A,n,(14,li+6,n-50)); blink(T,n,(30,do+8,n-30)); mouth(A,n,((0,'smile'),(do,'laugh'),(do+26,'smile'),(me,'laugh'),(me+26,'smile'))); mouth(T,n,((0,'smile'),(do+8,'laugh'),(do+30,'smile')))
    c0=((-.4,-9.4,2.9),(-.95,2,4.7)); c1=((-.7,-10.4,3.0),(-.95,2,4.9)); b0=min(startA,startT)-4; home_=follow(lambda f:HX+V*f,n=fr(T_['past'])+LAP)
    def cam(f):                                                        # the last frames move just as the first ones do
        u=min(1,f/max(1,b0)); a=[lerp(p,q,u) for p,q in zip(c0[0],c1[0])]; b=[lerp(p,q,u) for p,q in zip(c0[1],c1[1])]; g=f-n-1; l,t,_=home_(0); l=(l[0]+V*g,)+tuple(l[1:]); t=(t[0]+V*g,)+tuple(t[1:]); e=ss(b0,n-8,f); return [lerp(p,q,e) for p,q in zip(a,l)],[lerp(p,q,e) for p,q in zip(b,t)],0
    return cam,30
dxA,dxT=-.75,.80
# ================================================================ acting (second version)
def rest(P,b): return P.rig.data.bones[b].matrix_local
def at(P,f,b,q):                                                       # where a point of the resting body is at frame f
    S_().frame_set(f); bpy.context.view_layer.update(); return P.rig.matrix_world@P.rig.pose.bones[b].matrix@rest(P,b).inverted()@Vector(q)
def ik(side,t):
    """Arm to a point, given from the shoulder in the frame of the chest (x ahead, y left). Returns turns for upper arm and forearm"""
    t=Vector(t); d=max(.30,min(t.length,A1+A2-.01)); e=math.pi-math.acos(max(-1,min(1,(A1*A1+A2*A2-d*d)/(2*A1*A2)))); h=Vector((A2*math.sin(e),0,-A1-A2*math.cos(e))); return h.rotation_difference(t),Euler((0,-e,0)).to_quaternion()
def qq(r): return r if isinstance(r,Quaternion) else Euler([D(a) for a in r],'XYZ').to_quaternion()
def reach(Q,side,t,w):
    if w<=0: return
    u,v=ik(side,t); Q['a'+side]=qq(Q['a'+side]).slerp(u,w); Q['f'+side]=qq(Q['f'+side]).slerp(v,w)
def add(Q,b,r=0,p=0,y=0): a=Q.get(b,(0,0,0)); Q[b]=(a[0]+r,a[1]+p,a[2]+y)
def up(f,a,b,k=7): return ss(a,a+k,f)*(1-ss(b,b+k,f))
def stage(P,n,loc,yaw,pose,seat=None):
    """No walking: pose(f,Q) fills the turns, loc(f)->(x,y,z)"""
    for f in range(0,n+2):
        br=math.sin(f*.13); Q=dict(aL=(4+br,-2,0),aR=(-4-br,-2,0),fL=(0,-10,0),fR=(0,-10,0),chest=(0,1.2*br,0),head=(0,-2-br,0)); h=HIP
        pose(f,Q); P.pose(f,Q,(0,0,(seat or HIP)-HIP)); key(P.root,'location',loc(f),f); key(P.root,'rotation_euler',(0,0,D(yaw(f))),f)
def lift(P,n,x,y,z): [key(P.root,'location',(x(f),y(f),z(f)),f) for f in range(0,n+2)]
def a_home(n,k):
    X=lambda f:HX+V*f; home(n,None); u=k('take')-1; boards(n,max(2,k('walk')),max(3,k('home')),u); [lit(t,q,PINK,1,(-1.0,3.7,z),n=n,light=150,back=BD()) for t,q,z in OM]; hidden(lit('TAKE THE',.165,WHITE,k('take'),(BT,3.7,11.3),n=n,light=170,back=BD()),u); hidden(lit('LONG WAY',.175,YEL,k('long'),(BT,3.7,8.8),n=n,light=200,back=BD()),u); s=u-7
    def e1(f,Q):                                                       # she points up the road: that way!
        w=up(f,s,n-14,9); reach(Q,'R',(.93,-.16,.34+.05*math.sin((f-s)*.9)*ss(s+9,s+12,f)),w); add(Q,'chest',0,-4*w,4*w); add(Q,'head',0,-7*w,0)
    def e2(f,Q): w=ss(s+6,s+14,f); z=ss(s+18,s+28,f); add(Q,'head',0,-3*w-9*z,-26*w+46*z)
    pair(n,X,x1=e1,x2=e2,m1=((0,'smile'),(s+4,'laugh'),(n-16,'smile')),m2=((0,'smile'),(s+20,'laugh'))); return follow(X,n=n),30
def a_market(n,k):
    """She spins under the lights"""
    X=lambda f:V*f; market(n,(k('past'),k('lights'),V*n*.5+.0)); s=k('lights')-4; T1=22; A=Person('mika'); T=Person('theo'); x=lambda f:X(f)-.95; g=lambda f:X(f)-X(0); tw=lambda f:ss(s,s+T1,f); air=lambda f:math.sin(math.pi*max(0,min(1,(f-s)/T1)))
    def e1(f,Q): w=up(f,s-5,s+T1-4,7); Q['aL']=qq(Q['aL']).slerp(qq((96,-14,0)),w); Q['aR']=qq(Q['aR']).slerp(qq((-96,-14,0)),w); add(Q,'head',0,-12*w,0)
    def e2(f,Q): w=ss(s-2,s+8,f); add(Q,'head',0,-2*w,-24*w)
    walk(A,n,lambda f:(x(f),-.9),gait=g,ph0=PH[0],amp=lambda f:1-.85*up(f,s-3,s+T1-3,6),yaw=lambda f:-360*tw(f),look=lambda f:(6,-10),extra=e1); lift(A,n,x,lambda f:-.9,lambda f:.30*air(f)); walk(T,n,lambda f:(X(f)+1.0,.82),gait=g,ph0=PH[0]+.5,look=lambda f:(-30,-6),extra=e2)
    blink(A,n,(16,)); blink(T,n,(26,n-8)); mouth(A,n,((0,'smile'),(s,'laugh'))); mouth(T,n,((0,'smile'),(s+8,'laugh'),(s+30,'smile'))); return follow(X,(4.4,-11.9,3.2),(.75,0,4.2),(4.0,-11.0,3.0),(.5,0,4.1),n=n),30
def umbrella(m):
    b=B(); red=mat('umb',(.74,.05,.07),.2,.08,.6,obj=True); r2=mat('umb2',(.85,.70,.52),.2,.08,.6,obj=True)
    for q,h in((1.55,0),(1.25,.20),(.85,.40),(.40,.58)): b.c(0,0,h,2*q,2*q,.21,red); 
    [b.c(gx*1.5,gy*1.5,-.12,.22,.22,.14,r2) for gx in(-1,1) for gy in(-1,1)]; b.c(0,0,-2.55,.09,.09,3.4,m['dark']); b.c(0,0,-2.72,.20,.20,.22,m['wood']); return b.done()
def a_rain(n,k):
    """One umbrella. He holds it over her and gets wet himself"""
    X=lambda f:V*f; m=rainy(n,(k('through'),k('rain'),V*n*.5-1.2)); U=umbrella(m); la=point((0,0,0),75,(1,.72,.62),.4); [key(la,'location',(X(f)+1.9,-1.9,3.2),f) for f in range(0,n+2)]; tilt=lambda f:8+9*ss(8,24,f)
    for f in range(0,n+2): key(U,'location',(X(f)+.18-.30*ss(8,24,f),-.30,4.62+.03*math.sin(f*.44)),f); key(U,'rotation_euler',(D(5),-D(tilt(f)),0),f)
    def e2(f,Q): reach(Q,'R',(.50,.40,-.14+.03*math.sin(f*.44)),1); add(Q,'head',5,3,0)
    def e1(f,Q): w=ss(2,14,f); reach(Q,'L',(.50,-.28,-.36),w*.9); reach(Q,'R',(.48,.32,-.38),w*.9); add(Q,'chest',0,4*w,0)
    pair(n,X,dx=(-.42,.52),dy=(-.72,.70),her=lambda f:(lerp(4,26,ss(14,26,f)),-6),him=lambda f:(-34,2),x1=e1,x2=e2,b1=(12,),b2=(24,)); return follow(X,(6.6,-9.4,2.8),(.45,0,4.35),n=n),30
def a_bridge(n,k):
    """She balances on the wall and he holds her hand"""
    X=lambda f:V*f; bridge(n,(k('over1'),k('bridge'),V*n*.5+1.4)); A=Person('mika'); T=Person('theo'); g=lambda f:X(f)-X(0); wob=lambda f:math.sin(f*.21)+.5*math.sin(f*.37+1); s=k('bridge')+10
    def e1(f,Q): w=wob(f)+2.2*up(f,s,s+10,5)*math.sin((f-s)*.8); Q['aR']=(-84+9*w,-6,0); Q['fR']=(-6,-8,0); reach(Q,'L',(.62,.40,-.40),1); add(Q,'chest',4.5*w,0,0); add(Q,'head',-4*w,0,0)
    def e2(f,Q): reach(Q,'R',(-.42,-.42,.62),1); add(Q,'head',0,-12,-14)
    walk(A,n,lambda f:(X(f)-.15,-2.36),gait=g,ph0=PH[0],st=.95,look=lambda f:(-8+5*math.sin(f*.06),5),extra=e1); lift(A,n,lambda f:X(f)-.15,lambda f:-2.36,lambda f:.95); walk(T,n,lambda f:(X(f)+1.05,-1.0),gait=g,ph0=PH[0]+.5,look=lambda f:(-34,-8),extra=e2); blink(A,n,(30,)); blink(T,n,(20,60)); mouth(A,n,((0,'smile'),(s,'laugh'),(s+22,'smile'))); mouth(T,n); return follow(X,(4.0,-14.5,1.6),(.7,0,1.15),n=n),30
def a_snow(n,k):
    """A snowball, right on the word"""
    X=lambda f:V*f; m=snowy(n,(k('over2'),k('snow'),V*n*.5-.3)); r_=k('snow')-5; hit=r_+6; A=Person('mika'); T=Person('theo'); g=lambda f:X(f)-X(0); sn=mat('ball',(.93,.95,1),.06,0,.8)
    def e1(f,Q):
        a=ss(r_-14,r_-4,f)*(1-ss(r_-2,r_+3,f)); b=ss(r_-2,r_+3,f)*(1-ss(r_+7,r_+16,f)); hold_=1-ss(r_-14,r_-8,f); reach(Q,'R',(.42,.18,-.42),hold_); Q['aR']=qq(Q['aR']).slerp(qq((-20,-205,0)),a).slerp(qq((0,-70,0)),b); Q['fR']=qq(Q['fR']).slerp(qq((0,-70,0)),a).slerp(qq((0,-6,0)),b); add(Q,'chest',0,-8*a+12*b,-12*a+10*b)
    def e2(f,Q): j=ss(hit-1,hit+2,f)*(1-ss(hit+3,hit+10,f)); w=ss(hit+8,hit+17,f); add(Q,'head',0,24*j,-62*w); add(Q,'chest',0,10*j,-14*w)
    xa=lambda f:X(f)-1.35; xt=lambda f:X(f)+1.45; walk(A,n,lambda f:(xa(f),-.6),gait=g,ph0=PH[0],look=lambda f:(6,-5),extra=e1); walk(T,n,lambda f:(xt(f),.35),gait=g,ph0=PH[0]+.5,look=lambda f:(-6,-6),extra=e2)
    pt=(0,-.62,SH-A1-A2-.16); b=B(); b.c(0,-.62,SH-A1-A2-.34,.36,.36,.34,sn); h=A.part('fR',b); h.hide_render=False; h.keyframe_insert('hide_render',frame=r_-1); h.hide_render=True; h.keyframe_insert('hide_render',frame=r_)
    p0=at(A,r_-1,'fR',pt); p1=at(T,hit,'head',(-.62,-.1,NECK+.72)); b=B(); b.c(0,0,-.17,.36,.36,.34,sn); o=b.done(); 
    for f in range(r_-1,hit+1): u=(f-r_+1)/(hit-r_+1); q=p0.lerp(p1,u); key(o,'location',(q.x,q.y,q.z+.5*4*u*(1-u)*.5),f); key(o,'rotation_euler',(0,u*4,u*2),f)
    hidden(o,r_); o.hide_render=True; o.keyframe_insert('hide_render',frame=hit); r=R(3)
    for i in range(26):
        b=B(); z=r.uniform(.07,.19); b.c(0,0,-z/2,z,z,z,sn); c=b.done(); v=(r.uniform(-.13,.03)+V,r.uniform(-.09,.07),r.uniform(-.02,.13)); [key(c,'location',(p1.x+v[0]*(f-hit),p1.y+v[1]*(f-hit),max(.05,p1.z+v[2]*(f-hit)-.0075*(f-hit)**2)),f) for f in range(hit,n+2)]; hidden(c,hit)
    b=B(); [b.c(x,y,NECK+z,w,d,h_,sn) for x,y,z,w,d,h_ in((-.66,-.06,.55,.12,.56,.42),(-.45,-.1,1.30,.46,.52,.14),(-.62,.2,.42,.1,.2,.2))]; hidden(T.part('head',b),hit)
    blink(A,n,(8,)); blink(T,n,(hit,hit+3)); mouth(A,n,((0,'smile'),(r_-4,'laugh'))); mouth(T,n,((0,'smile'),(hit,'laugh'))); return follow(X,(3.9,-12.4,3.0),(.35,0,4.2),n=n),30
def snowsign(n,m,x,a,c):
    p=empty((x,5.0,0)); p.rotation_euler=(0,0,D(30)); b=B(); [b.c(g*3.5,0,-.2,.26,.26,8.7,m['wood']) for g in(-1,1)]; string(b,(-3.5,-.1,8.5),(3.5,-.1,8.5),m,12,.5); b.done(p); lit("I DON'T WANT",.098,WHITE,a,(0,-.2,7.0),p,n=n,light=70,back=BD()); lit('TO GO',.17,CYAN,c,(0,-.2,5.75),p,n=n,light=90,back=BD())
SX=16.0                                                                 # where she stops
def a_dont(n,k):
    """She stands still. He goes on, notices, and turns round"""
    places.FY[0]=-1.5; m=snowy(n,(1,1,3)); a,c=k('dont'),k('togo'); snowsign(n,m,SX-1.7,a,c); A=Person('mika'); T=Person('theo'); s=a+2                      # she slows down over 14 frames
    def stop(x1,s,d): return lambda f:x1-V*(max(0,s-f)+(d/2 if f<=s else 0 if f>=s+d else (s+d-f)**2/(2*d)))
    xa=stop(SX,s,14); q=c-4; xt=stop(SX+2.05,q,12); am=lambda s,d:lambda f:1-ss(s+d-8,s+d+4,f)
    def e1(f,Q): w=ss(s+6,s+22,f); add(Q,'head',0,17*w,0); add(Q,'chest',0,8*w,0); [reach(Q,h,(.36,-g*.44,-.72),w) for h,g in(('L',1),('R',-1))]
    walk(A,n,lambda f:(xa(f),-.35),gait=lambda f:xa(f)-xa(0),ph0=PH[0],amp=am(s,14),yaw=lambda f:-22*ss(s+8,s+22,f),look=lambda f:(-10,0),extra=e1); walk(T,n,lambda f:(xt(f),.75),gait=lambda f:xt(f)-xt(0),ph0=PH[0]+.5,amp=am(q,12),yaw=lambda f:-(148)*ss(q+8,q+22,f),look=lambda f:(-34*ss(q-4,q+6,f)*(1-ss(q+10,q+20,f)),2))
    blink(A,n,(s+20,)); blink(T,n,(q+20,)); mouth(A,n,((0,'smile'),(s+2,'sad'))); mouth(T,n); return (lambda f:((SX+3.9-.4*f/n+.03*math.sin(f*.06),-8.0+.5*f/n,3.1),(SX+.62,0,4.0),0)),32
def loc_(P0,yw,H,side): a=D(-yw); x,y=H[0]-P0[0],H[1]-P0[1]; return (x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a)-(.62 if side=='L' else -.62),H[2]-SH)
def a_hand(n,k):
    """His hand, her hand, and then her face"""
    places.FY[0]=1.2; m=snowy(n,(1,1,3)); snowsign(n,m,SX+.35,1,1); A=Person('mika'); T=Person('theo'); ha,hb=1,12; on=hb+11; y1,y2=-38,-142; pa,pt=(SX,-.35),(SX+2.0,-.35); sw=lambda f:.07*math.sin(max(0,f-on-12)*.35)*ss(on+8,on+20,f); H=lambda f,q:(SX+1.0+q+sw(f),-.55,1.80+.05*ss(on,on+12,f))
    def e1(f,Q):
        w=ss(hb,hb+11,f); z=ss(on+6,on+18,f); add(Q,'head',0,15-21*z,14*z); add(Q,'chest',0,6-6*z,0); reach(Q,'R',(.36,.44,-.72),1-.8*w); reach(Q,'L',(.36,-.44,-.72),1); reach(Q,'L',loc_(pa,y1,H(f,-.10),'L'),w)
    def e2(f,Q): w=ss(ha,ha+10,f); z=ss(on+6,on+18,f); reach(Q,'R',loc_(pt,y2,H(f,.10),'R'),w); add(Q,'head',0,8-8*z,-14*z)
    stage(A,n,lambda f:(*pa,0),lambda f:y1,e1); stage(T,n,lambda f:(*pt,0),lambda f:y2,e2); blink(A,n,(on+4,n-8)); blink(T,n,(on+22,)); mouth(A,n,((0,'sad'),(on+9,'smile'))); mouth(T,n,((0,'smile'),(on+18,'laugh')))
    def cam(f): u=ss(on-3,on+16,f); return (SX+1.0+.1*f/n,lerp(-4.3,-7.4,u),lerp(2.1,3.0,u)),(SX+1.0,-.3,lerp(1.95,3.75,u)),0
    return cam,34
def a_sit(n,k):
    """Seen from behind on a bench, the moon in front of them. Her head goes to his shoulder"""
    c=.0; places.TX[0]=-26; m=moonhill(n,(k('moon0'),k('moon'),c,1.0,999,999)); b=B(); [b.box(-1.9,-.62+.36*j,.74,1.9,-.30+.36*j,.92,m['wood']) for j in range(3)]; [b.c(x,0,0,.24,.8,.74,m['wood2']) for x in(-1.6,1.6)]; b.done(); A=Person('mika'); T=Person('theo'); s=k('moon')-22
    legs=lambda f,Q,p:[Q.update({'l'+h:(0,-86,0),'k'+h:(0,80+9*math.sin(f*.17+p+q),0)}) for h,q in(('L',0),('R',2.6))]
    def e1(f,Q): legs(f,Q,0); w=ss(s,s+18,f); add(Q,'chest',9*w,-2,0); add(Q,'head',14*w,-10+5*w,0)
    def e2(f,Q): legs(f,Q,1.4); w=ss(s+16,s+30,f); add(Q,'head',-6*w,-12+5*w,0); reach(Q,'L',(-.42,.62,-.10),ss(s+12,s+28,f))
    stage(A,n,lambda f:(-.68,0,0),lambda f:90,e1,seat=1.12); stage(T,n,lambda f:(.66,0,0),lambda f:90,e2,seat=1.12); blink(A,n,()); blink(T,n,()); mouth(A,n); mouth(T,n); return (lambda f:((-.3+.4*f/n,-12.4+1.0*f/n,1.7),(.0,0,5.0),0)),30
def a_grin(n,k):
    """Caught: hands in front of the mouth, then the thumb to her own door"""
    home(n,None); a,b=k('live'),k('door'); ax,ay=-3.05,1.75; p=empty((ax-.66,3.3,0)); lit('I LIVE',.105,WHITE,a,(0,0,6.0),p,n=n,light=60,back=BD()); lit('NEXT DOOR',.088,YEL,b,(0,0,5.0),p,n=n,light=70,back=BD()); A=Person('mika')
    def e1(f,Q):
        w=ss(a-3,a+6,f)*(1-ss(b-9,b-1,f)); t=ss(b-7,b+1,f); reach(Q,'L',(.50,-.40,.26),w); reach(Q,'R',(.50,.40,.26),max(w,(1-t)*ss(a-3,a+6,f))); j=math.sin((f-b)*.9)*ss(b,b+3,f); Q['aL']=qq(Q['aL']).slerp(qq((26,28,0)),t) if 0 else Q['aL']; reach(Q,'R',(-.10,-.62,.12+.07*j),t); reach(Q,'L',(.40,-.30,-.62),t); add(Q,'head',5*w-7*t,8*w-5*t,-16*w+10*t+3*math.sin(f*.55)*w); add(Q,'chest',0,5*w-3*t,-8*t)
    stage(A,n,lambda f:(ax,ay,0),lambda f:-72,e1); blink(A,n,(a+8,b-4)); mouth(A,n,((0,'smile'),(b,'laugh'))); return (lambda f:((ax+1.12-.25*f/n,-4.9+.5*f/n,3.0),(ax-.24,ay,3.72),0)),34
SEQ=[('home',s_home,None),('door',s_door,'know1'),('moon',s_moon,'moon0'),('arch',s_arch,'street0')]
G=lambda w,o=0:fr(T_[w])+o
# name, function, first film frame, last film frame + 1, how it starts (wipe or cut), where its pictures come from (old shot, offset) or None
CUT=[('ahome',a_home,0,95,'cut',None),('amarket',a_market,95,164,'wipe',None),('arain',a_rain,164,201,'wipe',None),('abridge',a_bridge,201,275,'wipe',None),('asnow',a_snow,275,325,'wipe',None),('adont',a_dont,325,388,'wipe',None),('ahand',a_hand,388,441,'cut',None),('arch',s_arch,441,548,'wipe',('arch',0)),('asit',a_sit,548,611,'wipe',None),('moon',s_moon,611,679,'cut',('moon',63)),('door',s_door,679,760,'wipe',('door',0)),('agrin',a_grin,760,806,'cut',None),('door2',s_door,806,891,'cut',('door',127))]
SHOT={c[0]:(c[1],c[2],c[3],i) for i,c in enumerate(CUT)}
def frames(i): return CUT[i][3]-CUT[i][2]+(LAP if i+1<len(CUT) and CUT[i+1][4]=='wipe' else 0)
def cutlist(): return dict(lap=LAP,end=END,shots=[(c[0],c[2],c[3],c[4],*(c[5] or (c[0],0))) for c in CUT])
def build(nm):
    fn,a,b,i=SHOT[nm]; n=frames(i)-1; s=reset(); places.S=s; PH[0]=GP(a); g,lens=fn(n,lambda w:fr(T_[w])-a); camera(n,g,lens,2.8); setup(int(os.environ.get('SPP',24)),int(os.environ.get('PCT',125))); return s,n
def shoot(s,f,p): s.frame_set(f); s.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True); print('FRAME',p,flush=True)
if __name__=='__main__':
    out=os.environ.get('OUT','out'); os.makedirs(out,exist_ok=True)
    if os.environ.get('LIST'): [print(k,v[1:],v[2]-v[1]) for k,v in SHOT.items()]
    elif os.environ.get('FR'):                                         # job list "shot:frame"
        jobs=[q.split(':') for q in os.environ['FR'].split(',')]
        for nm in dict.fromkeys(q[0] for q in jobs): s,n=build(nm); [shoot(s,int(f),f'{out}/{nm}_{int(f):04d}.jpg') for k,f in jobs if k==nm]
    else:
        for q in sys.argv[1:]: nm,fs=q.split('@'); s,n=build(nm); [shoot(s,round(float(u)*n),f'{out}/{nm}_{round(float(u)*n):04d}.jpg') for u in fs.split('/')]
