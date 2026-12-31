"""Two bodies: BODY=block or tall, the same three shots. The walking test: the same walk on the old and the new rig, then everybody's own walk. OLDRIG=1 uses the rig from before. WB=1: quick look."""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from crumbs import *
import crumbs as _cr, story as _sto
R=__import__('rig2'); OLD=0; Z=.87 if R.DZ else 1.
C_=lambda M:R.FILM and M.C.kind=='barry'
def dbg(M):
    if os.environ.get('DBG'):
        for f in range(1,int(os.environ['DBG'])): print(f,'z%.3f'%M.out[f][1]['p0'][2],*[('A' if isinstance(M.lock[k][f][0],str) else 'S')+' '.join('%4d'%math.degrees(v) for v in M.state[k][f][:3]) for k in'LR'],*['%5.1f'%x for q in M.arm['R'][f] for x in R.qr(q,(0,0,-10))])
def go(C,n,at,yaw,f0,pts,nm,f1=None,**k):
    """a person with only a walk"""
    sc=C.J['root'].scale[0]; q=lambda p:(p[0]/sc,p[1]/sc); M=R.Mo(C,n,q(at),yaw,idle='Stand',abd=3 if OLD else 0); w=M.walk(f0,[q(p) for p in pts],nm='Walk_Loop' if OLD else nm,f1=f1,**k); return M,w
if os.environ.get('SOLO'): guy=lambda *a,**k:None; asleep=lambda *a,**k:None
def barry_(n,**T): B=make_barry(); B.J['root'].scale=(Z,)*3; B.watch.scale=(.001,)*3; act(B,n,**A(dict(mood=[(1,'happy')],mouth=[(1,.3)]),T)); return B
def p1(n,L):
    sq(n); B=barry_(n); M,_=go(B,n,(-5.2,1.8),90,-20,[(14,1.8)],'Walk',rate=1.25 if OLD else 1.); M.bake(); (R.check(M) if C_(M) else 0); r_=lambda f:float(M.root(f)[0][0])
    asleep('teacher',n,7.5,5.4,-20); guy('tom',n,-3.5,5.8,20,False,mood=[(1,'happy')])
    def g(u,f): x=r_(f)+.3; return (x,-8.2,3.0),(x,2,2.95),25,None,0
    cut(n,g,2.2)
def p2(n,L):
    sq(n); B=barry_(n,mood=[(1,'smug')]); M,_=go(B,n,(.4,7.6),0,-10,[(.2,-3.2)],'Proud'); M.bake(); (R.check(M) if C_(M) else 0); guy('teacher',n,-3.6,5.0,30,False,mood=[(1,'happy')]); guy('tom',n,4.2,5.4,-30,False,mood=[(1,'joy')])
    def g(u,f): y=float(M.root(f)[0][1]); return (1.2,y-7.4,2.2),(.25,y,3.15),33,None,0
    cut(n,g,2.2)
def two(n,who,kid,cam):
    sq(n)
    for kind,at,yaw,to,nm,md,f0,rt in who:
        C=guy(kind,n,*at,yaw,False,mood=[(1,md)]); M,_=go(C,n,at,yaw,f0,[to],nm,rate=rt); M.bake(); (R.check(M) if C_(M) else 0)
    if kid: P=pp(n,*kid[0],-90,mouth=[(1,1.1)]); M,_=go(P,n,kid[0],-90,kid[2],[kid[1]],'Kid'); M.bake(); (R.check(M) if C_(M) else 0)
    vw(n,*cam,27,2.8,push=.2)
def p3(n,L): two(n,[('zed',(-4.6,2.0),90,(9,2.0),'Sad','sad',-14,1.),('mayor',(5.4,4.6),-90,(-9,4.6),'Proud','smug',-14,1.)],None,(((-.8,-9.0,3.3),(-.8,3,2.9)),((.5,-8.6,3.3),(.5,3,2.9))))
def p5(n,L): two(n,[('baker',(-3.9,2.4),90,(8,2.4),'Sneak','smug',-14,1.)],((5.6,.9),(-9,.9),-6),(((-.9,-8.6,3.0),(-.9,3,2.7)),((.0,-8.2,3.0),(.0,3,2.7))))
def p4(n,L):
    sq(n); B=barry_(n,mood=[(1,'joy'),(44,'happy')],mouth=[(1,1.0),(46,.4)]); M,w=go(B,n,(-11.5,2.2),90,-27,[(.4,2.0)],'Run'); M.turn(w+7,w+18,6); h=w+19
    M.reach('R',[(h,0.),(h+9,1.),(n,1.)],lambda f:(2.05+.20*math.sin((f-h)*.62),1.55,4.75+.05*math.cos((f-h)*1.24)),lambda f:R.palmq('R',(.30*math.sin((f-h)*.62-.7),-.12,1),(0,-1,.05))); M.nudge('head',[(w+4,(0,0,0)),(w+10,(0,0,-26)),(w+20,(0,0,0))]); M.bake(); (R.check(M) if C_(M) else 0)
    vw(n,((-1.4,-8.6,3.0),(-.8,2,3.0)),((.5,-7.2,3.0),(.35,2,3.2)),30,2.2,push=.2)
def b1(n,L):                                                           # from the side
    sq(n); B=barry_(n); M,_=go(B,n,(-6.6,1.8),90,-20,[(18,1.8)],'Big'); M.bake(); (R.check(M) if C_(M) else 0); dbg(M); r_=lambda f:float(M.root(f)[0][0])*Z
    asleep('teacher',n,7.5,6.4,-20); guy('tom',n,-3.5,6.4,20,False,mood=[(1,'happy')])
    cut(n,lambda u,f:((r_(f)+.2,-8.2,3.0),(r_(f)+.2,2,2.9),30,None,0),2.2)
def b2(n,L):                                                           # from the front: walks up, stops, waves
    sq(n); h=58; B=barry_(n,mood=[(1,'happy'),(h,'joy')],mouth=[(1,.2),(h+4,.9)]); M,w=go(B,n,(.2,9.4),0,-14,[(0.,2.0)],'Big',f1=h); wave(M,h+2,n,n-14); M.bake(); (R.check(M) if C_(M) else 0); dbg(M)
    guy('teacher',n,-4.6,6.4,30,False,mood=[(1,'happy')]); guy('tom',n,4.7,6.6,-30,False,mood=[(1,'joy')])
    vw(n,((.2,-6.4,2.7),(0,3,3.0)),((0,-6.0,2.9),(0,3,3.05)),26.5,2.2,push=.2)
def wave(M,h,n,e=None):
    """the arm goes out to the side, folds up beside the head and swings from the elbow"""
    if R.FILM:
        sw=lambda f:math.sin((f-h-9)*.62); e=e or n+40; up=lambda f:R.ss(h,h+10,f)*(1-R.ss(e,e+11,f)); fr=range(h-1,min(n,e+12)+1)
        M.nudge('armR',[(f,(-10*up(f),-140*up(f),0)) for f in fr]); M.nudge('foreR',[(f,(0,-(30+30*sw(f)*R.ss(h+6,h+11,f)*(1-R.ss(e-2,e+3,f)))*R.ss(h+2,h+12,f)*(1-R.ss(e-1,e+8,f)),0)) for f in fr]); M.nudge('spine',[(f,(0,3*up(f),0)) for f in fr]); return
    q=R.SZ+R.DZ; sw=lambda f:math.sin((f-h)*.55); rt=M.root(n)[0]
    M.reach('R',[(h,0.),(h+9,1.),(n,1.)],lambda f:(rt[0]+R.SX+.40+.55*sw(f),rt[1]-.12,q+1.80*(R.L1+R.L2)/1.65-.16*sw(f)**2-.08*sw(f)),lambda f:R.palmq('R',(.42*math.sin((f-h)*.55-.5),-.05,1),(0,-1,.05)))
def cheer(M,h,n,e):
    """both arms up, quick, with a bounce of the chest"""
    up=lambda f:R.ss(h+3,h+10,f)*(1-R.ss(e,e+9,f)); dn=lambda f:R.ss(h-4,h+2,f)*(1-R.ss(h+3,h+8,f)); fr=range(h-5,min(n,e+10)+1); sh=lambda f:math.sin((f-h)*.8)*up(f)
    for k,g in R.SG.items(): M.nudge('arm'+k,[(f,(26*dn(f)-14*up(f),-g*(152*up(f)+6*dn(f)+7*sh(f)),0)) for f in fr]); M.nudge('fore'+k,[(f,(-30*dn(f),-g*(6+16*sh(f))*up(f),0)) for f in fr])
    M.nudge('spine',[(f,(9*dn(f)-6*up(f),0,3*sh(f))) for f in fr]); M.nudge('head',[(f,(-5*up(f),0,0)) for f in fr]); M.hip([(f,(0,0,-.16*dn(f))) for f in fr])
def b4(n,L):                                                           # runs towards us, camera flying ahead of him
    sq(n); B=barry_(n,mood=[(1,'joy')],mouth=[(1,1.1)]); M,w=go(B,n,(-22,1.4),90,-22,[(20,1.4)],'Run'); M.nudge('head',[(1,(0,0,-10)),(n,(0,0,-16))]); M.bake(); r_=lambda f:float(M.root(f)[0][0])
    for k,x,y,yw in(('kev',-9,5.6,-30),('teacher',-3.5,6.0,-20),('zed',2.5,5.4,-26),('w2',8,5.6,-30)): guy(k,n,x,y,yw,False,mood=[(1,'joy')],mouth=[(1,.8)]) if k!='w2' else act(man('w2',x=x,y=y,yaw=yw),n,[(1,(x,y,0))],root=[(1,(0,0,yw))])
    cut(n,lambda u,f:((r_(f)+6.6,-2.6,2.3),(r_(f)+.2,1.5,2.9),27,None,0),2.2)
def b3(n,L):                                                           # runs, stops, turns to us
    sq(n); B=barry_(n,mood=[(1,'joy')],mouth=[(1,1.0),(40,.3),(56,1.3),(84,.4)]); M,w=go(B,n,(-17.5,2.2),90,-22,[(6.2,2.0)],'Run'); M.turn(w+5,w+20,6); cheer(M,w+24,n,w+50); M.nudge('head',[(w+3,(0,0,0)),(w+9,(0,0,-26)),(w+17,(0,0,0))]); M.bake(); (R.check(M) if C_(M) else 0); print('stop',w); dbg(M)
    guy('teacher',n,9.0,6.0,-24,False,mood=[(1,'joy')],mouth=[(1,.9)]); guy('tom',n,-3.5,6.4,20,False,mood=[(1,'happy')])
    r_=lambda f:float(M.root(f)[0][0])*Z
    cut(n,lambda u,f:((min(r_(f)+.4,6.2),-8.2,3.0),(min(r_(f)+.4,6.2),2,2.9),30,None,0),2.2)
SCRIPT=[('b1',b1,[],84/24),('b2',b2,[],120/24),('b4',b4,[],48/24),('b3',b3,[],100/24)]
def quick():
    if os.environ.get('NR'):
        for nm,fn_,ls,tail in SCRIPT:
            if nm in os.environ.get('SHOT',nm): _sto.setup(1,30); _sto.reset(300); fn_(round(tail*24),{})
        return
    from walkview import wb; out=os.environ.get('OUT','/tmp/wk'); os.makedirs(out,exist_ok=True); s0=0; st=int(os.environ.get('STEP','3')); only=os.environ.get('SHOT','').split(',') if os.environ.get('SHOT') else None
    for i,(nm,fn_,ls,tail) in enumerate(SCRIPT):
        n=round(tail*24)
        if not only or nm in only:
            _sto.setup(1,30); _sto.reset(300+i); fn_(n,{}); wb()
            for f in range(1,n+1,st): S=bpy.context.scene; S.frame_set(f); S.camera=[c for a,c in _sto.CUTS if a<=f][-1]; S.render.filepath=f'{out}/{s0+f:04d}.jpg'; bpy.ops.render.render(write_still=True)
        s0+=n
if __name__=='__main__':
    R.install2()
    quick() if os.environ.get('WB') else run(SCRIPT)
