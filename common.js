// Sets, props and timing shared by every episode
let L={};const w=(id,i)=>L[id].words[Math.min(i,L[id].words.length-1)][1];
const wall=(c,c2)=>{fillbg(c);for(let x=-600;x<1800;x+=120)sh(rect(x,-1200,46,3400,0),c2,0,{noedge:1,a:.5})};
const desk=(y,c='#7a4a2c')=>{sh(cut([[-400,y],[1500,y-6],[1500,y+1500],[-400,y+1500]],5,4),c,26);for(let i=0;i<5;i++)line(-300,y+70+i*92,1400,y+66+i*92,3,'rgba(40,18,8,.22)')};
// a flat road map: seed keeps two copies identical
function mapArt(x,y,ww,hh,o={}){at(x,y,o.s||1,o.r||0,()=>{sh(cut([[-ww/2,-hh/2],[ww/2,-hh/2],[ww/2,hh/2],[-ww/2,hh/2]],2,3),o.bg||'#efe0b8',o.e==null?14:o.e);C.save();C.clip(rect(-ww/2+16,-hh/2+16,ww-32,hh-32));
  const X=u=>-ww/2+u*ww,Y=v=>-hh/2+v*hh;const pa=(pts,wd,col)=>{C.strokeStyle=col;C.lineWidth=wd;C.lineJoin='round';C.lineCap='round';C.beginPath();pts.forEach((q,i)=>i?C.lineTo(X(q[0]),Y(q[1])):C.moveTo(X(q[0]),Y(q[1])));C.stroke()};
  C.fillStyle='rgba(120,150,90,.30)';for(const q of[[.2,.25,.16],[.75,.2,.14],[.82,.72,.18],[.25,.8,.17]]){C.beginPath();C.ellipse(X(q[0]),Y(q[1]),q[2]*ww,q[2]*hh*.7,.4,0,7);C.fill()}
  pa([[-.05,.62],[.15,.55],[.3,.6],[.45,.5],[.62,.56],[.8,.44],[1.05,.5]],20,'#7fa9ad');
  const R=[[[.05,-.05],[.14,.2],[.3,.36],[.5,.42],[.66,.6],[.7,.8],[.84,1.05]],[[-.05,.4],[.14,.42],[.3,.36],[.44,.18],[.6,.1],[.72,-.05]],[[.5,.42],[.72,.34],[1.05,.28]],[[.3,.36],[.26,.62],[.36,.86],[.3,1.05]],[[.66,.6],[.36,.86]]];
  for(const r of R){pa(r,13,'#8d3a26');pa(r,6,'#f0cf83')}
  C.restore();for(const t of o.towns||[['MILLBROOK',.3,.36],['HARLOW',.36,.86],['PORT VALE',.72,.34]]){sh(ell(X(t[1]),Y(t[2]),13,13),'#2a1a12',2);txt(t[0],X(t[1]),Y(t[2])-34,o.fs||28,'#2a1a12','Special Elite')}
  if(o.agloe){const k=typeof o.agloe==='number'?o.agloe:1;at(X(.66),Y(.6),back(k),0,()=>{sh(ell(0,0,15,15),'#b3301f',3);label('AGLOE',0,-54,o.afs||40,{bg:'#f7ecd2',col:'#b3301f',e:7})})}
  if(o.fold!==0)for(const q of[.333,.667]){const g=C.createLinearGradient(X(q)-16,0,X(q)+16,0);g.addColorStop(0,'rgba(60,30,10,0)');g.addColorStop(.5,'rgba(60,30,10,.22)');g.addColorStop(.52,'rgba(255,250,230,.35)');g.addColorStop(1,'rgba(255,250,230,0)');C.fillStyle=g;C.fillRect(X(q)-16,-hh/2,32,hh)}})}
function trap(x,y,s,snap,o={}){at(x,y,s,o.r||0,()=>{if(!o.over){sh(cut([[-250,-150],[250,-150],[254,150],[-254,150]],4,3),'#c7995f',20);for(let i=0;i<5;i++)line(-232,-110+i*54,232,-114+i*54,3,'rgba(90,48,16,.22)')}
  if(!o.over)sh(poly([[70,-62],[190,-62],[206,0],[190,62],[70,62]],10),'#a9adad',7);if(o.bait!==0&&!o.over)label('AGLOE',132,0,44,{bg:'#f7ecd2',col:'#b3301f',r:-.05,e:6});
  if(o.noloop)return;
  C.save();C.lineCap='round';C.lineJoin='round';C.shadowColor='rgba(25,10,4,.5)';C.shadowBlur=14*Z;C.shadowOffsetY=(8+26*Math.sin(clamp(snap)*3.14))*Z;C.strokeStyle='#6a7074';C.lineWidth=15;const k=mix(-1,1,snap),e=k*218;C.beginPath();C.moveTo(0,-112);C.lineTo(e,-118);C.lineTo(e,118);C.lineTo(0,112);C.stroke();C.shadowColor='transparent';C.strokeStyle='rgba(255,255,255,.45)';C.lineWidth=4;C.beginPath();C.moveTo(0,-115);C.lineTo(e-3,-121);C.lineTo(e-3,115);C.stroke();C.restore();
  line(0,-134,0,134,12,'#555b5f');for(let i=0;i<7;i++){for(const q of[-1,1])sh(rect(-20,q*(44+i*11)-4,40,9,4),i%2?'#8d9497':'#767d81',3,{ew:1})}for(const q of[-138,138])pin(0,q,10)})}
// things lying at the front of a desk
function props(y=1560,v=0){at(170,y+60,1,-.35,()=>{sh(rect(-210,-15,380,30,4),'#e9c25a',12);sh(poly([[170,-15],[222,0],[170,15]]),'#f3e6c8',10);sh(poly([[206,-5],[222,0],[206,5]]),'#2a1a12',0);sh(rect(-236,-15,34,30,5),'#c9705c',10)});
  at(880,y+70,1,0,()=>{sh(ell(0,0,118,118),'#f7ecd2',18);sh(ell(0,0,84,84),'#e9dcc0',5);sh(ell(0,0,70,70),'#5a3423',2);C.strokeStyle='rgba(255,240,215,.35)';C.lineWidth=6;C.beginPath();C.arc(-6,-6,48,3.6,4.9);C.stroke();sh(rect(108,-20,56,40,18),'#f7ecd2',12)});
  if(v)at(560,y+150,1,.2,()=>{sh(rect(-150,-22,300,44,4),'#d9b06a',12);for(let i=0;i<15;i++)line(-140+i*20,-22,-140+i*20,i%5?-8:2,3,'#5a3a24')})}
const tuft=(x,y,s,seed,fl)=>at(x,y,s,0,()=>{for(let i=0;i<5;i++)at((i-2)*15,0,1,(i-2)*.2+jig(seed+i,.02),()=>sh(poly([[-9,8],[9,8],[2,-74-rnd(seed+i)*36]]),fl==='n'?'#2c4a3a':i%2?'#6f8a45':'#5d7a3c',6));if(fl&&fl!=='n')for(const q of[-1,1])at(q*30,-72,1,0,()=>{for(let i=0;i<5;i++)sh(ell(Math.cos(i*1.257)*15,Math.sin(i*1.257)*15,12,12),fl,3,{ew:1});sh(ell(0,0,9,9),'#e9c25a',2,{ew:1})})});
const meadow=(n)=>{for(let i=0;i<13;i++){const y=1480+(i%4)*120+rnd(i)*40;tuft(rnd(i*3+1)*1180-50,y,1+(i%4)*.22,i*9+2,n?'n':[0,'#f3e6c8','#c9705c',0][i%4])}};
const mountains=(cx=0,night=0)=>{fillbg(night?'#2c3a57':'#e9b98a');at(-cx*.1,0,1,0,()=>{if(night){for(let i=0;i<26;i++)sh(ell(rnd(i)*1300-100,rnd(i+50)*620+60,4+rnd(i+9)*4,4+rnd(i+9)*4),'#f4e3b0',2,{noedge:1});sh(blob(820,330,92,3,16,.02),'#f4e3b0',14)}else sh(blob(800,400,112,3,16,.02),'#f7dfa0',14)});
  const cs=night?['#46557a','#394a68','#2d4552','#233a40']:['#c98d74','#9c7a72','#6f7f69','#55714f'];
  at(-cx*.2,0,1,0,()=>hill(600,90,1.2,cs[0],18));at(-cx*.35,0,1,0,()=>hill(730,80,3.9,cs[1],20));at(-cx*.6,0,1,0,()=>{hill(880,55,5.4,cs[2],22);for(let i=0;i<13;i++){const x=-300+i*140+rnd(i)*50;pine(x,hy(x,880,55,5.4)+18,.62+rnd(i+4)*.25,shade(cs[2],-.2),i+30)}})};
// the crossroads seen as a tabletop set
function cross(cx,night,f){mountains(cx,night);at(-cx,0,1,0,()=>{hill(1010,16,2,night?'#3f5238':'#93a35c',24);
  const rc=night?'#6f6250':'#d3ab74';sh(poly([[455,1010],[545,1010],[800,2100],[180,2100]]),rc,5);sh(poly([[-500,1190],[1600,1130],[1600,1235],[-500,1310]]),rc,5);for(let i=0;i<9;i++)line(500+(rnd(i)-.5)*30,1040+i*46,500+(rnd(i)-.5)*30,1062+i*46,5,'rgba(90,50,20,.28)');
  for(let i=0;i<7;i++){pine([-60,60,170,820,930,1040,1150][i],1110+rnd(i)*36,.9+rnd(i+2)*.3,night?'#23402f':'#46663c',i)}for(let i=0;i<8;i++)tuft([-20,90,150,250,800,900,980,1080][i],1400+(i*97)%330,1.15,i*7,[0,'#f3e6c8','#c9705c'][i%3]);f&&f()})}
const lodge=(x,y,s,o={})=>at(x,y,s,jig(77,.002),()=>{sh(poly([[-270,0],[-270,-210],[270,-210],[270,0]]),'#8a5a34',16);for(let i=0;i<5;i++)line(-266,-34-i*42,266,-34-i*42,5,'rgba(50,24,8,.45)');sh(poly([[-330,-196],[330,-196],[210,-372],[-210,-372]],6),'#7d2f24',18);sh(rect(130,-430,54,110),'#8d8378',8);
  if(o.smoke!==0)for(let i=0;i<3;i++){const u=((TS*.35+i/3)%1);sh(blob(158+u*50,-450-u*170,26+u*30,i+2),'#f4ead2',5,{a:1-u})}
  sh(rect(-46,-130,92,130),'#3e2417',5);sh(ell(28,-62,7,7),'#e9c25a',2);for(const q of[-170,170]){sh(rect(q-52,-150,104,88),o.lit?'#ffcf6b':'#cfe0d6',4);line(q,-150,q,-62,6,'#4a2a18');line(q-52,-106,q+52,-106,6,'#4a2a18')}
  if(o.fig)at(170,-62,.3,0,()=>{C.fillStyle='#4a2a18';C.beginPath();C.arc(Math.sin(TS*.8)*50,-190,56,0,7);C.fill();C.fillRect(Math.sin(TS*.8)*50-84,-150,168,150)});
  if(o.sign!=null&&o.sign>0)at(0,-262,1,0,()=>{line(-120,-60,-120,-20,5,'#2a1a12');line(120,-60,120,-20,5,'#2a1a12');at(0,-6,back(o.sign),(1-o.sign)*.5+jig(8,.006),()=>label('AGLOE LODGE',0,0,58,{bg:'#f3e6c8',col:'#2a1a12',e:12}))})});
const X=(k,x,y)=>{if(k<=0)return;const q=104;line(x-q,y-q,x-q+2*q*Math.min(1,k*2),y-q+2*q*Math.min(1,k*2),34,'#b3301f');if(k>.5)line(x+q,y-q,x+q-2*q*(k*2-1),y-q+2*q*(k*2-1),34,'#b3301f')};
let CUTS=[],CAPY=1395; // a scene can move its caption by setting CAPY

function setup(tl){L={};tl.lines.forEach(l=>L[l.id]=l);buildCaps(tl);CUTS=SC.map(s=>({t:s[0]==='n01'?0:L[s[0]].t0+(typeof s[1]==='function'?s[1]():s[1])-.06,f:s[2]}));CUTS.forEach((c,i)=>c.e=i<CUTS.length-1?CUTS[i+1].t:tl.dur)}
function draw(t){T=t;TS=Math.floor(t*12)/12;Z=1;C.setTransform(1,0,0,1,0,0);C.globalAlpha=1;C.clearRect(0,0,W,H);let i=0;while(i<CUTS.length-1&&t>=CUTS[i+1].t)i++;CAPY=1395;C.save();CUTS[i].f(t-CUTS[i].t,CUTS[i].e-CUTS[i].t);C.restore();Z=1;caps(CAPY)}
