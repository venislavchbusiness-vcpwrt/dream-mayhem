import numpy as np,cv2,sys,glob
def load(f):
    b=open(f,'rb').read();w,h=np.frombuffer(b[:8],np.int32);return cv2.cvtColor(np.frombuffer(b[8:],np.uint8).reshape(h,w,4),cv2.COLOR_RGBA2BGRA)
if __name__=='__main__':
    d=sys.argv[1];rows=[]
    for L in range(6):
        r=[]
        for n in['head','torso','uarm','farm','thigh','shin']:
            i=load(f'{d}/{n}_{L}.raw');s=300/i.shape[0];i=cv2.resize(i,None,fx=s,fy=s);bg=np.full(i.shape[:2]+(3,),(150,140,120),np.uint8);a=i[...,3:]/255.;r.append((i[...,:3]*a+bg*(1-a)).astype(np.uint8))
        rows.append(np.hstack(r))
    w=min(r.shape[1] for r in rows);cv2.imwrite(sys.argv[2],np.vstack([r[:,:w] for r in rows]),[1,85])
