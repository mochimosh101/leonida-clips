// Paper theatre engine: cut paper sheets with grain, cut edges and soft shadows on a 1080x1920 canvas.
const W=1080,H=1920; let C,Z=1,T=0,TS=0;
const cv=document.getElementById('c'); C=cv.getContext('2d');
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const P=(a,b,t=T)=>clamp((t-a)/(b-a));
const io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2, out=x=>1-Math.pow(1-x,3), inn=x=>x*x*x;
const back=x=>{const c=1.9;return x<=0?0:x>=1?1:1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const mix=(a,b,p)=>a+(b-a)*p;
const rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const jig=(s,a=1)=>(rnd(s+Math.floor(T*12)*7.3)-.5)*2*a;
let GR=null;
function grain(){const g=document.createElement('canvas');g.width=g.height=512;const x=g.getContext('2d'),d=x.createImageData(512,512);
 let r=12345;const R=()=>(r=(r*1103515245+12345)&0x7fffffff)/0x7fffffff;
 for(let i=0;i<512*512;i++){const n=R();const v=n>.5?255:0;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v;d.data[i*4+3]=Math.abs(n-.5)*30}
 x.putImageData(d,0,0);x.lineCap='round';
 for(let i=0;i<520;i++){const a=R()*6.28,l=6+R()*22,px=R()*512,py=R()*512;x.strokeStyle=R()>.5?'rgba(255,255,255,.10)':'rgba(40,20,5,.09)';x.lineWidth=.6+R()*1.1;
  x.beginPath();x.moveTo(px,py);x.quadraticCurveTo(px+Math.cos(a)*l*.5+R()*6,py+Math.sin(a)*l*.5+R()*6,px+Math.cos(a)*l,py+Math.sin(a)*l);x.stroke()}
 GR=C.createPattern(g,'repeat')}
// path helpers -------------------------------------------------
const poly=(pts,r=0)=>{const p=new Path2D();const n=pts.length;if(!r){pts.forEach((q,i)=>i?p.lineTo(...q):p.moveTo(...q));p.closePath();return p}
 for(let i=0;i<n;i++){const a=pts[i],b=pts[(i+1)%n],m=[(a[0]+b[0])/2,(a[1]+b[1])/2];i?0:p.moveTo(...m);const c=pts[(i+2)%n],m2=[(b[0]+c[0])/2,(b[1]+c[1])/2];p.arcTo(b[0],b[1],m2[0],m2[1],r)}p.closePath();return p};
const rect=(x,y,w,h,r=3)=>{const p=new Path2D();p.roundRect(x,y,w,h,r);return p};
const ell=(x,y,a,b,rot=0)=>{const p=new Path2D();p.ellipse(x,y,a,b,rot,0,7);return p};
const cut=(pts,seed=1,w=5)=>{const o=[];for(let i=0;i<pts.length;i++){const a=pts[i],b=pts[(i+1)%pts.length],L=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.round(L/70));
 for(let k=0;k<n;k++){const u=k/n,j=k?w:w*.3;o.push([a[0]+(b[0]-a[0])*u+(rnd(seed+i*13+k*3.1)-.5)*j,a[1]+(b[1]-a[1])*u+(rnd(seed+i*7+k*5.7)-.5)*j])}}return poly(o)};
const blob=(x,y,r,seed=1,n=14,a=.1,sy=1)=>{const o=[];for(let i=0;i<n;i++){const q=i/n*6.283,k=r*(1-a+rnd(seed+i*3.3)*2*a);o.push([x+Math.cos(q)*k,y+Math.sin(q)*k*sy])}
 const p=new Path2D();for(let i=0;i<n;i++){const a1=o[i],b=o[(i+1)%n],m=[(a1[0]+b[0])/2,(a1[1]+b[1])/2];if(!i){const z=o[n-1];p.moveTo((z[0]+a1[0])/2,(z[1]+a1[1])/2)}p.quadraticCurveTo(a1[0],a1[1],m[0],m[1])}p.closePath();return p};
// a sheet of paper; e = height above what lies under it
function sh(path,col,e=6,o={}){C.save();if(o.a!=null)C.globalAlpha*=o.a;
 if(e){C.shadowColor=o.sc||'rgba(28,12,6,.5)';C.shadowBlur=e*1.9*Z;C.shadowOffsetX=e*.75*Z;C.shadowOffsetY=e*1.15*Z}
 C.fillStyle=col;C.fill(path);C.shadowColor='transparent';
 if(o.flat!==1){C.fillStyle=GR;C.fill(path)}
 if(!o.noedge){C.save();C.clip(path);C.lineWidth=o.ew||4;C.strokeStyle='rgba(255,246,225,.33)';C.translate(1.2,1.6);C.stroke(path);C.translate(-3,-4);C.lineWidth=3;C.strokeStyle='rgba(30,12,4,.20)';C.stroke(path);C.restore()}
 C.restore()}
const at=(x,y,s,r,f)=>{C.save();C.translate(x,y);if(r)C.rotate(r);const z=Z;if(Array.isArray(s)){C.scale(s[0],s[1]);Z*=Math.abs(s[1])}else{C.scale(s,s);Z*=Math.abs(s)}f();Z=z;C.restore()};
const cam=(cx,cy,z,r,f)=>at(W/2,H/2,z,r,()=>{C.translate(-cx,-cy);f()});
const line=(x1,y1,x2,y2,w,col,dash)=>{C.save();C.strokeStyle=col;C.lineWidth=w;C.lineCap='round';if(dash)C.setLineDash(dash);C.beginPath();C.moveTo(x1,y1);C.lineTo(x2,y2);C.stroke();C.restore()};
function txt(s,x,y,size,col='#2a1a12',font='Alfa Slab One',al='center',sp=0){C.save();C.font=`${size}px "${font}"`;C.textAlign=al;C.textBaseline='middle';if(sp)C.letterSpacing=sp+'px';C.fillStyle=col;C.fillText(s,x,y);C.restore()}
function label(s,x,y,size,o={}){C.save();C.font=`${size}px "${o.font||'Alfa Slab One'}"`;const w=C.measureText(s).width+size*(o.px||.9),h=size*1.55;C.restore();
 at(x,y,o.s==null?1:o.s,o.r||0,()=>{sh(cut([[-w/2,-h/2],[w/2,-h/2+2],[w/2-3,h/2],[-w/2+2,h/2-2]],o.seed||3,4),o.bg||'#f3e6c8',o.e==null?9:o.e);txt(s,0,size*.05,size,o.col||'#2a1a12',o.font)})}
const pin=(x,y,r=9)=>{sh(ell(x,y,r,r),'#c99a3b',3,{ew:2});C.fillStyle='rgba(255,240,190,.8)';C.beginPath();C.arc(x-r*.3,y-r*.35,r*.25,0,7);C.fill()};
const glow=(x,y,r,col,a=1)=>{C.save();C.globalCompositeOperation='screen';C.globalAlpha=a;const g=C.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,'rgba(0,0,0,0)');C.fillStyle=g;C.fillRect(x-r,y-r,2*r,2*r);C.restore()};
const vig=(a=.55,cx=W/2,cy=820,r=1250,col='18,8,14')=>{const g=C.createRadialGradient(cx,cy,r*.28,cx,cy,r);g.addColorStop(0,`rgba(${col},0)`);g.addColorStop(1,`rgba(${col},${a})`);C.fillStyle=g;C.fillRect(0,0,W,H)};
const fillbg=c=>{C.fillStyle=c;C.fillRect(-3000,-3000,8000,8000);C.fillStyle=GR;C.fillRect(-3000,-3000,8000,8000)};
// hills: a layer whose top edge follows a sum of sines
const hill=(y,amp,seed,col,e=16,x0=-400,x1=1500)=>{const o=[[x0,y+1600]];for(let x=x0;x<=x1;x+=45)o.push([x,y+Math.sin(x*.0041+seed)*amp+Math.sin(x*.0113+seed*2.3)*amp*.35+(rnd(seed*9+x)-.5)*6]);o.push([x1,y+1600]);sh(poly(o),col,e)};
const hy=(x,y,amp,seed)=>y+Math.sin(x*.0041+seed)*amp+Math.sin(x*.0113+seed*2.3)*amp*.35;
const pine=(x,y,s,col,seed=1)=>at(x,y,s,jig(seed,.004),()=>{sh(rect(-7,-20,14,30),'#5b3a26',4);for(let i=0;i<3;i++){const w=62-i*15,yy=-15-i*44;sh(poly([[-w,yy],[w,yy+3],[2,yy-78]]),col,6)}});
const cloud=(x,y,s,seed=1,col='#f4ead2')=>at(x,y,s,0,()=>{line(0,-20,0,-900,3,'rgba(60,35,20,.55)');sh(poly([[-120,30],[-128,0],[-88,-26],[-60,-62],[-5,-72],[34,-48],[80,-52],[116,-16],[128,14],[112,32]],22),col,13)});
function car(x,y,s,o={}){at(x,y,s,(o.r||0)+jig(5,.006),()=>{
 line(-150,-20,150,-20,10,'#1d1512');sh(poly([[-160,-30],[-165,-85],[-70,-95],[-60,-180],[62,-180],[72,-95],[158,-88],[166,-30]],8),o.col||'#a9382b',10);
 sh(rect(-72,-196,150,18,6),'#2b2020',5);sh(poly([[-50,-100],[-44,-168],[4,-168],[4,-100]]),'#cfe0d6',2);sh(poly([[14,-100],[14,-168],[50,-168],[58,-100]]),'#cfe0d6',2);
 if(o.driver)at(-22,-100,.42,0,()=>head(o.driver));sh(rect(156,-76,22,24,8),'#e9c25a',4);
 for(const wx of[-104,104])at(wx,-18,1,(o.wheel||0),()=>{sh(ell(0,0,43,43),'#241a18',7);sh(ell(0,0,27,27),'#d9c69c',2);for(let i=0;i<4;i++){const a=i*Math.PI/4;line(Math.cos(a)*25,Math.sin(a)*25,-Math.cos(a)*25,-Math.sin(a)*25,4,'#5a3a24')}pin(0,0,7)})})}
// puppets: jointed paper people on a stick --------------------------------
function head(o){const S=o.skin||'#e8b48c',Hc=o.hair||'#5a3320';C.save();C.rotate((o.tilt||0)+jig(o.id||1,.008));
 if(o.backhair)o.backhair();
 sh(poly([[-26,66],[26,66],[30,118],[-30,118]]),shade(S,-.14),3);
 if(o.ears!==0){sh(ell(-86,6,20,27),shade(S,-.1),4);sh(ell(86,6,20,27),shade(S,-.1),4)}
 sh(poly(o.jaw||[[-84,-70],[-60,-104],[60,-104],[84,-70],[80,40],[48,92],[-48,92],[-80,40]],26),S,9);
 const lx=(o.look||0)*9,ly=(o.lookY||0)*7,bl=o.blink||((T*1.0+(o.id||1)*1.7)%3.1<.12);
 for(const sx of[-1,1]){const ex=sx*36;if(bl||(o.wink&&sx>0)){line(ex-15,2,ex+15,2,6,'#3a2018')}else{sh(ell(ex,0,19,22*(o.wide||1)),'#fbf3df',2,{ew:2});C.fillStyle='#1c1210';C.beginPath();C.arc(ex+lx,ly+1,9.5,0,7);C.fill();C.fillStyle='#fff';C.beginPath();C.arc(ex+lx-3,ly-3,2.8,0,7);C.fill()}
  at(ex,-36+(o.brow||0)*-10,1,sx*(o.anger||0)*.35,()=>sh(poly([[-24,-6],[24,-6],[22,6],[-22,6]],4),shade(Hc,-.15),3))}
 if(o.glasses){C.strokeStyle='#2a1c18';C.lineWidth=6;for(const sx of[-1,1]){C.beginPath();C.arc(sx*36,1,29,0,7);C.stroke()}line(-8,0,8,0,6,'#2a1c18')}
 if(o.monocle){C.strokeStyle='#c99a3b';C.lineWidth=6;C.beginPath();C.arc(36,1,29,0,7);C.stroke();line(62,14,78,92,3,'#c99a3b')}
 const m=o.talk?Math.abs(Math.sin(TS*19+(o.id||1)))*.9+.1:0;
 if(m>.15)sh(ell(0,58,18,5+m*15),'#6b1f1c',0,{noedge:1});else if(o.smile>0){C.strokeStyle='#6b2a20';C.lineWidth=6;C.lineCap='round';C.beginPath();C.arc(0,44,24,.35,2.8);C.stroke()}else if(o.smile<0){C.strokeStyle='#6b2a20';C.lineWidth=6;C.lineCap='round';C.beginPath();C.arc(0,76,22,3.6,5.82);C.stroke()}else line(-15,60,15,60,6,'#6b2a20');
 sh(poly([[-9,8],[8,8],[19,38],[-14,38]],7),shade(S,-.13),4);
 if(o.moustache)sh(poly([[-52,50],[-30,34],[0,40],[30,34],[52,50],[28,56],[0,50],[-28,56]],7),Hc,4);
 if(o.top)o.top();C.restore()}
const shade=(h,k)=>{const n=parseInt(h.slice(1),16),f=v=>Math.round(clamp(k<0?v*(1+k):v+(255-v)*k,0,255));return'#'+[(n>>16)&255,(n>>8)&255,n&255].map(v=>f(v).toString(16).padStart(2,'0')).join('')};
const HAIR={side:(c)=>()=>{sh(poly([[-92,-40],[-90,-104],[-40,-136],[52,-132],[94,-92],[90,-40],[72,-72],[20,-84],[-44,-74],[-74,-56]],14),c,6)},
 flat:(c)=>()=>{sh(poly([[-104,-74],[104,-74],[98,-92],[-98,-92]],6),c,8);sh(poly([[-78,-88],[78,-88],[70,-140],[-64,-144]],14),c,6);sh(poly([[-78,-88],[78,-88],[77,-102],[-77,-102]]),shade(c,-.35),2)},
 topper:(c)=>()=>{sh(poly([[-116,-78],[116,-78],[108,-98],[-108,-98]],6),c,9);sh(poly([[-76,-94],[76,-94],[84,-232],[-84,-232]],6),c,7);sh(poly([[-77,-94],[77,-94],[79,-124],[-79,-124]]),'#a9382b',2)},
 bun:(c)=>()=>{sh(ell(0,-138,34,30),c,6);sh(poly([[-94,-10],[-94,-90],[-46,-130],[46,-130],[94,-90],[94,-10],[76,-58],[0,-88],[-76,-58]],16),c,6)},
 fedora:(c)=>()=>{sh(poly([[-128,-62],[128,-62],[108,-88],[-108,-88]],10),c,10);sh(poly([[-74,-84],[74,-84],[58,-150],[0,-138],[-58,-150]],14),c,7);sh(poly([[-75,-84],[75,-84],[72,-104],[-72,-104]]),'#1a1212',2)}};
function limb(x,y,a,b,w,col,skin,o={}){at(x,y,1,a,()=>{const L=o.l1||120,M=o.l2||110;at(0,L,1,b,()=>{sh(poly([[-w*.42,-w*.4],[w*.42,-w*.4],[w*.36,M],[-w*.36,M]],8),shade(col,-.06),6);
   sh(poly([[-w*.44,M-16],[w*.44,M-16],[w*.42,M+6],[-w*.42,M+6]]),'#f3e6c8',3);
   if(!o.nohand){sh(ell(0,M+26,w*.42,w*.5),skin,5);if(o.point)sh(poly([[-9,M+30],[9,M+30],[7,M+86],[-7,M+86]],6),skin,4)}if(o.hold)at(0,M+34,1,-a-b,o.hold)});
  sh(poly([[-w*.5,-w*.35],[w*.5,-w*.35],[w*.44,L+w*.3],[-w*.44,L+w*.3]],12),col,8);pin(0,0,8);pin(0,L,7)})}
function puppet(o){at(o.x,o.y,o.s||1,(o.rot||0)+jig((o.id||1)+40,.004),()=>{if(o.flip)C.scale(-1,1);
 if(o.stick!==0){line(0,-60,0,o.stickLen||1500,16,'#7a5232');line(-4,-60,-4,o.stickLen||1500,3,'rgba(255,235,200,.35)')}
 const c=o.coat||'#2f5d62',S=o.skin||'#e8b48c';
 if(o.legs!==0)for(const sx of[-1,1]){sh(poly([[sx*42-30,-30],[sx*42+30,-30],[sx*40+24,150],[sx*40-24,150]]),shade(o.pants||'#4a3a35',sx<0?-.12:0),6);sh(poly([[sx*40-28,138],[sx*40+28,138],[sx*40+30+sx*14,170],[sx*40-30+sx*14,170]],8),'#221815',5)}
 if(o.L)limb(-104,-300,o.L[0],o.L[1],58,shade(c,-.16),S,o.Lo);
 sh(poly(o.dress?[[-92,-338],[92,-338],[106,-180],[150,10],[-150,10],[-106,-180]]:[[-100,-330],[-60,-348],[60,-348],[100,-330],[118,-190],[122,0],[-122,0],[-118,-190]],16),c,10);
 if(!o.dress){sh(poly([[-34,-348],[34,-348],[0,-216]]),'#f3e6c8',2);sh(poly([[-11,-334],[11,-334],[15,-250],[0,-228],[-15,-250]],3),o.tie||'#a9382b',3);
  sh(poly([[-62,-347],[-34,-350],[0,-210],[-26,-228]]),shade(c,.12),4);sh(poly([[62,-347],[34,-350],[0,-210],[26,-228]]),shade(c,.12),4);for(const by of[-160,-100,-40])sh(ell(0,by,8,8),shade(c,-.45),2,{ew:1})}
 else sh(poly([[-46,-342],[46,-342],[30,-306],[-30,-306]],8),'#f3e6c8',3);
 at(0,-448+(o.talk?Math.abs(Math.sin(TS*9))*-5:0),1,0,()=>head(o));
 if(o.R)limb(104,-300,o.R[0],o.R[1],58,c,S,o.Ro)})}
// a gloved hand reaching in, seen from above
function glove(x,y,s,r,col='#241c22',o={}){at(x,y,s,r,()=>{sh(poly([[60,-64],[1500,-120],[1500,120],[60,64]]),o.sleeve||'#3a3038',18);if(o.cuff!==0)sh(poly([[44,-72],[104,-76],[104,76],[44,72]],8),o.cuff||'#f3e6c8',10);
 const g=o.grip||0;[[-40,-66,.16],[-74,-24,.05],[-74,20,-.05],[-52,60,-.14]].forEach(([fx,fy,a],i)=>at(0,fy*.72,1,a,()=>sh(poly([[40,-19],[40,19],[-96+Math.abs(i-1.4)*16+g*44,17],[-96+Math.abs(i-1.4)*16+g*44,-17]],15),col,9)));
 sh(poly([[72,-66],[72,66],[-10,62],[-32,30],[-32,-30],[-10,-62]],18),col,8);at(20,-70,1,-.7+g*.5,()=>sh(poly([[26,-18],[26,20],[-74,16],[-74,-14]],14),col,11));for(const k of[-26,0,26])line(-4,k,34,k,4,'rgba(255,255,255,.13)')})}
const house=(x,y,s,wall,roof,seed=1,o={})=>at(x,y,s,jig(seed+9,.004),()=>{sh(poly([[-70,0],[-70,-110],[70,-110],[70,0]]),wall,8);sh(poly([[-90,-104],[90,-104],[48,-176],[-48,-176]],4),roof,9);sh(rect(-16,-62,32,62),'#4a2e22',2);for(const w of[-46,46])sh(rect(w-14,-84,28,30),o.lit?'#ffd778':'#cfe0d6',2)});
// captions ------------------------------------------------------
let CAP=[];
function buildCaps(tl){CAP=[];for(const l of tl.lines){const toks=l.text.split(/\s+/);let wi=0;const W2=[];for(const k of toks){const w=l.words[Math.min(wi,l.words.length-1)];W2.push([k,w[1],w[2]]);wi++}
  let g=[];const flush=()=>{if(g.length){CAP.push({s:g.map(q=>q[0]).join(' '),t0:g[0][1],t1:g[g.length-1][2],w:g});g=[]}};
  for(const q of W2){g.push(q);const s=g.map(z=>z[0]).join(' ');if(g.length>=3||s.length>=15||/[.,?!:;]$/.test(q[0]))flush()}flush()}
 for(let i=0;i<CAP.length;i++){const n=CAP[i+1];CAP[i].t1=n?Math.min(n.t0,CAP[i].t1+.35):CAP[i].t1+.5;const nl=tl.lines.find(l=>l.t0>CAP[i].t0+.01);if(nl)CAP[i].t1=Math.min(CAP[i].t1,nl.t0-.06)}}
function caps(y=1395){const c=CAP.find(c=>T>=c.t0-.02&&T<c.t1);if(!c)return;const s=c.s.replace(/[.,:;]$/,''),k=back(P(c.t0-.02,c.t0+.13));C.save();C.font='74px "Alfa Slab One"';const w=C.measureText(s).width+84;C.restore();const sc=Math.min(1,960/w)*mix(.86,1,k);
 at(W/2,y,sc,(rnd(c.t0*10)-.5)*.024,()=>{sh(cut([[-w/2,-66],[w/2,-64],[w/2-5,64],[-w/2+4,66]],c.t0*31,7),'#f7ecd2',14);C.save();C.font='74px "Alfa Slab One"';C.textBaseline='middle';C.textAlign='left';let x=-w/2+42;c.w.forEach((q,i)=>{const d=i==c.w.length-1?q[0].replace(/[.,:;]$/,''):q[0];C.fillStyle=T>=q[1]-.03&&T<(c.w[i+1]?c.w[i+1][1]-.03:9e9)?'#b3301f':'#2a1a12';C.fillText(d,x,5);x+=C.measureText(d+' ').width});C.restore()})}
