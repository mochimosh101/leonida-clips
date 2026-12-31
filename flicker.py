import glob,numpy as np
from PIL import Image
F=sorted(glob.glob("seq_all/*.png")); A=[np.asarray(Image.open(f).convert("L").resize((270,480)),np.float32) for f in F]; L=[60,24,24,23,24,23,24,23,24,23,42]; s=0
for i,n in enumerate(L):
    m=[a.mean() for a in A[s:s+n]]; d=[np.abs(A[k+1]-A[k]).mean() for k in range(s,s+n-1)]; print(i+1,"brightness %.1f-%.1f, largest step %.2f"%(min(m),max(m),max(abs(np.diff(m)))),"change %.2f max %.2f"%(np.mean(d),max(d))); s+=n
