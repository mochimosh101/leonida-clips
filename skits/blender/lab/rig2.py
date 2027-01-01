"""Rig 2: one bending body on a real skeleton, moved by recorded clips, with feet that stay planted and hands that reach things.
body() keeps the old joint names (shL, elL, hdL, hpL, knL ...), so act()/pose() still work; ftL/toL (ankle, toes) are new. Mo() is the new way to move somebody.
Clips: moves/ual.npz (Quaternius Universal Animation Library, CC0) and moves/cmu.npz (CMU motion capture, free for any use)."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np
from mathutils import Quaternion,Euler
import people as _pe,kit
from people import *
from people import softbox as _sb
HERE_=os.path.dirname(os.path.abspath(__file__))
SX,SZ,L1,L2=1.17,3.70,.88,.80          # shoulder, upper arm, forearm
HX,HZ,G1,G2,AZ=.46,2.15,1.02,.90,.23   # hip joint, thigh, shin, ankle height
BODY_=os.environ.get('BODY','soft'); BLOCK=BODY_!='soft'      # solid Roblox blocks: small head, wide square arms, long square legs
HS=1.; DZ=0.
if BLOCK: SX,SZ,L1,L2=1.43,3.72,.93,.72; HX,HZ,G1,G2,AZ=.49,2.12,.99,.88,.25; HS=.80
FILM=BODY_=='film'                                                                # the movie Roblox body, see film.py
if FILM: SX,SZ,L1,L2=1.51,3.52,.52,.72; HX,HZ,G1,G2,AZ=.5,2.,.98,1.02,0.; HS=1.
if BODY_=='tall': DZ=.86; HZ+=DZ; G1+=.44; G2+=.42; L1+=.08; L2+=.08; HS=.76      # the same blocks on legs as long as a grown-up's
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
# ------------------------------------------------------------------ body
def wt_torso(v):
    if DZ: v=Vector((v.x,v.y,v.z-DZ))
    if v.z<2.42 and v.y<-.44: t=ss(2.42,1.75,v.z)*.90*(1-.42*ss(1.75,1.15,v.z)); r=ss(-.42,.42,v.x); u=ss(2.42,2.0,v.z); return dict(torso=(1-u)*.25,hip=1-t-(1-u)*.25*(1-t),hpR=t*r,hpL=t*(1-r))
    w=ss(2.05,3.15,v.z); return dict(torso=w,hip=1-w)
def wt_arm(k):
    def g(v): w=ss(SZ-L1+.25,SZ-L1-.25,v.z); c=.55*ss(SZ-.05,SZ+.34,v.z)*ss(SX+.22,SX-.30,abs(v.x)); return {'sh'+k:(1-w)*(1-c),'el'+k:w,'torso':(1-w)*c}   # the top of the sleeve stays with the shoulder
    return g
def wt_leg(k):
    kz=HZ-G1
    def g(v): w=ss(kz+.24,kz-.24,v.z); return {'hp'+k:1-w,'kn'+k:w}
    return g
def wt_foot(k):
    def g(v): w=ss(-.30,-.52,v.y); return {'ft'+k:1-w,'to'+k:w}
    return g
def skin(o,J,fn):
    """Hang a mesh on the skeleton: fn(vertex at rest) -> {joint: weight}"""
    bpy.context.view_layer.update(); M=J['root'].matrix_world.inverted()@o.matrix_world; me=o.data.copy(); me.transform(M)
    if len(me.vertices)<400 and max(o.dimensions)>.6:                 # long plain pieces need points in between, or they cut through the bend
        bm=bmesh.new(); bm.from_mesh(me); e=[q for q in bm.edges if q.calc_length()>.3]; bmesh.ops.subdivide_edges(bm,edges=e,cuts=7,use_grid_fill=True); bm.to_mesh(me); bm.free()
    o.data=me; o.parent=J['root']; o.matrix_parent_inverse=Matrix(); o.matrix_basis=Matrix(); G={}
    for v in me.vertices:
        for b,w in fn(v.co).items():
            if w>.001:
                if b not in G: G[b]=o.vertex_groups.new(name=b)
                G[b].add((v.index,),w,'REPLACE')
    m=o.modifiers.new('rig','ARMATURE'); m.object=J['arm']; m.use_deform_preserve_volume=True; o.modifiers.move(len(o.modifiers)-1,0); return o
def tube_(rings,m,k=36,wr=None):
    """rings: (z, x centre, y centre, half width, half depth, squareness); closed at both ends"""
    vs=[];fs=[]
    for z,cx,cy,a,b,e in rings:
        for i in range(k):
            t=2*math.pi*i/k; c,s=math.cos(t),math.sin(t); x=a*abs(c)**(2/e)*(1 if c>=0 else -1); y=b*abs(s)**(2/e)*(1 if s>=0 else -1); q=1+(wr(z,t) if wr else 0); vs.append((cx+x*q,cy+y*q,z))
    n=len(rings)
    for j in range(n-1):
        for i in range(k): a=j*k+i; b=j*k+(i+1)%k; fs.append((a,b,b+k,a+k))
    fs.append(tuple(reversed(range(k)))); fs.append(tuple(range((n-1)*k,n*k))); me=bpy.data.meshes.new('skin'); me.from_pydata(vs,[],fs); me.materials.append(m); [setattr(f,'use_smooth',True) for f in me.polygons]; me.update(); return link(bpy.data.objects.new('skin',me))
def prof(pts,z0,z1,n,top=0,bot=0,e=4.2):
    """Rings between two heights; pts: (z,x,y,half width,half depth); rounded over top / bot"""
    P=sorted(pts); out=[]
    for i in range(n+1):
        z=z0+(z1-z0)*i/n; j=max(0,min(len(P)-2,sum(z>=p[0] for p in P)-1)); u=ss(0,1,(z-P[j][0])/(P[j+1][0]-P[j][0])) if P[j+1][0]>P[j][0] else 0; x,y,a,b=[P[j][q]+(P[j+1][q]-P[j][q])*u for q in(1,2,3,4)]
        for hh,d in((top,z1-z),(bot,z-z0)):
            if hh and d<hh: s=math.sqrt(max(.0,1-(1-d/hh)**2)); a-=hh*(1-s)*.8; b-=hh*(1-s)*.8
        out.append((z,x,y,max(.02,a),max(.02,b),e))
    return out
def limbs(J,mt,ms,ml,mskin,bare):
    """The block body: every part a clean box with small round edges; elbows and knees bend in a short stretch"""
    root=J['root']; T=lambda a,b,q,e_=.07:prof([(a,)+q,(b,)+q],a,b,34,e_,e_,11)
    skin(tube_(T(2.10+DZ,4.04+DZ,(0,0,.98,.50)),mt,56),J,wt_torso); skin(tube_(T(1.96+DZ,2.30+DZ,(0,0,.965,.485)),ml,56),J,lambda v:dict(hip=1)); skin(lathe([(.34,3.85+DZ),(.32,4.16+DZ)],mskin,(0,0,0),root,seg=24),J,lambda v:dict(torso=1))
    def two(z0,a,b,w=.13 if not DZ else .20): return lambda v:(lambda t:{a:1-t,b:t})(ss(z0+w,z0-w,v.z))
    for s,k in((-1,'L'),(1,'R')):
        x=s*SX; Z=SZ+DZ; w=Z-L1-L2; skin(tube_(T(w+.16,Z+.32,(x,0,.435,.46)),ms,48),J,two(Z-L1,'sh'+k,'el'+k))
        if not bare: skin(tube_(T(w+.12,w+.36,(x,0,.465,.49),.05),ms,48),J,lambda v,k=k:{'el'+k:1})
        J['fg'+k]=hand(J['hd'+k],k,mskin); [bpy.data.objects.remove(o) for o in list(J['hd'+k].children_recursive) if o.type=='MESH']; softbox((.80,.86,.62),mskin,(0,0,-.17 if not DZ else -.33),J['hd'+k],.15,None,cuts=8)
        x=s*HX; J['leg'+k]=skin(tube_(T(AZ-.05,HZ+.02,(x,0,.475,.48)),ml,48),J,two(HZ-G1,'hp'+k,'kn'+k))
        ft=J['ft'+k]; skin(softbox((.97,1.20,.42),leather,(0,-.10,-.02),ft,.13,None),J,wt_foot(k)); skin(softbox((1.0,1.24,.13),_pe.solem,(0,-.10,-.185),ft,.05,None,cuts=11),J,wt_foot(k))
def body(name,mt,ms,ml,mskin,p=None,barry=False):
    root=empty(name,p=p); hip=empty('hip',(0,0,2+DZ),root); to=empty('torso',(0,0,0),hip); head=empty('head',(0,0,2),to); J=dict(root=root,hip=hip,torso=to,head=head); bare=ms==mskin
    for s,k in((-1,'L'),(1,'R')):
        sh=empty('sh'+k,(s*SX,0,SZ-2),to); el=empty('el'+k,(0,0,-L1),sh); hd=empty('hd'+k,(0,0,-L2),el); hp=empty('hp'+k,(s*HX,0,HZ-2-DZ),hip); kn=empty('kn'+k,(0,0,-G1),hp); ft=empty('ft'+k,(0,0,-G2),kn); tt=empty('to'+k,(0,-.42,-.15),ft); J.update({'sh'+k:sh,'el'+k:el,'hd'+k:hd,'hp'+k:hp,'kn'+k:kn,'ft'+k:ft,'to'+k:tt})
    bpy.context.view_layer.update(); A_=bpy.data.armatures.new('rig'); arm=link(bpy.data.objects.new('rig',A_),root); arm.hide_render=True; J['arm']=arm; bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT'); W=root.matrix_world.inverted()
    for n,o in list(J.items()):
        if n in('root','arm'): continue
        b=A_.edit_bones.new(n); q=(W@o.matrix_world).translation; b.head=q; b.tail=q+Vector((0,.3,0)); b.roll=0
    bpy.ops.object.mode_set(mode='OBJECT')
    for n,b in arm.pose.bones.items(): c=b.constraints.new('COPY_TRANSFORMS'); c.target=J[n]
    if BLOCK:
        limbs(J,mt,ms,ml,mskin,bare); head.scale=(HS,)*3
        for k in'LR': shape(J['fg'+k],'relax',1)
        J['mats']=[mt,ml,ms]; return J
    fold=lambda k0,a: (lambda z,t:a*math.sin(15*z+1.7*math.sin(2*t+k0))*(.35+.65*math.exp(-((z-(SZ-L1))/.35)**2)))
    chest=[(1.95,0,0,.86,.47),(2.35,0,0,.86,.47),(3.0,0,-.01,.95,.52),(3.42,0,0,1.0,.53),(3.68,0,0,1.10,.52),(3.88,0,.0,1.06,.48),(4.03,0,0,.84,.42)]
    skin(tube_(prof(chest,1.98,4.03,40,.24,.05,5),mt,48,lambda z,t:.012*ss(2.9,2.2,z)*math.sin(16*z+2*math.sin(2*t))),J,wt_torso); skin(tube_(prof([(1.72,0,0,.84,.46),(1.95,0,0,.88,.49),(2.3,0,0,.85,.46)],1.72,2.14,14,.03,.18,5),ml,48),J,lambda v:dict(hip=1)); skin(lathe([(.34,3.85),(.32,4.16)],mskin,(0,0,0),root,seg=24),J,lambda v:dict(torso=1))
    for s,k in((-1,'L'),(1,'R')):
        x=s*SX; w=SZ-L1-L2; a0=[(w,x,0,.275,.285),(w+.3,x,0,.295,.305),(SZ-L1,x,0,.30,.315),(SZ-.35,x,0,.325,.35),(SZ-.05,x-s*.01,0,.34,.375),(SZ+.18,x-s*.05,0,.315,.36),(SZ+.32,x-s*.12,0,.24,.30)]
        skin(tube_(prof(a0,w-.02,SZ+.32,40,.22,.05,3.0),ms,30,None if bare else fold(s,.024)),J,wt_arm(k))
        if not bare: skin(tube_(prof([(w-.06,x,0,.335,.345),(w+.16,x,0,.335,.345)],w-.06,w+.14,8,.05,.05,3.4),ms,30),J,lambda v,k=k:{'el'+k:1})
        J['fg'+k]=hand(J['hd'+k],k,mskin); pl=J['fg'+k]['f'][0][0].parent; pl.scale=(.90,.80,.92); pl.location=(0,0,.10)
        x=s*HX; l0=[(AZ,x,.0,.37,.38),(HZ-G1,x,0,.385,.41),(HZ-.35,x,0,.41,.45),(HZ+.1,x,0,.41,.45)]; kz=HZ-G1
        J['leg'+k]=skin(tube_(prof(l0,AZ-.05,HZ+.10,42,.22,.05,4),ml,30,lambda z,t:.028*math.sin(12*z+1.8*math.sin(2*t+s))*(.3+.7*math.exp(-((z-kz)/.35)**2)+.8*ss(.7,.25,z))),J,wt_leg(k))
        ft=J['ft'+k]; skin(softbox((.80,1.26,.40),leather,(0,-.18,-.02),ft,.19,None),J,wt_foot(k)); skin(softbox((.86,1.34,.13),_pe.solem,(0,-.18,-.17),ft,.06,None,cuts=11),J,wt_foot(k)); [box((.36,.05,.05),_pe.lacem,(0,-.46-.12*q,.165-.018*q),ft,.02,1) for q in range(2)]
    for k in'LR': shape(J['fg'+k],'relax',1)
    J['mats']=[mt,ml,ms]; return J
def fit(C):
    """After the clothes are on: everything on the torso and hips bends with the body"""
    J=C.J
    if BLOCK:                                                        # shorter skirts: the legs must show
        bpy.context.view_layer.update(); W=J['root'].matrix_world.inverted()
        for p_ in(J['torso'],J['hip']):
            for o in list(p_.children_recursive):
                if o.type=='MESH' and not any(m.type=='ARMATURE' for m in o.modifiers):
                    M=W@o.matrix_world; me=o.data.copy(); lo=min(((M@v.co).z for v in me.vertices),default=9)
                    if lo<1.7+DZ:
                        I_=M.inverted()
                        for v in me.vertices:
                            q=M@v.co
                            if q.z<2.1+DZ: q.z=2.1+DZ-(2.1+DZ-q.z)*.72; v.co=I_@q
                        o.data=me
    for p_ in(J['torso'],J['hip']):
        for o in list(p_.children):
            if o.type=='MESH' and o.location.y>.45 and max(o.dimensions)>.5: o.location.y+=.03
            if o.type=='MESH' and not any(m.type=='ARMATURE' for m in o.modifiers):
                skin(o,J,wt_torso)
                if min((v.co.z for v in o.data.vertices),default=9)<1.95+DZ and len(o.data.vertices)>60:       # aprons, coats, skirts: a knee pushes the cloth out instead of coming through
                    for k in'LR': m=o.modifiers.new('leg'+k,'SHRINKWRAP'); m.target=J['leg'+k]; m.wrap_method='NEAREST_SURFACEPOINT'; m.wrap_mode='OUTSIDE'; m.offset=.07; o.modifiers.move(len(o.modifiers)-1,1)
    return C
_mkb0=_pe.make_barry; _mkp0=_pe.make_pip
def make_barry():
    C=_mkb0(); J=C.J
    for o in list(J['torso'].children):
        if o.type=='MESH' and max((v.co.x for v in o.data.vertices),default=0)>1.0 and o.data.materials[0]==green: bpy.data.objects.remove(o)      # old flat belt
    lathe([(.79,1.36),(.80,1.46),(.70,1.57),(.42,1.66),(1e-4,1.69)],hair,(0,.02,0),J['head'],seg=28); w_=(1.0,.535,11) if BLOCK else (.90,.525,5); skin(tube_(prof([(2.02+DZ,0,0)+w_[:2],(2.22+DZ,0,0)+w_[:2]],2.02+DZ,2.20+DZ,6,.05,.05,w_[2]),green,48),J,wt_torso); return fit(C)
def install2():
    for q in list(sys.modules.values()):
        f=getattr(q,'__file__',None) or ''
        if getattr(q,'__name__','')=='rig2' or not isinstance(f,str) or os.path.dirname(os.path.abspath(f))!=HERE_: continue
        for nm in('body','make_barry'):
            if hasattr(q,nm) and nm not in(): setattr(q,nm,globals()[nm])
# ------------------------------------------------------------------ rotations as arrays (w,x,y,z)
def qm(a,b): w,x,y,z=np.moveaxis(a,-1,0); W,X,Y,Z=np.moveaxis(b,-1,0); return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
def qc(a): return a*np.array([1,-1,-1,-1.])
def qr(q,v): v=np.asarray(v,float); u=q[...,1:]; t=2*np.cross(u,v); return v+q[...,:1]*t+np.cross(u,t)
def ax(a,d): a=np.asarray(a,float); r=math.radians(d)/2; return np.array([math.cos(r),*(a/np.linalg.norm(a)*math.sin(r))])
def slerp(a,b,t):
    d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); d=np.abs(d).clip(0,1); o=np.arccos(d); s=np.sin(o); t=np.asarray(t,float); far=s>1e-3; s_=np.where(far,s,1); q=np.where(far,np.sin((1-t)*o)/s_*a+np.sin(t*o)/s_*b,(1-t)*a+t*b); return q/np.linalg.norm(q,axis=-1,keepdims=True)
def between(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); q=np.array([1+a@b,*np.cross(a,b)]); n=np.linalg.norm(q); return q/n if n>1e-6 else np.array([0,1.,0,0])
def m2q(R): return np.array([[*Matrix(r.tolist()).to_quaternion()] for r in R.reshape(-1,3,3)]).reshape(R.shape[:-2]+(4,))
JO=['hips','sp1','sp2','chest','neck','head']+[b+s for s in'RL' for b in('cl','ua','fa','ha','th','sn','ft','to')]; I={n:i for i,n in enumerate(JO)}
UP=[I[n] for n in JO if n not in('hips',) and n[:2] not in('th','sn','ft','to')]; ARM={k:[I[b+k] for b in('cl','ua','fa','ha')] for k in'LR'}
_C={}; _S={}; _G={}
def stand_():
    """A calm way to stand: the weight goes from one leg to the other, the hips tilt, the chest answers, it breathes. 480 frames, repeats"""
    n=480; Q=np.zeros((n+1,len(JO),4)); H=np.zeros((n+1,3)); t=np.arange(n+1)/n*2*math.pi; w=np.tanh(2.2*np.sin(2*t)+1.1*np.sin(5*t+1)); g=np.exp(-(np.arange(-20,21)/9.)**2); g/=g.sum(); w=np.convolve(np.r_[w[-21:-1],w,w[1:21]],g,'valid'); br=np.sin(8*t); tw=np.sin(3*t+.7)
    for i in range(n+1):
        a=w[i]; hp=qm(ax((0,1,0),(2. if BLOCK else 3.4)*a),ax((0,0,1),4*a+3*tw[i])); ch=qm(ax((0,1,0),-2.4*a),qm(ax((0,0,1),-3*a),ax((1,0,0),1.2+1.5*br[i]))); q={}
        for j in JO: q[j]=hp if j=='hips' else slerp(hp,ch,.35 if j=='sp1' else .7) if j in('sp1','sp2') else ch if j=='chest' else qm(ax((0,1,0),.9*a),ax((0,0,1),2*tw[i-14]))
        for k,s_ in SG.items():
            R1=ax((0,1,0),90*s_); cl=qm(ch,ax((0,1,0),-s_*(1.2*br[i]))); ua=qm(ch,qm(ax((0,1,0),-s_*(3 if BLOCK else 7)),ax((1,0,0),3+1.5*br[i-10]))); q['cl'+k]=cl; q['ua'+k]=qm(ua,R1); q['fa'+k]=qm(qm(ua,ax((1,0,0),-15-2*br[i-16])),R1); q['ha'+k]=qm(qm(ua,ax((1,0,0),-19)),R1)
            ft=ax((0,0,1),s_*(3 if BLOCK else 9)) if not FILM else ax((0,0,1),s_*2); q['th'+k]=q['sn'+k]=ft; q['ft'+k]=q['to'+k]=ft
        Q[i]=[q[j] for j in JO]; H[i]=(.08*a,.0,-.010-.004*br[i]) if BLOCK else (.17*a,.0,-.035-.012*br[i])
    return Q,H
def clip(nm):
    if nm=='Stand' and nm not in _C: _C[nm]=stand_()
    if nm not in _C:
        import gait
        if FILM and nm in film.GF: film.make(nm)
        elif nm in gait.GAITS: gait.make(nm)
    if nm not in _C:
        for f in('ual','cmu'):
            z=np.load(f'{HERE_}/moves/{f}.npz')
            if 'Q_'+nm in z: Q=m2q(z['Q_'+nm][:,:len(JO)].astype(float)); H=z['H_'+nm].astype(float); _C[nm]=(Q,(H-np.array([0,.05,.917]) if f=='ual' else H-np.array([H[0][0],H[0][1],.917]))*HZ/.932); break
        else: raise KeyError(nm)
    return _C[nm]
def samp(nm,t,loop):
    Q,H=clip(nm); n=len(Q); t=t%(n-1) if loop else max(0,min(n-1.001,t)); i=int(t); return slerp(Q[i],Q[min(i+1,n-1)],t-i),H[i]+(H[min(i+1,n-1)]-H[i])*(t-i)
SG=dict(L=-1,R=1); BALL=np.array([0,-.42,-AZ]) if not FILM else np.zeros(3); HEEL=np.array([0,.36,-AZ]) if not FILM else np.zeros(3); DN=np.array([0,0,-1.])
def ik(A,T,l1,l2,mid):
    """Where the elbow or knee goes so that the end lands on T"""
    d=T-A; r=np.linalg.norm(d); r_=min(max(r,abs(l1-l2)+.05),(l1+l2)*.9985); u=d/r; T=A+u*r_; a=(l1*l1-l2*l2+r_*r_)/(2*r_); h=math.sqrt(max(0,l1*l1-a*a)); p=mid-A; p=p-u*(p@u); n=np.linalg.norm(p); return A+u*a+(p/n if n>1e-5 else np.array([0,-1.,0]))*h,T
def palmq(k,fingers,palm):
    """Hand turn from where the fingers point and where the palm looks"""
    x=np.array(fingers,float)*SG[k]; x/=np.linalg.norm(x); z=-np.array(palm,float); z=z-x*(z@x); z/=np.linalg.norm(z); y=np.cross(z,x); return np.array([*Matrix(np.stack([x,y,z],1).tolist()).to_quaternion()])
def yawq(d): return ax((0,0,1),d)
def stretch(A,t,q,air):
    """A leg that is nearly straight becomes straight (the foot gives way by a few hundredths)"""
    d=t-A; l=np.linalg.norm(d); m=(G1+G2)*.9995-l
    if m<=0: return t
    a,b=((.045,.12) if DZ else (.11,.24)) if air else (.008,.03); r=t+d/l*m*(1-ss(a,b,m)); lo=min(qr(q,BALL)[2],qr(q,HEEL)[2]); r[2]=max(r[2],min(t[2],-lo)); return r
class Mo:
    """One person's movement for a whole shot. Times are frames; places are floor positions; yaw 0 looks at -y."""
    def __init__(s,C,n,at=(0,0),yaw=0,idle='Idle_Loop',rate=1.,abd=7): s.C,s.n,s.at,s.yaw0,s.abd=C,n,np.array(at,float),yaw,abd; s.L=[]; s.W=[]; s.T=[]; s.R=[]; s.K=[]; s.off=[]; s.add=[]; s.hh=[]; s.mod=None; s.path=None; s.up=None; s.L.append(dict(nm=idle,f0=-50,f1=9999,a=0,rate=rate,loop=True,bi=1,bo=1,mask=None))
    def play(s,nm,f0,f1=None,a=0,b=None,rate=1.,bi=8,bo=8,loop=False,mask=None,hips=1): # a,b: part of the clip
        N=len(clip(nm)[0]); b=N-1 if b is None else b; f1=f1 or f0+(b-a)/rate; s.L.append(dict(nm=nm,f0=f0,f1=f1,a=a,b=b,rate=rate,loop=loop,bi=bi,bo=bo,mask=mask,hips=hips)); return f1
    def walk(s,f0,pts,nm='Walk',f1=None,rate=1.,yaw_end=None): # pts: floor points after the current place
        s.W.append(dict(f0=f0,f1=f1,pts=pts,nm=nm,rate=rate)); s._cache=None; return s._plan(s.W[-1])
    def turn(s,f0,f1,yaw,to=None): s.T.append((f0,f1,yaw,to))
    def reach(s,k,ks,target,rot=None): s.R.append((k,ks,target,rot))      # ks: [(frame, 0..1)]; target(f) -> where the palm goes; rot(f): hand turn
    def look(s,ks): s.K=ks                                               # [(frame, point or None)]
    def nudge(s,j,ks): s.add.append((j,ks))                               # [(frame,(x,y,z) degrees)] on top, in the person's own directions
    def hip(s,ks): s.hh.append(ks)                                        # [(frame,(x,y,z))] extra hip movement
    # ---- walking path
    def _start(s,f):
        p,y=s.at.copy(),s.yaw0; ev=[(w['f0'],0,w) for w in s.W if w['f0']<f]+[(t[0],1,t) for t in s.T if t[0]<f]
        for _,k,e in sorted(ev,key=lambda q:q[0]):
            if k: y=e[2]; p=np.array(e[3],float) if e[3] is not None else p
            elif 'P' in e: p,y=e['P'][-1],e['Y'][-1]
        return p,y
    def _plan(s,w):
        p0,y0=s._start(w['f0']); P=[p0]+[np.array(q,float) for q in w['pts']]; E=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; c=[]
        d0=np.array([math.sin(math.radians(y0)),-math.cos(math.radians(y0))]); L_=np.linalg.norm(P[1]-P[0]); E[0]=P[1]-d0*L_*1.2 if len(P)>2 or True else E[0]
        for i in range(1,len(E)-2):
            for q in range(40): u=q/40; a,b,c_,d=E[i-1:i+3]; c.append(.5*((2*b)+(-a+c_)*u+(2*a-5*b+4*c_-d)*u*u+(-a+3*b-3*c_+d)*u**3))
        c.append(P[-1]); c=np.array(c); sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; D_=sl[-1]; st=stride(w['nm']); N=len(clip(w['nm'])[0])-1; ph0=w.get('ph',st[1]); cyc=max(.5,round((D_/st[0] if not w['f1'] or w['nm'] not in _G else math.sqrt(D_/st[0]*(w['f1']-w['f0'])/N*w['rate']))*2)/2); k=D_/(cyc*st[0]); T=int(round(cyc*N/w['rate']))+6; w['f1']=w['f0']+T if not w['f1'] else w['f1']; T=w['f1']-w['f0']; r=min((.42*N/w['rate']) if w['nm'] in _G else 8,T/3); w['r']=r; v=np.array([ss(0,1,min(1,(i+.5)/r,(T-i-.5)/r))*.92+.08*min(1,(i+.5)/2,(T-i-.5)/2) for i in range(T)]); v=v/v.sum(); q=np.r_[0,np.cumsum(v)]
        w['P']=np.stack([np.interp(q*D_,sl,c[:,a]) for a in(0,1)],-1); w['ph']=ph0+q*cyc*N; w['v']=np.r_[v,0]/v.max(); tg=np.gradient(c,axis=0); y=np.unwrap(np.arctan2(tg[:,0],-tg[:,1])); y=y+2*math.pi*round((math.radians(y0)-y[0])/(2*math.pi)); Y=np.interp(q*D_,sl,y); Y[0]=math.radians(y0); g=np.array([math.exp(-(i/4)**2) for i in range(-9,10)]); g/=g.sum(); Y=np.convolve(np.r_[[Y[0]]*9,Y,[Y[-1]]*9],g,'valid'); w['Y']=np.degrees(Y); print('walk',w['f0'],w['f1'],'dist %.1f steps %.1f stride x%.2f'%(D_,cyc*2,k)); return w['f1']
    def root(s,f):
        if s.path: return s.path(f)
        p,y=s._start(f)
        for w in s.W:
            if w['f0']<=f<=w['f1']: i=f-w['f0']; j=min(int(i),len(w['P'])-1); return w['P'][j],w['Y'][j]
        for a,b,yy,to in s.T:
            if a<=f<=b: p0,y0=s._start(a); u=ease((f-a)/(b-a)); return (p0+(np.array(to)-p0)*u if to is not None else p0),y0+(yy-y0)*u
        return p,y
    # ---- body pose before feet and hands
    def pose(s,f):
        Q=H=None
        for l in s.L:
            if not(l['f0']-1<=f and (f<=l['f1']+l['bo'] or not l['bo'])): continue
            t=l['a']+(f-l['f0'])*l['rate']
            if not l['loop']: t=min(t,l['b'])
            q,h=samp(l['nm'],t,l['loop'])
            if Q is None: Q,H=q.copy(),h.copy(); continue
            w=ease((f-l['f0'])/max(1,l['bi']))*(1-ease((f-l['f1'])/l['bo']) if l['bo'] else 1)
            if l['mask'] is None: Q=slerp(Q,q,w); H=H+(h*l['hips']-H)*w
            else:
                m=l['mask']; q=q if I['chest'] in m else qm(qm(Q[I['chest']],qc(q[I['chest']])),q); Q[m]=slerp(Q[m],q[m],w)
        for w in s.W:
            if w['f0']<=f<=w['f1']:
                i=int(f-w['f0']); q,h=samp(w['nm'],w['ph'][i],True); a=ease(w['v'][i]*1.15); Q=slerp(Q,q,a); H=H+(h-H)*a
        for w in s.W:                                       # setting off and stopping: weight over one foot first, lean into it, lean back to brake, settle
            if w['nm'] in _G and w['f0']-12<=f<=w['f1']+18:
                R_=w['r']; bl=lambda c,d: math.exp(-((f-c)/d)**2); a0=bl(w['f0']-2,4.); a1=bl(w['f0']+R_*.45,R_*.6); b0=bl(w['f1']-R_*.45,R_*.55); b1=bl(w['f1']+5,4.5); sd=1 if (w['ph'][0]/_G[w['nm']]['n'])%1<.5 else -1; k_=min(1,w['v'].max()); e=(-4*a0+8*a1-8*b0+4*b1)*k_
                H=H+np.array([.11*sd*a0,0,-.05*a0-.05*b1]); r=ax((1,0,0),e); z_=np.array([1.,0,0,0])
                for i,n_ in enumerate(JO):
                    if n_[:2] in('sp','ch','ne','cl','ua','fa','ha') or n_=='head': Q[i]=qm(slerp(z_,r,dict(sp1=.35,sp2=.7,head=.45).get(n_,1.)),Q[i])
        for k,g in SG.items():                              # arms a little away from the wide body
            d=qr(Q[I['ua'+k]],(g,0,0)); a=(s.abd if not any(w['nm'] in _G and w['f0']<=f<=w['f1'] for w in s.W) else 0)*max(0,-d[2]); r=ax((0,1,0),-g*a); [Q.__setitem__(I[b+k],qm(r,Q[I[b+k]])) for b in('ua','fa','ha')]
        for j,ks in s.add:
            e=track(ks,f); r=qm(qm(ax((0,0,1),e[2]),ax((0,1,0),e[1])),ax((1,0,0),e[0])); g={'spine':['sp1','sp2','chest','neck','head']+[b+k for k in'LR' for b in('cl','ua','fa','ha')],'hips':JO,'head':['head'],'neck':['neck','head']}.get(j) or {'arm':['ua','fa','ha'],'fore':['fa','ha'],'hand':['ha'],'leg':['th','sn','ft','to'],'shin':['sn','ft','to'],'foot':['ft','to'],'clav':['cl','ua','fa','ha']}[j[:-1]]
            for n in g: n=n if n in I else n+j[-1]; r_=r if n not in('sp1','sp2') or j!='spine' else slerp(np.array([1.,0,0,0]),r,.35 if n=='sp1' else .7); Q[I[n]]=qm(r_,Q[I[n]])
        for ks in s.hh: H=H+np.array(track(ks,f))
        return s.mod(f,Q,H) if s.mod else (Q,H)
    def fk(s,Q,H,x,y):
        q=yawq(y); Q=qm(np.broadcast_to(q,Q.shape),Q); P={}; P['p0']=np.array([x[0],x[1],HZ])+qr(q,H); g=lambda n:Q[I[n]]
        P['chest']=P['p0']+qr(g('hips'),(0,0,.35))+qr(g('sp1'),(0,0,.35))+qr(g('sp2'),(0,0,.3)); P['head']=P['chest']+qr(g('chest'),(0,0,.78))+qr(g('neck'),(0,0,.07))
        for k,a in SG.items():
            P['sh'+k]=P['chest']+qr(g('chest'),(a*.32,0,.50))+qr(g('cl'+k),(a*(SX-.32),0,.05)); P['el'+k]=P['sh'+k]+qr(g('ua'+k),(a*L1,0,0)); P['hd'+k]=P['el'+k]+qr(g('fa'+k),(a*L2,0,0))
            P['hp'+k]=P['p0']+qr(g('hips'),(a*HX,0,0)); P['kn'+k]=P['hp'+k]+qr(g('th'+k),(0,0,-G1)); P['ft'+k]=P['kn'+k]+qr(g('sn'+k),(0,0,-G2)); P['ball'+k]=P['ft'+k]+qr(g('ft'+k),BALL); P['heel'+k]=P['ft'+k]+qr(g('ft'+k),HEEL)
        return Q,P
    # ---- feet
    def feet(s,F):
        """Decide when each foot stands, and where. Walking: from the clip. Standing: a step is taken only when the body has moved off"""
        n=s.n; yw=lambda q:math.degrees(math.atan2(*(lambda v:(v[0],-v[1]))(qr(q,(0,-1,0))))); inwalk=lambda f:any(w['f0']<=f<=w['f1'] for w in s.W)
        D_={k:[(F[f][1]['ball'+k][:2].copy(),yw(F[f][0][I['ft'+k]])) for f in range(n+1)] for k in'LR'}; low={k:np.array([min(F[f][1]['ball'+k][2],F[f][1]['heel'+k][2]) for f in range(n+1)]) for k in'LR'}; s.lock={k:[None]*(n+1) for k in'LR'}; air=dict(L=None,R=None); st={k:(D_[k][0][0],D_[k][0][1]) for k in'LR'}; plan=dict(L=[],R=[]); cw={k:[False]*(n+1) for k in'LR'}
        for k in'LR':
            for f in range(n+1):
                w_=next((w for w in s.W if w['f0']<=f<=w['f1']),None); g_=_G.get(w_['nm']) if w_ else None
                if g_: cw[k][f]=(w_['ph'][int(f-w_['f0'])]/g_['n']+(0 if k=='R' else .5))%1<g_['duty']                 # our own walks know exactly when a foot stands
                elif w_: o='R' if k=='L' else 'L'; cw[k][f]=low[k][f]<.10 and low[k][f]<=low[o][f]+.14 or low[k][f]<low[o][f]-.02
        f=0; last=dict(L=-99,R=-99); s.steps=[]
        while f<=n:
            for k in'LR':
                o='R' if k=='L' else 'L'
                if air[k] is None:
                    s.lock[k][f]=st[k]
                    if inwalk(f):
                        if not cw[k][f] and (air[o] is None or any(w['f0']<=f<=w['f1'] and w['nm'] in _G and _G[w['nm']]['duty']<.5 for w in s.W)):
                            g=f+1
                            while g<=n and inwalk(g) and not cw[k][g]: g+=1
                            e=g
                            while e<n and inwalk(e+1) and cw[k][e+1]: e+=1
                            m=(g+e)//2 if inwalk(min(n,g)) else min(n,g+3); m=min(n,m); g=max(g,f+(5 if f else 1)); t=D_[k][m]; air[k]=(f,g,st[k],t,1)
                    else:
                        t=D_[k][min(n,f+9)]; d=np.linalg.norm(t[0]-st[k][0]); a=abs((t[1]-st[k][1]+180)%360-180); do=np.linalg.norm(D_[o][min(n,f+9)][0]-st[o][0]); ao=abs((D_[o][min(n,f+9)][1]-st[o][1]+180)%360-180)
                        if air[o] is None and (d>.30 or a>24) and d+a/60>=do+ao/60-.001: g=f+max(7,min(11,int(6+d*3.5))); air[k]=(f,g,st[k],D_[k][min(n,g+1)],0)
                else:
                    a,b,p,t,kind=air[k]; u=(f-a)/(b-a)
                    if u>=1: st[k]=t; s.steps.append((k,a,b)); air[k]=None; s.lock[k][f]=st[k]
                    else: s.lock[k][f]=('air',a,b,p,t,kind,u)
            f+=1
        return D_
    def solve(s):
        F=[]; 
        for f in range(s.n+1): Q,H=s.pose(f); x,y=s.root(f); F.append(s.fk(Q,H,x,y))
        s._soft(F)
        D_=s.feet(F); T=[]; dz=np.zeros(s.n+1); dxy=np.zeros((s.n+1,2))
        for f in range(s.n+1):
            Q,P=F[f]; t={}
            for k in'LR':
                l=s.lock[k][f]; qf=Q[I['ft'+k]]; y0=D_[k][f][1]
                if l[0] is None or not isinstance(l[0],str): p,yy=l; c=1.; z=None
                else:
                    _,a,b,p0,t0,kind,u=l; e=ease(u); c=0.
                    if kind: A,B=D_[k][a],D_[k][min(s.n,b)]; o0=p0[0]-A[0]; o1=t0[0]-B[0]; p=D_[k][f][0]+o0*(1-e)+o1*e; dy=lambda q:(q+180)%360-180; yy=y0+dy(p0[1]-A[1])*(1-e)+dy(t0[1]-B[1])*e
                    else: p=p0[0]+(t0[0]-p0[0])*e; yy=p0[1]+((t0[1]-p0[1]+180)%360-180)*e
                    z=(math.sin(math.pi*u)**.8*(.17+.08*np.linalg.norm(t0[0]-p0[0]))) if not kind else None
                q=qm(yawq((yy-y0+180)%360-180),qf); flat=yawq(yy)
                w=ease((s.w_walk(f)))
                if l[0] is not None and not isinstance(l[0],str): q=slerp(flat,q,w)
                elif not l[5]: q=qm(yawq(yy),ax((1,0,0),14*math.sin(math.pi*min(1,l[6]*1.3)))) 
                b,h=qr(q,BALL),qr(q,HEEL); lo=min(b[2],h[2]); zb=F[f][1]['ball'+k][2]; za=-lo if c or z is None and P['ft'+k][2]+lo<0 else (-lo+z if z is not None else P['ft'+k][2])
                a_=np.array([p[0]-b[0],p[1]-b[1],za]); t[k]=(a_,q)
            sup=[k for k in'LR' if not isinstance(s.lock[k][f][0],str)]
            if len(sup)==1 and s.w_walk(f)<.3: c_=(t[sup[0]][0][:2]-P['p0'][:2]); dxy[f]=c_*.30
            T.append(t)
        g=np.exp(-(np.arange(-8,9)/3.5)**2); g/=g.sum(); sm=lambda v:np.convolve(np.r_[[v[0]]*8,v,[v[-1]]*8],g,'valid'); dxy=np.stack([sm(dxy[:,0]),sm(dxy[:,1])],-1)
        for f in range(s.n+1):
            for k in'LR':
                A=F[f][1]['hp'+k]+np.array([*dxy[f],0]); t=T[f][k][0]; r=(G1+G2)*.99; h=np.linalg.norm(A[:2]-t[:2]); need=A[2]-(t[2]+math.sqrt(max(.01,r*r-h*h))); dz[f]=min(dz[f],-max(0,need))
        if BLOCK:                                                                       # block people stand on straight legs: the hips ride as high as the standing leg allows
            up_=np.zeros(s.n+1)
            for f in range(s.n+1):
                v=[]
                for k in'LR':
                    if isinstance(s.lock[k][f][0],str): continue
                    A=F[f][1]['hp'+k]+np.array([*dxy[f],0]); t=T[f][k][0]; r=(G1+G2)*.9995; h=np.linalg.norm(A[:2]-t[:2]); v.append(t[2]+math.sqrt(max(.01,r*r-h*h))-A[2])
                q_=min(v) if v else min(0,dz[f]); up_[f]=q_*(1-ss(.14,.28,q_)) if q_>0 else q_
            g1=np.exp(-(np.arange(-3,4)/1.1)**2/2); g1/=g1.sum(); u1=np.array([up_[max(0,i-1):i+2].min() for i in range(s.n+1)]); dz=np.convolve(np.r_[[u1[0]]*3,u1,[u1[-1]]*3],g1,'valid')
        else:
            lo_=np.array([dz[max(0,i-3):i+4].min() for i in range(s.n+1)]); dz=sm(lo_)
        tz=dict(L=0.,R=0.); s.out=[]; s.maxslip=0
        for f in range(s.n+1):
            Q,P=F[f]; Q=Q.copy(); mv=np.array([*dxy[f],dz[f]]); P={k:v+mv for k,v in P.items()}
            for k in'LR':
                a_,q=T[f][k]; a_=stretch(P['hp'+k],a_,q,isinstance(s.lock[k][f][0],str)) if BLOCK else a_; fw=qr(q,(0,-1,0))+qr(Q[I['hips']],(SG[k]*.12,-1,0)); fw[2]=0; mid=P['hp'+k]; ax_=a_-mid; ax_=ax_/np.linalg.norm(ax_); pf=P['kn'+k]-P['hp'+k]; pf=pf-ax_*(pf@ax_); K,E_=ik(P['hp'+k],a_,G1,G2,P['hp'+k]+ax_*.5+fw*.35+pf*.5+np.array([0,0,.12])); Q[I['sn'+k]]=qm(between(P['ft'+k]-P['kn'+k],E_-K),Q[I['sn'+k]]); Q[I['th'+k]]=qm(between(P['kn'+k]-P['hp'+k],K-P['hp'+k]),Q[I['th'+k]]); Q[I['ft'+k]]=q; P['kn'+k],P['ft'+k]=K,E_
                b=a_[2]+qr(q,BALL)[2]; tw=(1-ss(.02,.22,b))*.7*ss(.0,.25,qr(q,HEEL)[2]-qr(q,BALL)[2]); tz[k]+=max(-.22,min(.22,tw-tz[k])); Q[I['to'+k]]=slerp(q,yawq(math.degrees(math.atan2(*(lambda v:(v[0],-v[1]))(qr(q,(0,-1,0)))))),tz[k])
            s.out.append((Q,P))
        s._look(); [s._reach(*r) for r in s.R]; return s
    def _soft(s,F):
        """An arm that would whip round in one or two frames gets the time a real one needs: only there, the turn is spread over its neighbours"""
        g=np.exp(-(np.arange(-7,8)/2.1)**2/2); g/=g.sum(); ex=lambda v:np.concatenate([[v[0]]*7,v,[v[-1]]*7]); n=len(F)
        if n<6: return
        for k in'LR':
            X={j:np.array([F[f][0][I[j+k]] for f in range(n)]) for j in('ua','fa','ha')}; w=np.zeros(n)
            for j,q in X.items():
                for f in range(1,n):
                    if q[f]@q[f-1]<0: q[f]=-q[f]
                d=q[1:]-q[:-1]; a=np.zeros(n); a[1:-1]=np.degrees(2*np.linalg.norm(d[1:]-d[:-1],axis=1)); a[0]=a[1]; w=np.maximum(w,np.clip((a-9)/14,0,1))
            w=np.array([w[max(0,f-5):f+6].max() for f in range(n)]); w=np.convolve(ex(w),g,'valid')
            if w.max()<.01: continue
            for j,q in X.items():
                y=np.stack([np.convolve(ex(q)[:,c],g,'valid') for c in range(4)],-1); y=q+(y-q)*w[:,None]; y/=np.linalg.norm(y,axis=1)[:,None]
                for f in range(n): F[f][0][I[j+k]]=y[f]
        s.out=F
        for f in range(n): s._refk(f)
    def w_walk(s,f):
        for w in s.W:
            if w['f0']<=f<=w['f1']: return w['v'][int(f-w['f0'])]
        return 0
    def _up(s,f,r,g=(.35,.7,1)):
        """Turn the upper body by r (world), spread along the spine"""
        Q,P=s.out[f]; o=dict(P); e=np.array([1.,0,0,0]); Q[I['sp1']]=qm(slerp(e,r,g[0]),Q[I['sp1']]); Q[I['sp2']]=qm(slerp(e,r,g[1]),Q[I['sp2']]); [Q.__setitem__(i,qm(slerp(e,r,g[2]),Q[i])) for i in UP if JO[i] not in('sp1','sp2')]; s._refk(f)
    def _refk(s,f):
        Q,P=s.out[f]; g=lambda n:Q[I[n]]; P['chest']=P['p0']+qr(g('hips'),(0,0,.35))+qr(g('sp1'),(0,0,.35))+qr(g('sp2'),(0,0,.3)); P['head']=P['chest']+qr(g('chest'),(0,0,.78))+qr(g('neck'),(0,0,.07))
        for k,a in SG.items(): P['sh'+k]=P['chest']+qr(g('chest'),(a*.32,0,.50))+qr(g('cl'+k),(a*(SX-.32),0,.05)); P['el'+k]=P['sh'+k]+qr(g('ua'+k),(a*L1,0,0)); P['hd'+k]=P['el'+k]+qr(g('fa'+k),(a*L2,0,0))
    def _look(s):
        """Head and a little of the chest follow what they look at, eyes and head first, like a spring"""
        if not s.K: return
        a=v=np.zeros(3); 
        for f in range(s.n+1):
            i=max([0]+[j for j,(q,_) in enumerate(s.K) if q<=f]); t=s.K[i][1]; Q,P=s.out[f]; w=1. if t is not None and f>=s.K[i][0] else 0.; e=np.zeros(3)
            if w:
                tt=np.array(t(f) if callable(t) else t,float); d=qr(qc(Q[I['chest']]),tt-P['head']-np.array([0,0,.75])); yy=math.degrees(math.atan2(d[0],-d[1])); pp=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))); e=np.array([max(-75,min(75,yy)),max(-24,min(38,pp)),1.])
            v=v+(e-a)*.10-v*.52; a=a+v; w=max(0,min(1,a[2])); q=qm(yawq(a[0]*.8),ax((1,0,0),-a[1])); c=Q[I['chest']].copy(); Q[I['head']]=slerp(Q[I['head']],qm(qm(c,yawq(a[0]*.18)),q),w); Q[I['neck']]=slerp(Q[I['neck']],qm(c,slerp(np.array([1.,0,0,0]),q,.5)),w)
    def grip(s,k): return np.array([SG[k]*(.30 if BLOCK else .40),0,-.18 if BLOCK else -.20])
    def _reach(s,k,ks,target,rot):
        for f in range(s.n+1):
            w=track(ks,f)
            if w<=.001: continue
            T=np.array(target(f) if callable(target) else target,float); Q,P=s.out[f]
            for _ in range(3):
                qh=Q[I['ha'+k]]; r=(rot(f) if callable(rot) else rot) if rot is not None else None; qt=slerp(qh,r,w) if r is not None else qh; W=T-qr(qt,s.grip(k)); d=np.linalg.norm(W-P['sh'+k])-(L1+L2)*.97
                if d<=.01 or _==2: break
                S_=P['sh'+k]-P['p0']; to=W-P['sh'+k]; axs=np.cross(S_,to); a=math.degrees(d/np.linalg.norm(S_)*1.25)*w; s._up(f,ax(axs,min(10 if FILM else 28,a)))
            va,vb=P['hd'+k]-P['sh'+k],W-P['sh'+k]; ra,rb=np.linalg.norm(va),np.linalg.norm(vb); ua_,ub=va/ra,vb/rb; fw=qr(yawq(s.root(f)[1]),(SG[k]*.42,-.9,0)); dr=ua_*(1-w)+ub*w+fw*(1-ua_@ub)*.9*w*(1-w)*2; W=P['sh'+k]+dr/np.linalg.norm(dr)*(ra+(rb-ra)*w) if w<.999 else W   # swings around the shoulder, never straight past it
            E_,H_=ik(P['sh'+k],W,L1,L2,P['sh'+k]+(P['el'+k]-P['sh'+k])*(1-.85*w)+qr(yawq(s.root(f)[1]),(SG[k]*.55,.12,-.72))*.85*w)
            u=between(P['el'+k]-P['sh'+k],E_-P['sh'+k]); Q[I['ua'+k]]=qm(u,Q[I['ua'+k]]); Q[I['fa'+k]]=qm(between(P['hd'+k]-P['el'+k],H_-E_),Q[I['fa'+k]]); Q[I['ha'+k]]=qt; P['el'+k],P['hd'+k]=E_,H_
    # ---- write it all down on the joints
    def bake(s):
        s.solve(); J=s.C.J; R0={k:ax((0,1,0),-90*g) for k,g in SG.items()}; s.M={}; prev={}
        for f in range(1,s.n+1):
            Q,P=s.out[f]; x,y=s.root(f); M={}; mk=lambda q,p:Matrix.LocRotScale(Vector(p),Quaternion(q),None); g=lambda n:Q[I[n]]
            M['root']=mk(yawq(y),(*x,s.up(f) if s.up else 0)); dn=M['root'].translation.z; M['hip']=mk(g('hips'),P['p0']+qr(g('hips'),(0,0,-(HZ-DZ-2) if BLOCK else -.15))); M['torso']=mk(g('chest'),P['chest']+qr(g('chest'),(0,0,-1.15))); M['head']=mk(g('head'),P['head'])
            for k in'LR': M['sh'+k]=mk(qm(g('ua'+k),R0[k]),P['sh'+k]); M['el'+k]=mk(qm(g('fa'+k),R0[k]),P['el'+k]); M['hd'+k]=mk(qm(g('ha'+k),R0[k]),P['hd'+k]); M['hp'+k]=mk(g('th'+k),P['hp'+k]); M['kn'+k]=mk(g('sn'+k),P['kn'+k]); M['ft'+k]=mk(g('ft'+k),P['ft'+k]); M['to'+k]=mk(g('to'+k),P['ft'+k]+qr(g('ft'+k),(0,-.42,-.15)))
            for q_ in M: M[q_].translation.z+=dn if q_!='root' else 0
            s.M[f]=M; par=dict(hip='root',torso='hip',head='torso'); par.update({a+k:b+k if len(b)==2 and b!='to' else b for k in'LR' for a,b in(('el','sh'),('hd','el'),('kn','hp'),('ft','kn'),('to','ft'))}); par.update({'sh'+k:'torso' for k in'LR'}); par.update({'hp'+k:'hip' for k in'LR'}); sc=J['root'].scale[0]
            for n,m in M.items():
                if n=='root': m=m.copy(); m.translation=m.translation*sc
                else: m=M[par[n]].inverted()@m
                e=m.to_euler('XYZ',prev[n]) if n in prev else m.to_euler('XYZ'); prev[n]=e.copy(); o=J[n]; o.location=m.translation; o.rotation_euler=e; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        return s
    def palm(s,k,f): Q,P=s.out[max(0,min(s.n,int(f)))]; return P['hd'+k]+qr(Q[I['ha'+k]],s.grip(k))
    def carry(s,o,ks,f0,f1,rest=None):
        """o moves with the hand (or between both hands) from f0 to f1"""
        def fr(f):
            if len(ks)==1: return s.M[f]['hd'+ks]
            a,b=s.palm('L',f),s.palm('R',f); x=Vector(b-a).normalized(); up=Vector((0,0,1)); u=(s.M[f]['torso'].to_3x3()@up); y=u.cross(x).normalized(); z=x.cross(y); return Matrix.Translation(Vector((a+b)/2))@Matrix((x,y,z)).transposed().to_4x4()
        M0=o.matrix_basis.copy(); rel=(fr(f0).inverted()@M0) if rest is None else rest; pv=None
        for f in range(f0,f1+1): m=fr(f)@rel; e=m.to_euler('XYZ',pv) if pv else m.to_euler('XYZ'); pv=e.copy(); o.location=m.translation; o.rotation_euler=e; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        return rel
def stride(nm):
    """Distance per cycle and the best starting moment, from the feet of the clip on our own legs"""
    clip(nm)
    if nm not in _S:
        q=Mo(None,1,abd=0); Q,H=clip(nm); B=[]
        for i in range(len(Q)): _,P=q.fk(Q[i],H[i],(0,0),0); B.append([min(P['ball'+k][2],P['heel'+k][2]) for k in'LR']+[P['ft'+k][1] for k in'LR'])
        B=np.array(B); n=len(B)-1; d=0
        for i in range(n): k=0 if B[i][0]<=B[i][1] else 1; d+=B[i+1][2+k]-B[i][2+k]
        ph=min(range(n),key=lambda i:abs(B[i][2]-B[i][3])+3*abs(B[i][0]-B[i][1])); _S[nm]=(abs(d),ph); print('stride',nm,n,round(abs(d),2),ph)
    return _S[nm]
def check(M,feet=True):
    """Numbers for a finished movement: sliding of planted feet, sudden jumps, overstretched arms"""
    P=[{k:np.array(v) for k,v in o[1].items()} for o in M.out]; n=len(P); bad=[]
    for k in'LR':
        sl=[np.linalg.norm((P[f+1]['ft'+k]+qr(M.out[f+1][0][I['ft'+k]],BALL)-P[f]['ft'+k]-qr(M.out[f][0][I['ft'+k]],BALL))[:2]) for f in range(1,n-1) if not isinstance(M.lock[k][f][0],str) and not isinstance(M.lock[k][f+1][0],str)]; lo=[min((P[f]['ft'+k]+qr(M.out[f][0][I['ft'+k]],o))[2] for o in(BALL,HEEL)) for f in range(1,n)]; print('foot',k,'max slide per frame %.3f'%max(sl+[0]),'lowest point %.3f'%min(lo),'steps',sum(1 for a in M.steps if a[0]==k))
    for j in('p0','chest','head','hdL','hdR','elL','elR','knL','knR','ftL','ftR'):
        x=np.array([p[j] for p in P[1:]]); a=np.linalg.norm(x[2:]-2*x[1:-1]+x[:-2],axis=1); i=np.argsort(-a)[:3]; print('%-6s'%j,'jerk',[(int(q)+2,round(float(a[q]),2)) for q in i])
    for i,n_ in enumerate(JO):
        q=np.array([o[0][i] for o in M.out[1:]]); d=np.degrees(2*np.arccos(np.abs((q[1:]*q[:-1]).sum(-1)).clip(0,1))); m=int(d.argmax()); 
        if d[m]>28: print('turn ',n_,'%.0f degrees in one frame at'%d[m],m+2)
# ------------------------------------------------------------------ the old way of moving, on the new body
_act2=_pe.act
def eq(a): return np.array([*Euler((D(a[0]),D(a[1]),D(a[2])),'XYZ').to_quaternion()])
RESTA=dict(L=((6,0,-8),(-14,0,0)),R=((6,0,8),(-14,0,0)))
def act(C,n,loc=None,mood=None,gaze=None,hold_=None,reach=(),fn=over,**T):
    """act() for everyone on the new body. The keyed poses stay, but on a body that lives: weight on one leg or the other, chest and shoulders that go
    along with the arms and head, planted feet that step when the person moves. reach=[(hand,[(frame,0..1)],target or function,hand turn or None)]"""
    if FILM: film.face_act(C,n,mood,gaze,T)
    if FILM and 'hatz' in T: T['hatz']=[(f,v-1.33) for f,v in T['hatz']]                # the new hat sits on its own joint
    if 'arm' not in C.J: return _act2(C,n,loc,mood=mood,gaze=gaze,hold_=hold_,fn=fn,**T)
    if not getattr(C,'fitted',0): C.fitted=1; fit(C) if C.kind!='barry' else None
    J=C.J; _act2(C,n,loc,mood=mood,gaze=gaze,hold_=hold_,fn=fn,**T); sc=J['root'].scale[0]; seated=any(j in T for j in('hpL','hpR','knL','knR')); lo=loc or [(1,tuple(J['root'].location))]; ro=T.get('root',[(1,(0,0,math.degrees(J['root'].rotation_euler[2])))]); ph=(sum(map(ord,J['root'].name))*37+int(abs(lo[0][1][0])*53))%480
    M=Mo(C,n,(0,0),0,idle='Stand',abd=0); M.L[0]['a']=ph+50; tr=lambda j,f,d=(0,0,0):track(T[j],f,fn) if j in T else d; quick=.25 if T.get('still') else 1.
    M.path=lambda f:(np.array(track(lo,f,ease)[:2],float)/sc,track(ro,f,ease)[2]); M.up=(lambda f:track(lo,f,ease)[2]/sc) if any(abs(v[2])>.001 for _,v in lo) else None
    def mod(f,Q,H):
        to,he,hi=tr('torso',f),tr('head',f),tr('hip',f); H=H*quick; o=np.array([1.,0,0,0]); up={}; yw=tr('head',f+3)[2]; lean=0.; tw=.20*yw; nod=.0
        for k,g in SG.items():
            a=tr('sh'+k,f+1,RESTA[k][0]); d=max(abs(a[0]-RESTA[k][0][0]),abs(a[1]),abs(a[2]-RESTA[k][0][2])*.7); up[k]=(ease((d-3)/14) if 'sh'+k in T else 0.); v=max(0,min(1.2,(-a[0]-50)/90)) if abs(a[1])<50 else .4*min(1,abs(a[1])/80); lean+=g*v; tw+=-g*6*max(0,min(1,-a[0]/80))*(1 if v<.6 else -.4); nod+=v
            Q[I['cl'+k]]=qm(ax((0,1,0),-g*17*v),Q[I['cl'+k]])
        if seated: H=np.zeros(3)
        b=qm(ax((0,0,1),tw+to[2]),qm(ax((0,1,0),6*lean+to[1]),ax((1,0,0),to[0]-3.5*nod*.5))); hq=qm(ax((0,0,1),tw*.35),eq(hi)); H=H+np.array([.10*lean,.0,0])
        ch0=Q[I['chest']].copy(); Q[I['hips']]=qm(hq,Q[I['hips']]); [Q.__setitem__(I[j],qm(qm(hq,slerp(o,b,w)),Q[I[j]])) for j,w in(('sp1',.35),('sp2',.7))]; r_=qm(hq,b); [Q.__setitem__(I[j],qm(r_,Q[I[j]])) for j in('chest','neck','head')+tuple(b_+k for k in'LR' for b_ in('cl','ua','fa','ha'))]; ch=Q[I['chest']]
        i0=slerp(o,qm(qc(ch),Q[I['head']]),.8); Q[I['head']]=qm(ch,qm(eq((he[0],he[1],he[2]-tw*.8)),i0)); Q[I['neck']]=slerp(ch,Q[I['head']],.4)
        for k,g in SG.items():
            if up[k]>0:
                R1=ax((0,1,0),90*g); a=tr('sh'+k,f); a=(a[0],a[1]-g*7*max(0,math.cos(D(a[0])))*max(0,1-abs(a[1])/40),a[2]); u=qm(ch,eq(a)); e=qm(u,eq(tr('el'+k,f-1 if f>1 else f))); h=qm(e,eq(tr('hd'+k,f-2 if f>2 else f)) if 'hd'+k in T else ax((1,0,0),-4)); [Q.__setitem__(I[b_+k],slerp(Q[I[b_+k]],qm(q,R1),up[k])) for b_,q in(('ua',u),('fa',e),('ha',h))]
        return Q,H
    M.mod=mod; C.M=M; [M.reach(k,ks,(lambda f,t=t:np.array((t(f,C) if getattr(t,'own',0) else t(f)) if callable(t) else t,float)/sc),q) for k,ks,t,q in reach]
    if seated: M.sit=True
    M.bake(); C.M=M
    if seated:
        for f in range(1,n+1):
            pose(J,f,{j:track(T[j],f,fn) for j in('hpL','hpR','knL','knR') if j in T})
            for k in'LR': key(J['ft'+k],'rotation_euler',(0,0,0),f)
        if FILM: film.seat(C,n)
    return M
def stroll(C,f0,f1,a,b,amp=26,cad=.32,lean=0,gait=None):
    """Walk from a to b between two frames, on what act() set up for the arms and face"""
    M0=C.M; sc=C.J['root'].scale[0]; d=np.array(b[:2],float)/sc-np.array(a[:2],float)/sc; y=math.degrees(math.atan2(d[0],-d[1])); M=Mo(C,M0.n,np.array(a[:2])/sc,y,idle='Stand',abd=3); M.L[0]['a']=M0.L[0]['a']; M.mod=None; f0=max(1,f0); v=np.linalg.norm(d)/max(1,f1-f0); gait=gait or('Kid' if sc<.8 else 'Run' if v>.21 else 'Hurry' if v>.135 else 'Walk'); M.L[0]['nm']='Stand'
    M.walk(f0-6 if f0<4 else f0,[tuple(np.array(b[:2])/sc)],nm=gait,f1=f1)
    old=M0.mod
    def mod(f,Q,H):
        w=M.w_walk(f); q,h=old(f,*samp('Stand',M.L[0]['a']+f+50,True)); up_=[I[j] for j in('head','neck')]; Q=Q.copy(); Q[up_]=qm(qm(Q[I['chest']],qc(q[I['chest']])),q[up_]); return Q,H
    M.mod=mod; M.bake(); C.M=M; return M
if FILM:
    import film
    from film import fbody as body,fbarry as make_barry,fman as man,fpip as make_pip,check
_MINE=dict(body=body,make_barry=make_barry,act=act,stroll=stroll,**(dict(man=man,make_pip=make_pip) if FILM else {}))      # kept safe: people.install() overwrites these names in every module
def install2():
    globals().update(_MINE)
    for q in list(sys.modules.values()):
        f=getattr(q,'__file__',None) or ''
        if getattr(q,'__name__','')=='rig2' or not isinstance(f,str) or os.path.dirname(os.path.abspath(f))!=HERE_: continue
        if getattr(q,'__name__','')=='film': continue
        for nm in _MINE:
            if hasattr(q,nm): setattr(q,nm,globals()[nm])
