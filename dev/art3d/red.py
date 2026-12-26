"""the red team from the blue one: only the team's blue (strong, between cyan and blue) turns red, jeans and eyes stay"""
import cv2,numpy as np
def red(a,legs=False,lo=.26,top=228):
    if legs: return a
    c=a[...,:3].astype(np.float32)/255;h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);H,S,V=h[...,0],h[...,1],h[...,2]
    m=np.clip((S-lo)/.12,0,1)*np.clip((H-188)/6,0,1)*np.clip((top-H)/8,0,1)*np.clip((V-.10)/.08,0,1);m=cv2.GaussianBlur(m,(3,3),0)
    h[...,0]=3;h[...,1]=np.clip(S*1.04,0,.9);h[...,2]=np.clip(V*1.22+.02,0,1);r=cv2.cvtColor(h,cv2.COLOR_HSV2BGR);o=a.copy();o[...,:3]=np.clip((c*(1-m[...,None])+r*m[...,None])*255,0,255).astype(np.uint8);return o
if __name__=='__main__':
    o=[]
    for f in('borsuk0/U_10','borsuk0/L_r00','samodiva0/U_10','iskra0/U_10','borsuk0/head','samodiva0/head'):
        a=cv2.imread(f'fr/{f}.png',-1);
        for b in(a,red(a,'/L_' in f,.42 if 'head' in f else .26)):
            s=b[...,3:]/255.;b=(b[...,:3]*s+110*(1-s)).astype(np.uint8);b=b[60:380,80:400] if b.shape[0]>300 else b;o.append(cv2.resize(b,(400,400),interpolation=2))
    cv2.imwrite('w.png',cv2.vconcat([cv2.hconcat(o[:4]),cv2.hconcat(o[4:8]),cv2.hconcat(o[8:12])]))
