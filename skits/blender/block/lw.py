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
SEQ=[('home',s_home,None),('market',s_market,'past'),('rain',s_rain,'through'),('bridge',s_bridge,'over1'),('snow',s_snow,'over2'),('dont',s_dont,'dont'),('arch',s_arch,'street0'),('moon',s_moon,'moon0'),('door',s_door,'know1')]
ST=[0]+[fr(T_[k])-7 for _,_,k in SEQ[1:]]                              # every place is there a moment before its words
SHOT={}
for i,(nm,fn,_) in enumerate(SEQ): SHOT[nm]=(fn,ST[i],(ST[i+1] if i+1<len(SEQ) else END),i)
def build(nm):
    """A shot runs LAP frames past its cut, under the next one. Local frame 0 is its first film frame"""
    fn,a,b,i=SHOT[nm]; n=b-a+(LAP if i+1<len(SEQ) else 0)-1; s=reset(); places.S=s; PH[0]=GP(a); g,lens=fn(n,lambda w:fr(T_[w])-a); camera(n,g,lens,2.8); setup(int(os.environ.get('SPP',24)),int(os.environ.get('PCT',125))); return s,n
def shoot(s,f,p): s.frame_set(f); s.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True); print('FRAME',p,flush=True)
if __name__=='__main__':
    out=os.environ.get('OUT','out'); os.makedirs(out,exist_ok=True)
    if os.environ.get('LIST'): [print(k,v[1:],v[2]-v[1]) for k,v in SHOT.items()]
    elif os.environ.get('FR'):                                         # job list "shot:frame"
        jobs=[q.split(':') for q in os.environ['FR'].split(',')]
        for nm in dict.fromkeys(q[0] for q in jobs): s,n=build(nm); [shoot(s,int(f),f'{out}/{nm}_{int(f):04d}.jpg') for k,f in jobs if k==nm]
    else:
        for q in sys.argv[1:]: nm,fs=q.split('@'); s,n=build(nm); [shoot(s,round(float(u)*n),f'{out}/{nm}_{round(float(u)*n):04d}.jpg') for u in fs.split('/')]
