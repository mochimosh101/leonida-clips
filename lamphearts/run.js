let CUT=[],END=0;S.forEach(s=>{CUT.push(END);END+=s[0]});
function draw(t){T=t;C.setTransform(1,0,0,1,0,0);C.globalAlpha=1;C.globalCompositeOperation='source-over';C.fillStyle='#060a20';C.fillRect(0,0,W,H);let i=0;while(i<S.length-1&&t>=CUT[i+1])i++;C.save();S[i][1](t-CUT[i],S[i][0]);C.restore()}
