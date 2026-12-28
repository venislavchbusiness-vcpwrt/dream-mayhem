# out/blocks.raw -> img/c0..c9.webp (the ground of Panelki), out/city.raw -> img/dusk.jpg (sunset, Vitosha, far blocks) and img/city.webp (the rows behind)
import cv2,numpy as np,sys
from sheet import load
c3=lambda h:np.array([h&255,h>>8&255,h>>16&255],np.float32)
def noise(h,w,s,seed,o=5):
    r=np.random.RandomState(seed);a=np.zeros((h,w),np.float32);k=.5
    for i in range(o):
        a+=k*cv2.resize(r.rand(max(2,int(h/s))+2,max(2,int(w/s))+2).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);k*=.5;s/=2
    return (a-a.min())/(a.max()-a.min())
H,W=800,1920;y=np.linspace(0,1,H)[:,None,None];stops=[(0,0x2f3658),(.28,0x7a4f78),(.48,0xd4685a),(.64,0xf6a052),(.76,0xffd488),(1,0xffe2a6)]
sky=np.zeros((H,1,3),np.float32)
for (a,p),(b,q) in zip(stops,stops[1:]):
    t=np.clip((y-a)/(b-a),0,1);m=(y>=a)&(y<=b);sky=np.where(m,c3(p)*(1-t)+c3(q)*t,sky)
sky=np.repeat(sky,W,1);yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
n=cv2.resize(noise(H,W//4,70,3),(W,H));n2=noise(H,W,60,8);cl=np.clip((n*.8+n2*.35-.52)*3,0,1)*np.clip(1.25-yy/H*1.25,0,1);lit=np.clip(cv2.Sobel(cv2.GaussianBlur(n,(0,0),6),cv2.CV_32F,0,1,ksize=5)*3+.5,0,1)
cc=c3(0x54406a)*(1-lit[...,None])+c3(0xff9a6a)*lit[...,None];sky=sky*(1-cl[...,None]*.72)+cc*cl[...,None]*.72
sx,sy=W*.5,H*.71;d=np.hypot(xx-sx,yy-sy);sky+=np.exp(-(d/170)**2)[...,None]*c3(0x6a4a20)+np.exp(-(d/520)**2)[...,None]*c3(0x3a2008);sun=np.clip((58-d)/2.5,0,1)[...,None];sky=sky*(1-sun)+c3(0xfff3cc)*sun
x=np.linspace(0,1,W);mt=.30*np.exp(-((x-.30)/.17)**2)+.18*np.exp(-((x-.52)/.2)**2)+.1*np.exp(-((x-.82)/.16)**2)+.05;top=H*(.84-mt*.72)-noise(4,W,120,5)[1]*26;ins=1/(1+np.exp(-(yy-top)/1.4))
mc=c3(0x5d4668)*(1-np.clip((yy-top)/260,0,1))[...,None]+c3(0xc07860)*np.clip((yy-top)/260,0,1)[...,None];sky=sky*(1-ins[...,None])+mc*ins[...,None]
C=load('out/city.raw').astype(np.float32)
def layer(scale,x0,base,fog,al,flip):
    global sky
    i=cv2.resize(C[:,::-1] if flip else C,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA);h,w=i.shape[:2];k=np.zeros((H,W,4),np.float32);t=base-h;xs=max(0,x0);e=min(W,x0+w);k[max(0,t):min(H,base),xs:e]=i[max(0,-t):min(h,H-t),xs-x0:e-x0];a=k[...,3:]/255*al;L=k[...,:3].max(2,keepdims=True);em=np.clip((L-205)/40,0,1);col=k[...,:3]*np.array([.62,.5,.62])*(1-fog)+c3(0xd98860)*fog;col=col*(1-em*.7)+c3(0xffd080)*em*.7;sky=sky*(1-a)+col*a
layer(.42,-40,H+70,.72,1,False);layer(.42,740,H+70,.72,1,True);layer(.42,1460,H+70,.72,1,False);layer(.62,-120,H+190,.52,1,True);layer(.62,1010,H+190,.52,1,False)
cv2.imwrite('../../img/dusk.jpg',np.clip(cv2.GaussianBlur(sky,(0,0),.9),0,255).astype(np.uint8),[1,84])
a=C[...,3:];L=C[...,:3].max(2,keepdims=True);em=np.clip((L-205)/40,0,1);h=np.linspace(0,1,C.shape[0])[:,None,None];fog=.16+.30*h;c=C[...,:3]*np.array([.50,.42,.50]);c=c*(1-fog)+c3(0xb8705a)*fog;c=c*(1-em*.75)+c3(0xffc46a)*em*.75;cv2.imwrite('../../img/city.webp',np.clip(np.dstack([cv2.GaussianBlur(c,(0,0),.8),a]),0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82])
A=load('out/blocks.raw').astype(np.float32);A[...,:3]=np.clip(((A[...,:3]-128)*1.08+120)*np.array([.84,.95,1.08]),0,255);T=A.shape[1]//10
for k in range(10):cv2.imwrite(f'../../img/c{k}.webp',np.clip(A[:,k*T:(k+1)*T],0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
# a look at the whole thing
w=1800;S=cv2.resize(sky,(w,int(w*H/W)));Q=np.dstack([c,a]);Q=cv2.resize(Q,(w,int(w*Q.shape[0]/Q.shape[1])));B=cv2.resize(A,(w,int(w*A.shape[0]/A.shape[1])),interpolation=cv2.INTER_AREA);h=B.shape[0];o=S[:h].copy()
for i,t in((Q,h-Q.shape[0]+190),(B,0)):
    z=np.zeros((h,w,4),np.float32);q=i[max(0,-t):h-t];z[max(t,0):max(t,0)+q.shape[0]]=q[:h-max(t,0)];m=z[...,3:]/255;o=o*(1-m)+z[...,:3]*m
cv2.imwrite('/tmp/panelki.jpg',np.clip(o,0,255).astype(np.uint8),[1,88])
