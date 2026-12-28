"""The rest of the world: rows of houses, trees, hills, mountains and a clock tower all the way round, so no shot ends in a void."""
from rain import *
rockm=mat('rockm',(.05,.06,.085),.9,bump=('noise',.35,1),noise=.6); pine=mat('pine',(.015,.05,.03),.85,bump=('noise',14,.8),noise=.4); hillm=mat('hillm',(.03,.045,.03),.95,bump=('noise',1.2,.6),noise=.5); bark=mat('bark',(.05,.03,.02),.9)
stonew=mat('stonew',(.09,.095,.11),.8,bump=('voronoi',2.2,.6) if False else ('noise',3,.7),noise=.3)
def merge(make,name):
    """Build something out of parts, return it as one mesh that can be placed hundreds of times"""
    old=set(S.objects); make(); new=[o for o in S.objects if o not in old]; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); vs=[];fs=[];mi=[];sm=[];mats=[]
    for o in new:
        if o.type not in('MESH','CURVE','FONT'): continue
        e=o.evaluated_get(dg); me=e.to_mesh(); b=len(vs); M=o.matrix_world; vs+=[tuple(M@v.co) for v in me.vertices]; ms=[q.material for q in o.material_slots] or [None]
        for m in ms:
            if m not in mats: mats.append(m)
        for p in me.polygons: fs.append([b+i for i in p.vertices]); mi.append(mats.index(ms[min(p.material_index,len(ms)-1)])); sm.append(p.use_smooth)
        e.to_mesh_clear()
    for o in new: bpy.data.objects.remove(o)
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',sm); me.update(); return me
def put(me,x,y,z=0,rot=0,s=1): o=link(bpy.data.objects.new('w_',me)); o.location=(x,y,z); o.rotation_euler=(0,0,rot); o.scale=(s,s,s) if not isinstance(s,tuple) else s; return o
def tree():
    lathe([(.28,0),(.2,1.6)],bark,seg=8); r_=random.Random(2)
    for i in range(5): z=1.1+i*1.15; r=2.0-.36*i; lathe([(r*1.02,z),(r,z+.06),(r*.42,z+1.0),(1e-4,z+1.9)],pine,seg=11,rot=(D(r_.uniform(-3,3)),0,i))
def tower():
    box((5,5,26),stonew,(0,0,13),None,.1,1); box((5.8,5.8,.8),wood,(0,0,20),None,.06,1); box((5.8,5.8,.8),wood,(0,0,26),None,.06,1)
    for a in range(4):
        c,s_=math.cos(a*math.pi/2),math.sin(a*math.pi/2); lathe([(1e-4,0),(1.8,0),(1.95,.12),(1.8,.2)],win,(c*2.6,s_*2.6,23),seg=28,rot=(D(90),0,a*math.pi/2+math.pi/2)); box((.16,.16,1.3),wood,(c*2.85,s_*2.85,23.5),None,0)
        for z in(6,12): box((1.0,.14,1.9) if a%2 else (.14,1.0,1.9),win,(c*2.52,s_*2.52,z),None,0)
    lathe([(4.6,26.3),(3.4,28.5),(1e-4,37)],roof,seg=4,rot=(0,0,D(45)))
def ridge(rad,h,seed,m,y0=0,seg=220,rows=9,cen=(0,0),z0=-3):
    """A ring of hills or mountains"""
    from mathutils import noise as nz
    vs=[];fs=[]
    for j in range(rows):
        t=j/(rows-1)
        for i in range(seg):
            a=2*math.pi*i/seg; p=Vector((math.cos(a)*3.2,math.sin(a)*3.2,seed)); q=abs(nz.fractal(p,1.0,2.1,6))*1.2+.42; r=rad+t*h*1.5+nz.noise(p*3+Vector((0,0,t*3)))*h*.18; vs.append((cen[0]+r*math.cos(a),cen[1]+r*math.sin(a),z0+h*q*t**1.15+nz.noise(Vector((a*22,t*6,seed)))*h*.09*t))
    for j in range(rows-1):
        for i in range(seg): a=j*seg+i;b=j*seg+(i+1)%seg; fs.append((a,b,b+seg,a+seg))
    me=bpy.data.meshes.new('ridge'); me.from_pydata(vs,[],fs); me.materials.append(m); [setattr(p,'use_smooth',h<20) for p in me.polygons]; return link(bpy.data.objects.new('ridge',me))
def world(at=(0,4),snow=False,keep=(30,-19,24),seed=1,sea=False,z=0):
    """keep=(half width, south edge, north edge) of the stage that stays clear"""
    r_=random.Random(seed); H=[merge(lambda k=k:house(0,0,0,8+k*1.3,8+k*1.6,7,False),'H%d'%k) for k in range(3)]; T=merge(tree,'T'); rs=snowmix(roof,'roofsnow',.30,.45,.8) if snow else slate; ps=snowmix(pine,'pinesnow',.40,.54,1.3) if snow else pine
    for q in H+[T]:
        for i,m in enumerate(q.materials):
            if m==roof: q.materials[i]=rs
            elif m==pine: q.materials[i]=ps
    lampm=merge(lambda:(lathe([(.35,0),(.35,.3),(.14,.5),(.1,5.4),(.2,5.6)],leather,seg=8),ball(.4,win,(0,0,6.1),seg=8),lathe([(.62,6.4),(1e-4,7)],leather,seg=6)),'LP')
    W_,s0,n0=keep; w=0
    def free(x,y,pad=0): return abs(x)>W_+pad or y<s0-pad or y>n0+pad
    # streets of houses, in rows that face the middle, with gaps for lanes
    for k,(y,rot) in enumerate(((n0+7,0),(n0+22,0),(n0+38,0),(s0-8,math.pi),(s0-24,math.pi),(s0-40,math.pi))):
        x=-74+r_.uniform(0,4)
        while x<74:
            if r_.random()<.86: put(H[r_.randrange(3)],x,y+r_.uniform(-1.5,1.5),z+max(0,abs(y)-40)*.07,rot+r_.uniform(-.09,.09),r_.uniform(.9,1.22))
            x+=r_.choice([11,12,13,16])
    for sx in(-1,1):                               # the ends of the street carry on
        for k in range(4):
            for y in(s0+2,n0-4): put(H[r_.randrange(3)],sx*(W_+9+k*12.5),y+(5 if y>0 else -3),z,0 if y>0 else math.pi,r_.uniform(.95,1.15))
            put(lampm,sx*(W_+4+k*11),at[1]+2.6,z); put(lampm,sx*(W_+9+k*11),at[1]-9,z)
        put(H[1],sx*(W_+62),at[1]-2,z,-sx*math.pi/2,1.3)
    put(merge(tower,'TW'),-15,n0+15,z-1,0,1.15)
    for i in range(420):
        a=r_.uniform(0,6.283); d=r_.uniform(52,125); x,y=at[0]+d*math.cos(a),at[1]+d*math.sin(a)
        if abs(y-at[1])<9 and abs(x)<96: continue
        put(T,x,y,z+max(0,d-66)*.17-.4,r_.uniform(0,6),r_.uniform(.8,2.0))
    ridge(64,17,seed,snowm if snow else hillm,cen=at,z0=z-2.5); ridge(128,64,seed+5,rockm if not snow else snowmix(rockm,'rocksnow',.35,.6,.05),cen=at,z0=z-6)
    for i in range(46): a=r_.uniform(0,6.283); d=r_.uniform(74,98); put(H[r_.randrange(3)],at[0]+d*math.cos(a),at[1]+d*math.sin(a),z+(d-66)*.17,a+math.pi/2,r_.uniform(.7,1))

def walkers(n,seed=4,k=8,y=(1,7),x=(13,27)):
    """People further down the street, going about their day"""
    r_=random.Random(seed); tops=[nB,mat('t1',(.55,.12,.05),.6),mat('t2',(.05,.35,.33),.6),mat('t3',(.5,.38,.08),.6),mat('t4',(.25,.1,.4),.6)]; sk=[nY,pskin,skin,mat('sk2',(.36,.19,.10),.45)]
    for i in range(k):
        s_=(-1)**i; d=r_.choice([-1,1]); a=s_*r_.uniform(*x); yy=r_.uniform(*y); d=s_ if abs(a)-.075*n<9 else d; c=man(f'w{i}',tops[i%5],tops[i%5],navy,sk[i%4],a,yy,90*d,r_.uniform(.9,1.05)); act(c,n,**A(REST,dict(loc=[(1,(a,yy,0))],root=[(1,(0,0,90*d))])))
        ph=r_.uniform(0,6); go(c,1,n,(a,yy,0),(a+d*.075*n,yy,0),.08,.3)
        for f in range(1,n+1,2): w=math.sin(f*.3+ph); pose(c.J,f,dict(hpL=(-26*w,0,0),hpR=(26*w,0,0),shL=(24*w,0,-6),shR=(-24*w,0,6)))
def across(v=1,snow=True):
    """What the shop window looks out on: the ground, the houses over the road and the hills behind them"""
    box((190,120,.2),snowm if snow else wet(),(0,67,-1.25),None,0); r_=random.Random(6); H=[merge(lambda k=k:house(0,0,0,8+k*1.3,8+k*1.6,7,False),'A%d'%k) for k in range(3)]; T=merge(tree,'AT')
    for q in H+[T]:
        for i,m in enumerate(q.materials):
            if snow and m==roof: q.materials[i]=snowmix(roof,'roofsnow',.30,.45,.8)
            elif snow and m==pine: q.materials[i]=snowmix(pine,'pinesnow',.40,.54,1.3)
    for y in(33,50): [put(H[r_.randrange(3)],x+r_.uniform(-1,1),y,-1.2,r_.uniform(-.1,.1),r_.uniform(.8,1.0)) for x in range(-66,67,12)]
    for i in range(90): put(T,r_.uniform(-80,80),r_.choice([r_.uniform(24,27),r_.uniform(60,100)]),-1.3,r_.uniform(0,6),r_.uniform(.7,1.5))
    for x in(-13,-3.6,6,16): put(merge(lambda:(lathe([(.35,0),(.35,.3),(.14,.5),(.1,5.4),(.2,5.6)],leather,seg=8),ball(.4,win,(0,0,6.1),seg=8),lathe([(.62,6.4),(1e-4,7)],leather,seg=6)),'ALP'),x,21,-1.2)
    ridge(95,44,3,snowmix(rockm,'rocksnow',.35,.6,.05) if snow else rockm,cen=(0,20),z0=-5)
    if v>.5: light('AREA',(0,14,16),(0,33,3),2600,(.35,.55,1),10)
