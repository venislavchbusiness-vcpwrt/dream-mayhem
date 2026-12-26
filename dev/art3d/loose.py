"""finds anything floating: pieces not connected to the body, per layer and with legs and upper body put together"""
import cv2,json,glob,sys,numpy as np,os
os.chdir(os.path.dirname(os.path.abspath(__file__)));bad=0;show=[]
for d in sorted(sys.argv[1:] or [os.path.basename(p[:-1]) for p in glob.glob('fr/*/')]):
    if not os.path.exists(f'fr/{d}/j.json'): continue
    J=json.load(open(f'fr/{d}/j.json'));A={n:cv2.imread(f'fr/{d}/{n}.png',-1)[...,3] for n in J if n not in('head','hero')}
    def parts(m,near):
        k,l,s,c=cv2.connectedComponentsWithStats((m>40).astype(np.uint8),connectivity=8);b=1+np.argmax(s[1:,4]);D=cv2.distanceTransform((l!=b).astype(np.uint8),cv2.DIST_L2,5);r=[]
        for i in range(1,k):
            if i!=b and s[i,4]>=6:
                gap=float(D[l==i].min())
                if gap>near: r.append((int(s[i,4]),round(gap,1),tuple(int(v) for v in c[i])))
        return r
    for n in J:
        if n not in A: continue
        r=parts(A[n],2.5)
        if r: bad+=1;print(d,n,r);show.append((d,n))
    ls=[n for n in A if n[0]=='L'];us=[n for n in A if n[0]=='U'];c=0
    for l in ls:
        for u in us[::3]:
            dy=J[l]['root'][1]-J[u]['root'][1];m=np.maximum(A[l],cv2.warpAffine(A[u],np.float32([[1,0,0],[0,1,dy]]),(420,420)));c+=1;r=parts(m,2.5)
            if r: bad+=1;print(d,l,'+',u,r)
    print(d,'frames',len(A),'combinations',c)
print('LOOSE PIECES:',bad)
