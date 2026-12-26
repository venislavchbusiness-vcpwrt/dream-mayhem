"""the icon and the picture that shows with the link. Needs out/icon1.png from icon.py and a match screenshot (844x390, scale 2.5) as out/match.png"""
import cv2,numpy as np,random,os,shutil
H_=os.path.dirname(os.path.abspath(__file__));os.chdir(H_)
from red import red
R=H_+'/../../'
def glow(h,w,cx,cy,r,col,p=1.6):
    y,x=np.mgrid[:h,:w].astype(np.float32);d=np.clip(1-np.hypot(x-cx,y-cy)/r,0,1)**p;return d[...,None]*np.float32(col)
def put(c,m,x,y):
    H,W=m.shape[:2];x,y=int(x),int(y);X0,X1,Y0,Y1=max(x,0),min(x+W,c.shape[1]),max(y,0),min(y+H,c.shape[0]);q=m[Y0-y:Y1-y,X0-x:X1-x].astype(np.float32);a=q[...,3:]/255;c[Y0:Y1,X0:X1]=c[Y0:Y1,X0:X1]*(1-a)+q[...,:3]*a
def embers(c,n,seed,s=1):
    rs=random.Random(seed);H,W=c.shape[:2];l=np.zeros_like(c)
    for _ in range(n): cv2.circle(l,(rs.randrange(W),rs.randrange(H)),max(1,int(rs.choice([1,1,2,3])*s)),(60,150+rs.randrange(80),255),-1,cv2.LINE_AA)
    return c+l*.8+cv2.GaussianBlur(l,(0,0),5*s)*1.6
def icon(n,zoom,oy):
    m=cv2.imread('out/icon1.png',-1);f=m[...,:3].astype(np.float32)/255;f=np.clip(f**.74*1.2,0,1);g=f.mean(2,keepdims=True);f=np.clip(g+(f-g)*1.22,0,1);m[...,:3]=(f*255).astype(np.uint8)
    S=1024;c=np.zeros((S,S,3),np.float32)+np.float32((34,24,14));c+=glow(S,S,S*.5,S*.50,S*.66,(20,105,255),1.1);c+=glow(S,S,S*.5,S*.52,S*.36,(90,190,255),1.4);c=embers(c,60,4,2)
    k=S/640*zoom;b=cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC);cx,cy=312*k,330*k;x,y=S/2-cx,S*oy-cy
    a=np.zeros((S,S,4),np.float32);put4=np.zeros((S,S),np.float32);H,W=b.shape[:2];X0,X1,Y0,Y1=max(int(x),0),min(int(x)+W,S),max(int(y),0),min(int(y)+H,S);put4[Y0:Y1,X0:X1]=b[Y0-int(y):Y1-int(y),X0-int(x):X1-int(x),3]/255.
    sh=cv2.GaussianBlur(cv2.dilate(put4,np.ones((13,13))),(0,0),5)[...,None];c=c*(1-sh*.75);put(c,b,x,y)
    rim=np.clip(cv2.GaussianBlur(1-put4,(0,0),9),0,1)*put4;c+=rim[...,None]*np.float32((25,110,255))*1.1                 # fire light along the edge
    for ex,ey in ((298,404),(393,409)):
        px,py=x+ex*k,y+ey*k;c+=glow(S,S,px,py,S*.13,(40,150,255),2.2);c+=glow(S,S,px,py,S*.035,(190,235,255),1.)
    c*=1-glow(S,S,S/2,-S*.1,1,(0,0,0));yy=np.linspace(0,1,S)[:,None,None];c*=1-.55*np.clip((yy-.78)/.22,0,1)
    return cv2.resize(np.clip(c,0,255).astype(np.uint8),(n,n),interpolation=cv2.INTER_AREA)
cv2.imwrite(R+'icon.png',icon(512,1.36,.53));cv2.imwrite(R+'icon-round.png',icon(512,.92,.53))
# link picture: blue against red
W,H=1200,630;bg=cv2.imread('out/match.png')[150:850,250:1583];c=cv2.GaussianBlur(cv2.resize(bg,(W,H)),(0,0),7).astype(np.float32)*.36
c+=glow(H,W,150,430,620,(150,80,10),1.3)*.75;c+=glow(H,W,1050,430,620,(20,25,165),1.3)*.75;c+=glow(H,W,600,400,330,(60,150,255),1.5)*.95;c=embers(c,70,7,1)
def hero(k,r,s):
    m=cv2.imread(R+f'img/h{k}.webp',-1);m=red(m,False,.36 if k==3 else .26,211 if k==3 else 228)[:,::-1] if r else m
    return cv2.resize(m,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
for k,r,x,s in ((4,0,22,.66),(3,1,905,.66),(5,0,185,.70),(1,1,695,.68),(0,0,300,.76),(2,1,610,.76)): m=hero(k,r,s);put(c,m,x,650-m.shape[0]+(8 if s>.7 else -4))
yy=np.linspace(0,1,H)[:,None,None];c*=1-.35*np.clip((yy-.85)/.15,0,1)
shutil.copy(R+'dev/fonts/russo-one-latin-400-normal.woff2','/tmp/russo.woff2');cv2.imwrite('/tmp/card.png',np.clip(c,0,255).astype(np.uint8))
open('/tmp/card.html','w').write('''<style>body{margin:0;width:1200px;height:630px;background:url(card.png);position:relative;overflow:hidden}@font-face{font-family:R;src:url(russo.woff2)}
h1{position:absolute;left:0;right:0;top:20px;margin:0;text-align:center;font:104px/1 R;letter-spacing:1px;color:#fff;transform:skewX(-7deg);-webkit-text-stroke:14px #0b1417;paint-order:stroke fill;text-shadow:0 9px 0 #0b1417,0 0 50px #ff8a2b}h1 b{font-weight:400;color:#ff9a3c}</style><h1>Dream <b>Mayhem</b></h1>''')
from playwright.sync_api import sync_playwright
import os
exe=os.environ.get('CHROME') or next((p for p in ('/usr/bin/google-chrome','/usr/bin/chromium','/usr/bin/chromium-browser') if os.path.exists(p)),None)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=exe,args=['--no-sandbox']);g=b.new_page(viewport={'width':W,'height':H});g.goto('file:///tmp/card.html');g.wait_for_timeout(400);g.screenshot(path=R+'card.jpg',type='jpeg',quality=87)
from PIL import Image
for n in(180,192):Image.open(R+'icon.png').convert('RGB').resize((n,n),Image.LANCZOS).save(R+f'icon-{n}.png')
