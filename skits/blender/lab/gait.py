"""Walks made for these bodies (short legs, wide shoulders), not taken from a person: a walk is a set of numbers, GAITS below.
One cycle = two steps. The body rides over the standing leg: down just after a foot lands, up when it stands straight, hips and shoulders turn against each other, arms and head follow late."""
import math,numpy as np
import rig2 as r
TAU=2*math.pi
#        n: frames per cycle at 24, S: length of a cycle, duty: how long a foot stands, dn: knees, bob: up and down, sway: over the standing leg, roll/yaw: hips, tw: shoulders against them
#        lean: body forward, arm: swing, fwd: arms more in front, el/elx: elbow bend and extra when in front, out: arms away, lift: foot, toe/heel: roll of the foot, nod: head, turn: feet outwards
BASE=dict(n=23,S=2.5,duty=.60,dn=.0,bob=.11,sway=.13,roll=5,yaw=9,tw=11,lean=4,arm=48,fwd=3,el=12,elx=24,out=7,lift=.20,toe=20,heel=42,nod=3,turn=7,hd=0,wide=.92,shift=.03,late=.05)
GAITS=dict(
 Walk={},                                                                                                   # going somewhere, in a good mood
 Proud=dict(n=27,S=2.2,bob=.12,sway=.17,roll=6,yaw=11,tw=13,lean=-4,arm=36,elx=34,out=13,lift=.28,hd=-5,nod=4),      # chest out
 Sad=dict(n=34,S=1.45,duty=.68,dn=.10,bob=.045,sway=.15,roll=4,yaw=5,tw=5,lean=13,arm=11,fwd=8,el=8,elx=6,out=2,lift=.07,toe=8,heel=26,hd=16,nod=4),
 Hurry=dict(n=15,S=2.35,duty=.54,dn=.09,bob=.07,sway=.07,roll=4,yaw=12,tw=15,lean=12,arm=40,el=62,elx=22,out=9,lift=.24,toe=16,heel=50,nod=2,hd=-6),
 Sneak=dict(n=40,S=1.7,duty=.66,dn=.26,bob=.07,sway=.18,roll=5,yaw=6,tw=6,lean=20,arm=10,fwd=42,el=70,elx=10,out=14,lift=.46,toe=-14,heel=30,hd=-12,nod=5),
 March=dict(n=22,S=1.9,duty=.58,dn=.02,bob=.10,sway=.10,roll=3,yaw=6,tw=8,lean=-3,arm=44,el=10,elx=60,out=9,lift=.62,toe=8,heel=34,hd=-3),
 Kid=dict(n=16,S=1.75,duty=.56,dn=.05,bob=.15,sway=.12,roll=7,yaw=12,tw=14,lean=3,arm=38,el=20,elx=30,out=18,lift=.30,toe=16,heel=46,nod=6,hd=-2),
 Run=dict(n=14,S=4.0,duty=.36,dn=.13,bob=-.15,sway=.05,roll=5,yaw=13,tw=17,lean=15,arm=50,el=82,elx=16,out=9,lift=.55,toe=6,heel=62,nod=3,hd=-9))
if r.BLOCK:                                                                                                  # solid blocks with long legs: big straight steps, arms like pendulums
 BASE.update(n=24,S=3.0,duty=.56,bob=.15,sway=.10,roll=4,yaw=10,tw=12,lean=3,arm=60,fwd=2,el=5,elx=13,out=3,lift=.14,toe=20,heel=40,nod=2,turn=2,wide=1.0)
 GAITS.update(Big=dict(stiff=1,shift=.10,S=3.2,n=24,duty=.53,toe=18,heel=34,lift=.03,bob=.05,arm=56,el=2,elx=5,out=5,lean=1,sway=.07,roll=3,yaw=7,tw=9,nod=1),Mid=dict(stiff=1,shift=.06,S=2.8,n=24,duty=.53,toe=18,heel=28,lift=.03,bob=.05,arm=50,el=2,elx=5,out=5,lean=1,sway=.07,roll=3,yaw=7,tw=9,nod=1))
 GAITS['Run'].update(S=4.8,n=14,lean=13,arm=62,el=62,elx=14,out=4,bob=-.18,dn=.06,lift=.50)
 if r.DZ: GAITS['Run'].update(S=6.2,n=15,dn=.08); GAITS.update(Big=dict(shift=.02,S=4.7,n=27,arm=62,lift=.2,heel=30,el=4,elx=9,lean=2))
def _sm(a,s,n):
    """soft in a circle"""
    k=np.exp(-(np.arange(-n//2,n//2+1)/s)**2/2); k/=k.sum(); return np.array([sum(a[(i+j-n//2)%n]*k[j] for j in range(len(k))) for i in range(n)])
def _hm(xs,ys,x):
    """smooth curve through points, no overshoot; x between 0 and 1"""
    xs=np.asarray(xs,float); ys=np.asarray(ys,float); d=np.diff(ys)/np.diff(xs); m=np.zeros(len(xs)); m[0]=d[0]; m[-1]=d[-1]
    for i in range(1,len(xs)-1): m[i]=0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    i=min(len(xs)-2,max(0,int(np.searchsorted(xs,x,'right'))-1)); h=xs[i+1]-xs[i]; t=(x-xs[i])/h; return ys[i]*(2*t**3-3*t*t+1)+h*m[i]*(t**3-2*t*t+t)+ys[i+1]*(3*t*t-2*t**3)+h*m[i+1]*(t**3-t*t)
def make(nm):
    g=dict(BASE,**GAITS[nm]); n=g['n']; du=g['duty']; S=g['S']; I=r.I; Lg=r.G1+r.G2; ax=r.ax; qm=r.qm; qr=r.qr
    def foot(p):
        """p: 0 = heel lands. -> place of the ball (y, forward is minus), height of the sole, pitch (plus = toes up)"""
        half=S*du/2; c0=-.36+g['shift']
        if p<du:
            u=p/du; y=-half+S*p; pt=_hm([0,.14,.52,1],[g['toe'],0,0,-g['heel']],u); return y+c0,0.,pt
        u=(p-du)/(1-du); y=half-(_hm([0,.25,.55,.85,1],[0,.16,.60,.97,1.0],u))*2*half; z=g['lift']*_hm([0,.30,.62,.9,1],[0,1,.55,.12,0],u); pt=_hm([0,.25,.62,1],[-g['heel'],-g['heel']*.75,g['toe']*.55,g['toe']],u); return y+c0,z,pt
    T={k:[] for k in 'LR'}
    for i in range(n):
        for k,o in(('R',0.),('L',.5)):
            y,z,pt=foot((i/n+o)%1); q=qm(ax((0,0,1),r.SG[k]*g['turn']),ax((1,0,0),-pt)); b=qr(q,r.BALL); h=qr(q,r.HEEL); T[k].append((np.array([r.SG[k]*r.HX*g['wide']-b[0],y-b[1],z-min(b[2],h[2])]),q))
    ph=np.arange(n)/n; sx=g['sway']*_sm(np.where((ph-.03)%1<.5,1.,-1.),n*.085,n); sx=sx/max(1e-6,abs(sx).max())*g['sway']
    c2=lambda f0: np.cos(2*TAU*(ph-f0))
    zd=-g['dn']-abs(g['bob'])/2+g['bob']/2*c2(.355 if g['bob']>0 else .18)
    hz=[]; 
    for i in range(n):                                                                                       # never longer than the legs
        m=9.
        for k in'LR':
            a=T[k][i][0]; st=((i/n+(0 if k=='R' else .5))%1)<du*.97
            if st: rr=Lg*(.999 if g.get('stiff') else .992); dh=math.hypot(a[0]-r.SG[k]*r.HX-sx[i],a[1]); m=min(m,a[2]+math.sqrt(max(.01,rr*rr-dh*dh))-r.HZ)
        hz.append(m)
    hz=np.array(hz); z=np.minimum(zd,hz) if not g.get('stiff') else hz; z=_sm(np.minimum(z,_sm(z,n*.03,n)),n*.035,n) if not g.get('stiff') else _sm(z,n*.02,n)
    la=g['late']; Q=np.zeros((n+1,len(r.JO),4)); H=np.zeros((n+1,3)); sn=lambda i,l=0.: math.sin(TAU*(i/n-l)); cs=lambda i,l=0.: math.cos(TAU*(i/n-l)); 
    for i in range(n):
        # at i=0 the right foot lands: right hip in front, left arm in front
        yw=g['yaw']*cs(i,.02); rl=g['roll']*sn(i,.0+.03); hp=qm(ax((0,0,1),yw),qm(ax((0,1,0),rl),ax((1,0,0),g['lean']*.25)))      # yaw plus: right side forward
        bobv=math.sin(2*TAU*(i/n-.355-.10)); tw=-g['tw']*cs(i,.02+la*.6); cr=-g['roll']*.55*sn(i,.03+la); ch=qm(ax((0,0,1),tw),qm(ax((0,1,0),cr),ax((1,0,0),g['lean']+g['nod']*.5*bobv)))
        hd=qm(ax((0,0,1),tw*.18),qm(ax((0,1,0),-cr*.35),ax((1,0,0),g['hd']*1.0+g['lean']*.25+g['nod']*math.sin(2*TAU*(i/n-.355-.17))))); q={'hips':hp,'sp1':r.slerp(hp,ch,.35),'sp2':r.slerp(hp,ch,.7),'chest':ch,'neck':r.slerp(ch,hd,.5),'head':hd}
        for k,s in r.SG.items():
            c=lambda l: -s*cs(i,l)                                                                           # +1: this arm in front
            a=c(.02+la); R1=ax((0,1,0),90*s); u=.5+.5*c(.02+la*2.2); w=.5+.5*c(.02+la*3.4); sh=qm(ax((0,0,1),tw*.35),ax((1,0,0),g['lean']*.3))
            q['cl'+k]=qm(ch,qm(ax((0,0,1),s*a*6),ax((0,1,0),-s*(1.5+2.*bobv)))); up=qm(sh,qm(ax((0,1,0),-s*g['out']),ax((1,0,0),-(g['fwd']+g['arm']*(a*.5+.5)*1.15-g['arm']*.62)))); fo=qm(up,qm(ax((0,0,1),s*10*u),ax((1,0,0),-(g['el']+g['elx']*u*u)))); q['ua'+k]=qm(up,R1); q['fa'+k]=qm(fo,R1); q['ha'+k]=qm(qm(fo,ax((1,0,0),10*(1-2*w))),R1)
        h=np.array([sx[i],0.,z[i]]); p0=np.array([0,0,r.HZ])+h
        for k,s in r.SG.items():
            A=p0+qr(hp,(s*r.HX,0,0)); a,qf=T[k][i]; d=a-A; L=np.linalg.norm(d); K,E=r.ik(A,a,r.G1,r.G2,A+d*.5+np.array([s*.10,-1.,.0])); q['th'+k]=qm(r.between(np.array([0,0,-1.]),K-A),ax((0,0,1),s*g['turn']*.6)); q['sn'+k]=qm(r.between(np.array([0,0,-1.]),E-K),ax((0,0,1),s*g['turn']*.8)); q['ft'+k]=qf; p=((i/n+(0 if k=='R' else .5))%1)/du; q['to'+k]=r.slerp(qf,ax((0,0,1),s*g['turn']),min(1,max(0,(p-.55)/.3))*.75) if p<1 else r.slerp(ax((0,0,1),s*g['turn']),qf,min(1,.25+(p-1)*3))
        Q[i]=[q[j] for j in r.JO]; H[i]=h
    Q[n]=Q[0]; H[n]=H[0]; r._C[nm]=(Q,H); r._S[nm]=(S,int(round(n*.33))); r._G[nm]=g; return Q,H
