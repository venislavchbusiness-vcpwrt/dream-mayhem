import sys,cv2,numpy as np,os,json
sys.path.insert(0,'.')
from sheet import load
O='../../img';os.makedirs(O,exist_ok=True)
def f3(c):return np.array(c[::-1],np.float32)
def noise(h,w,s,seed,o=5):
    r=np.random.RandomState(seed);a=np.zeros((h,w),np.float32);k=.5
    for i in range(o):
        q=cv2.resize(r.rand(max(2,int(h/s))+2,max(2,int(w/s))+2).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a+=k*q;k*=.5;s/=2
    return (a-a.min())/(a.max()-a.min())
# sky
h,w=720,1600;y=np.linspace(0,1,h)[:,None,None];sky=f3((112,142,152))*(1-y)+f3((206,216,212))*y
n=noise(h,w,260,3);n2=noise(h,w,90,5);cl=np.clip((n*.75+n2*.35-.45)*2.2,0,1)[...,None];sky=sky*(1-cl*.62)+f3((206,216,216))*cl*.62
sh=np.clip((noise(h,w,200,9)-.55)*2.4,0,1)[...,None];sky*=1-.28*sh*(1-y)
yy,xx=np.mgrid[0:h,0:w];d=np.hypot((xx-w*.60)/w*1.6,(yy-h*.52)/h);sky+=np.exp(-(d/.22)**2)[...,None]*f3((74,58,30))
cv2.imwrite(f'{O}/sky.jpg',np.clip(sky,0,255).astype(np.uint8),[1,82])
HZ=f3((186,201,202))
# Vitosha: ridged heightfield lit from the left, behind the far city
W,H=2000,560;x=np.linspace(0,1,W);prof=.34*np.exp(-((x-.46)/.20)**2)+.20*np.exp(-((x-.62)/.16)**2)+.16*np.exp(-((x-.25)/.2)**2)+.07
rg=1-np.abs(noise(H,W,240,21)*2-1);rg2=1-np.abs(noise(H,W,80,23)*2-1);hh=prof*H*1.18+(rg[200]*46+rg2[300]*14)
mt=np.zeros((H,W,4),np.float32);yy=np.arange(H)[:,None];ins=1/(1+np.exp(-(yy-(H-hh))/1.2))
R=noise(H,W,150,31)*.6+rg*.7+rg2*.3;gx=cv2.Sobel(cv2.GaussianBlur(R,(0,0),2),cv2.CV_32F,1,0,ksize=5);lit=np.clip(.5-gx*.55,0,1)[...,None]
dep=np.clip((yy-(H-hh))/220,0,1)[...,None];sn=np.clip(1.15-dep*1.5+(rg2[...,None]-.5)*.9,0,1);rock=f3((92,108,114));snow=f3((236,242,244));c=(rock*(1-sn)+snow*sn)*(.62+.5*lit);fg=np.clip(.36+dep*.62,0,1);c=c*(1-fg)+HZ*fg
mt[...,:3]=c;mt[...,3]=ins*255
def fog(i,top,bot,blur=0,tint=HZ):
    i=i.astype(np.float32);h=i.shape[0];g=np.linspace(top,bot,h)[:,None,None];i[...,:3]=i[...,:3]*(1-g)+tint*g
    if blur:
        a=i[...,3:]/255;p=cv2.GaussianBlur(i[...,:3]*a,(0,0),blur);A=cv2.GaussianBlur(i[...,3],(0,0),blur)[...,None];i=np.dstack([p/np.maximum(A/255,1e-3),A])
    return i
far=fog(load('out/far.raw'),.66,.92,1.3);a=far[...,3:]/255;out=mt.copy();out[...,:3]=mt[...,:3]*(1-a)+far[...,:3]*a;out[...,3]=np.maximum(mt[...,3],far[...,3])
def wp(n,i,q=82):cv2.imwrite(f'{O}/{n}.webp',np.clip(i,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
wp('far',out,88);mid=fog(load('out/mid.raw'),.44,.80,1.0);wp('mid',mid,88)
A=load('out/arena.raw').astype(np.float32);A[...,:3]=np.clip((A[...,:3]-128)*1.08+124,0,255);T=A.shape[1]//10
for k in range(10):wp(f'a{k}',A[:,k*T:(k+1)*T],90)
for n in('furn','rotor','ring'):wp(n,load(f'out/{n}.raw'),84)
# mercs: one atlas per character and team, weapon included
AT={}
for i in range(12):
    L=i//2;nm=['head','torso','uarm','farm','thigh','shin'];ims=[load(f'out/{p}_{i}.raw') for p in nm]
    if L==0:nm+=['g0','g1','g2','g3'];ims+=[load(f'out/gun{k}_{i%2}.raw') for k in range(4)]
    else:nm.append('w');ims.append(load(f'out/w{L}_{i%2}.raw'))
    x=0;Hh=max(q.shape[0] for q in ims);cv=np.zeros((Hh,sum(q.shape[1]+4 for q in ims),4),np.uint8)
    for p,q in zip(nm,ims):cv[:q.shape[0],x:x+q.shape[1]]=q;AT[f'{p}_{i}']=[x,0,q.shape[1],q.shape[0]];x+=q.shape[1]+4
    wp(f'm{i}',cv,84)
json.dump(AT,open('atlas.json','w'));print('atlas',len(AT))
prev=sky[:700,:1600].copy()
for im,yy in((out,150),(mid,-60)):
    i=im[:, :1600];y0=yy;h=min(700-max(y0,0),i.shape[0]+min(y0,0));s=i[max(-y0,0):max(-y0,0)+h];a=s[...,3:]/255;t=max(y0,0);prev[t:t+h]=prev[t:t+h]*(1-a)+s[...,:3]*a
cv2.imwrite('out/preview.jpg',np.clip(prev,0,255).astype(np.uint8),[1,85])
# smoke, fire and muzzle sprites with real volume
def puff(seed,fire):
    s=160;yy,xx=np.mgrid[0:s,0:s];u=(xx-s/2)/(s/2);v=(yy-s/2)/(s/2);n=noise(s,s,60,seed,5);r=np.hypot(u,v)+(n-.5)*.95;a=np.clip((.78-r)*2.6,0,1)
    hgt=np.sqrt(np.clip(1-(r/.85)**2,0,1))+n*.55;gx=cv2.Sobel(cv2.GaussianBlur(hgt.astype(np.float32),(0,0),2.2),cv2.CV_32F,1,0);gy=cv2.Sobel(cv2.GaussianBlur(hgt.astype(np.float32),(0,0),2.2),cv2.CV_32F,0,1);l=np.clip(.62-gy*1.15-gx*.45,0,1.2)[...,None]
    if fire:
        k=cv2.GaussianBlur(np.clip(1.08-r*1.05+(n-.5)*1.5,0,1).astype(np.float32),(0,0),1.6)[...,None];s1=np.clip((k-.12)/.42,0,1);s2=np.clip((k-.55)/.40,0,1);c=f3((120,26,6))*(1-s1)+f3((250,128,28))*s1;c=c*(1-s2)+f3((255,236,170))*s2;c=c*(.55+.55*l)
    else:c=f3((196,204,206))*(.34+.72*l)
    return np.dstack([c,(a**(.8 if fire else 1.1))*255])
def muz(seed):
    s=160;yy,xx=np.mgrid[0:s,0:s*2];u=xx/(s*2);v=(yy-s/2)/(s/2);n=noise(s,s*2,46,seed,4);w=.44*np.sin(np.pi*np.clip(u*1.02,0,1)**.55)*(1-u*.72);r=np.abs(v)+(n-.5)*.34;k=np.clip(1-r/np.maximum(w,.02),0,1)*np.clip(u*14,0,1);st=np.exp(-(np.abs(v)-u*1.35)**2/.006)*np.exp(-u*5)*.8;k=np.clip(k+st,0,1)[...,None]
    c=np.where(k>.5,f3((255,246,208))*1.,f3((255,170,58))*1.);return np.dstack([cv2.GaussianBlur(c.astype(np.float32),(0,0),3),np.clip(k[...,0]*2.1,0,1)*255])
wp('fx',np.vstack([np.hstack([puff(40+i,0) for i in range(4)]),np.hstack([puff(60+i,1) for i in range(4)]),np.hstack([muz(80),muz(83)])]),88)
