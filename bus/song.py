"""The last bus choir: who sings what and when. Writes song.json, used by the drawing and by the sound."""
import json
N=[]; add=lambda v,t,d,k,w="a":N.append(dict(v=v,t=round(t,3),d=d,k=k,w=w))
add("loaf",5.6,2.35,57,"u"); add("owl",6.3,1.65,60,"u"); add("mop",7.0,.95,65,"u"); add("bin",7.45,.22,41,"o"); add("bin",7.7,.22,48,"o")
q=.72; C=[(41,57,60,65,69,72),(38,57,62,65,69,69),(46,58,62,65,70,74),(48,58,60,64,70,76),(41,57,60,65,72,77)]
for i,(b,l,o,m,h,s) in enumerate(C):
    t=8.0+i*q; d=q*.92 if i<4 else 12.42-t
    for v,k in(("loaf",l),("owl",o),("mop",m),("torch",h),("moths",s)): add(v,t,d,k,"a" if i in(0,4) else "o")
    add("long",t,d,b,"o")
    for z in range(2 if i<4 else 4): add("bin",t+z*q/2,.2,b+(7 if z%2 else 0),"o")
add("nib",13.65,.95,81,"a")
json.dump(dict(notes=N,bell=12.45,end=16),open("song.json","w")); open("song.js","w").write("window.SONG="+open("song.json").read())
