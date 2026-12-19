import numpy as np
A=np.fromfile('edit_small.gray',np.uint8).reshape(-1,108,192).astype(np.float32)
def onset(t,reg,back=2.5,fwd=1.0):
    x0,x1={'L':(0,75),'F':(0,192),'R':(120,192),'C':(40,150)}[reg]
    best=(0,t)
    for i in range(int((t-back)*10),int((t+fwd)*10)):
        if i<3 or i>=len(A): continue
        d=np.abs(A[i,:,x0:x1]-A[i-2,:,x0:x1]).mean()
        if d>best[0]: best=(d,i/10)
    return best[1]
import sys
for a in sys.argv[1:]:
    t,reg=a.split(':'); print(a, onset(float(t),reg))
