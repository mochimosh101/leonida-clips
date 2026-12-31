"""The walking test: the same walk on the old and the new rig, then everybody's own walk. OLDRIG=1 uses the rig from before. WB=1: quick look."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
OLD=int(os.environ.get('OLDRIG','0'))
if OLD: import rig2_v2; rig2_v2.__name__='rig2'; sys.modules['rig2']=rig2_v2; KEEP={k:getattr(rig2_v2,k) for k in('body','make_barry','act','stroll')}
from crumbs import *
import crumbs as _cr, story as _sto
R=rig2_v2 if OLD else __import__('rig2')
def go(C,n,at,yaw,f0,pts,nm,f1=None,**k):
    """a person with only a walk"""
    sc=C.J['root'].scale[0]; q=lambda p:(p[0]/sc,p[1]/sc); M=R.Mo(C,n,q(at),yaw,idle='Stand',abd=3 if OLD else 0); w=M.walk(f0,[q(p) for p in pts],nm='Walk_Loop' if OLD else nm,f1=f1,**k); return M,w
def barry_(n,**T): B=make_barry(); B.watch.scale=(.001,)*3; act(B,n,**A(dict(mood=[(1,'happy')],mouth=[(1,.3)]),T)); return B
def p1(n,L):
    sq(n); B=barry_(n); M,_=go(B,n,(-5.2,1.8),90,-20,[(14,1.8)],'Walk',rate=1.25 if OLD else 1.); M.bake(); r_=lambda f:float(M.root(f)[0][0])
    asleep('teacher',n,7.5,5.4,-20); guy('tom',n,-3.5,5.8,20,False,mood=[(1,'happy')])
    def g(u,f): x=r_(f)+.3; return (x,-8.2,3.0),(x,2,2.95),25,None,0
    cut(n,g,2.2)
def p2(n,L):
    sq(n); B=barry_(n,mood=[(1,'smug')]); M,_=go(B,n,(.4,7.6),0,-10,[(.2,-3.2)],'Proud'); M.bake(); guy('teacher',n,-3.6,5.0,30,False,mood=[(1,'happy')]); guy('tom',n,4.2,5.4,-30,False,mood=[(1,'joy')])
    def g(u,f): y=float(M.root(f)[0][1]); return (1.2,y-7.4,2.2),(.25,y,3.15),33,None,0
    cut(n,g,2.2)
def two(n,who,kid,cam):
    sq(n)
    for kind,at,yaw,to,nm,md,f0,rt in who:
        C=guy(kind,n,*at,yaw,False,mood=[(1,md)]); M,_=go(C,n,at,yaw,f0,[to],nm,rate=rt); M.bake()
    if kid: P=pp(n,*kid[0],-90,mouth=[(1,1.1)]); M,_=go(P,n,kid[0],-90,kid[2],[kid[1]],'Kid'); M.bake()
    vw(n,*cam,27,2.8,push=.2)
def p3(n,L): two(n,[('zed',(-4.6,2.0),90,(9,2.0),'Sad','sad',-14,1.),('mayor',(5.4,4.6),-90,(-9,4.6),'Proud','smug',-14,1.)],None,(((-.8,-9.0,3.3),(-.8,3,2.9)),((.5,-8.6,3.3),(.5,3,2.9))))
def p5(n,L): two(n,[('baker',(-3.9,2.4),90,(8,2.4),'Sneak','smug',-14,1.)],((5.6,.9),(-9,.9),-6),(((-.9,-8.6,3.0),(-.9,3,2.7)),((.0,-8.2,3.0),(.0,3,2.7))))
def p4(n,L):
    sq(n); B=barry_(n,mood=[(1,'joy'),(44,'happy')],mouth=[(1,1.0),(46,.4)]); M,w=go(B,n,(-11.5,2.2),90,-27,[(.4,2.0)],'Run'); M.turn(w+7,w+18,6); h=w+19
    M.reach('R',[(h,0.),(h+9,1.),(n,1.)],lambda f:(2.05+.20*math.sin((f-h)*.62),1.55,4.75+.05*math.cos((f-h)*1.24)),lambda f:R.palmq('R',(.30*math.sin((f-h)*.62-.7),-.12,1),(0,-1,.05))); M.nudge('head',[(w+4,(0,0,0)),(w+10,(0,0,-26)),(w+20,(0,0,0))]); M.bake()
    vw(n,((-1.4,-8.6,3.0),(-.8,2,3.0)),((.5,-7.2,3.0),(.35,2,3.2)),30,2.2,push=.2)
SCRIPT=[('p1',p1,[],84/24),('p2',p2,[],72/24),('p3',p3,[],66/24),('p5',p5,[],60/24),('p4',p4,[],72/24)]
def quick():
    from walkview import wb; out=os.environ.get('OUT','/tmp/wk'); os.makedirs(out,exist_ok=True); s0=0; st=int(os.environ.get('STEP','3')); only=os.environ.get('SHOT','').split(',') if os.environ.get('SHOT') else None
    for i,(nm,fn_,ls,tail) in enumerate(SCRIPT):
        n=round(tail*24)
        if not only or nm in only:
            _sto.setup(1,30); _sto.reset(300+i); fn_(n,{}); wb()
            for f in range(1,n+1,st): S=bpy.context.scene; S.frame_set(f); S.camera=[c for a,c in _sto.CUTS if a<=f][-1]; S.render.filepath=f'{out}/{s0+f:04d}.jpg'; bpy.ops.render.render(write_still=True)
        s0+=n
if __name__=='__main__':
    if OLD: [setattr(R,k,v) for k,v in KEEP.items()]
    R.install2()
    quick() if os.environ.get('WB') else run(SCRIPT)
