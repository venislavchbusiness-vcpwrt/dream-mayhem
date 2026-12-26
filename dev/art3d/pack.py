"""packs the rendered frames for the game: one sheet per merc and team, trimmed, brighter for small size."""
import cv2,json,sys,os,numpy as np
from PIL import Image
from red import red
H_=os.path.dirname(os.path.abspath(__file__));os.chdir(H_);OUT=H_+'/../../img/';AF=H_+'/../art/atlas.json'
N=['borsuk','yastreb','kuker','panela','iskra','samodiva'];K=4.35/(420/27.)*1.0
G={'samodiva':(1.02,1.10),'kuker':(.68,1.2),'borsuk':(.70,1.18)}
# in the match: a bit deeper than in the menu, about as dark as the first mercs were, so they stand out from the pale fog
GM=dict(borsuk=(.76,1.14),yastreb=(.80,1.14),kuker=(.75,1.16),panela=(.86,1.10),iskra=(1.0,1.04),samodiva=(1.12,1.05))
def rd(f,n,g=None,t=0):
    a=cv2.imread(f,-1);a=red(a,'/L_' in f,.42 if 'head' in f else .36 if n=='panela' else .26,211 if n=='panela' else 228) if t else a;ga,gn=g or G.get(n,(.72,1.18));al=a[...,3].astype(np.float32)/255;c=a[...,:3].astype(np.float32)/255
    c=np.clip(c**ga*gn,0,1);c=1-(1-c)*1. ;m=c.mean(2,keepdims=True);c=np.clip(m+(c-m)*1.1,0,1)
    a[...,:3]=(c*255).astype(np.uint8);return a
def edge(a,keep=None,w=5):
    al=a[...,3].astype(np.float32)/255;d=cv2.GaussianBlur(cv2.dilate(al,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(w,w))),(3,3),0)*.92
    if keep is not None:  # no line across the waist, where the two pictures meet
        yy,xx=np.mgrid[:a.shape[0],:a.shape[1]];d*=np.clip((np.hypot((xx-keep[0])*.8,yy-keep[1]-8)-34)/14,0,1)
    o=al+(d*(1-al));c=a[...,:3].astype(np.float32)*al[...,None]+np.float32((26,20,14))*(d*(1-al))[...,None];r=np.zeros_like(a);r[...,3]=(np.clip(o,0,1)*255).astype(np.uint8);r[...,:3]=np.clip(c/np.maximum(o,1e-3)[...,None],0,255).astype(np.uint8);return r
SC=.62  # a phone shows about 1.3 px per px of the world, the pictures hold 2.2: sharp, light and quick. PXW in art.js must match
AT={}
for i,n in enumerate(N):
    for t in(0,1):
        d=f'fr/{n}0/'
        if not os.path.exists(d+'j.json'):
            continue
        J=json.load(open(d+'j.json'));fr=[]
        for q in J:
            if q in('head','hero','L_up','L_down','L_kick','L_tuck') or (t and q[0]=='L'):continue  # the legs are shared by both teams
            a=edge(rd(d+q+'.png',n,GM[n],t),J[q]['root'] if q[0]=='U' else None);ys,xs=np.where(a[...,3]>5);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;x0-=2;y0-=2;p=np.zeros((int(np.ceil((y1-y0+4)*SC)),int(np.ceil((x1-x0+4)*SC)),4),np.uint8);hh,ww=round(p.shape[0]/SC),round(p.shape[1]/SC);b=np.zeros((hh,ww,4),np.float32);cut=a[max(y0,0):y0+hh,max(x0,0):x0+ww].astype(np.float32);cut[...,:3]*=cut[...,3:]/255;oy,ox=max(-y0,0),max(-x0,0);cut=cut[:hh-oy,:ww-ox];b[oy:oy+cut.shape[0],ox:ox+cut.shape[1]]=cut;b=cv2.resize(b,(p.shape[1],p.shape[0]),interpolation=cv2.INTER_AREA);b[...,:3]=b[...,:3]/np.maximum(b[...,3:]/255,1e-3);p[:]=np.clip(b,0,255);fr.append([q,p,x0,y0,J[q]])
        fr.sort(key=lambda f:-f[1].shape[0]);W=1024;x=y=h=0;pos=[]
        for f in fr:
            s=f[1].shape
            if x+s[1]+2>W:x=0;y+=h;h=0
            pos.append((x,y));x+=s[1]+2;h=max(h,s[0]+2)
        S=np.zeros((y+h,W,4),np.uint8);M={}
        for f,(x,y) in zip(fr,pos):
            q,a,x0,y0,j=f;S[y:y+a.shape[0],x:x+a.shape[1]]=a;r=j['root'];o=j['o'];an=o if q[0]=='L' else r
            M[q]=[x,y,a.shape[1],a.shape[0],round((x0-an[0])*K,2),round((y0-an[1])*K,2)]+([round((r[0]-o[0])*K,2),round((r[1]-o[1])*K,2)] if q[0]=='L' else [round((j['mz'][0]-r[0])*K,2),round((j['mz'][1]-r[1])*K,2)])
        L=i*2+t;AT['m%d'%L]=M;Image.fromarray(cv2.cvtColor(S,cv2.COLOR_BGRA2RGBA)).save(OUT+'m%d.webp'%L,quality=76,alpha_quality=80,method=6);print(n,t,S.shape,os.path.getsize(OUT+'m%d.webp'%L)//1000,'KB')
        if t==0:
            a=edge(rd(d+'hero.png',n),None,5);s=900/27.;o=[J['L_idle']['o'][0]*900/420,J['L_idle']['o'][1]*900/420];ys,xs=np.where(a[...,3]>5);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
            Image.fromarray(cv2.cvtColor(a[y0:y1,x0:x1],cv2.COLOR_BGRA2RGBA)).save(OUT+'h%d.webp'%i,quality=86,method=6);k=K*420/900;AT['h%d'%i]=[round((x0-o[0])*k,2),round((y0-o[1])*k,2),round((x1-x0)*k,2),round((y1-y0)*k,2)]
H=np.zeros((400,1200,4),np.uint8)
for i,n in enumerate(N):
    for t in(0,1):
        f=f'fr/{n}0/head.png'
        if os.path.exists(f):H[t*200:t*200+200,i*200:i*200+200]=cv2.resize(rd(f,n,None,t),(200,200),interpolation=cv2.INTER_AREA)
Image.fromarray(cv2.cvtColor(H,cv2.COLOR_BGRA2RGBA)).save(OUT+'heads.webp',quality=86,method=6)
json.dump(AT,open(AF,'w'),separators=(',',':'));print('atlas',os.path.getsize(AF)//1000,'KB')
