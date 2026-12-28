# out/lab0.raw, lab1.raw -> ../../img/lab0.jpg (far wall), lab1.webp (tubes, pillars). Paints the liquid and what floats in it. Dark on purpose: the fighters must stand out
import cv2,numpy as np
from sheet import load
A=load('out/lab0.raw').astype(np.float32);N=load('out/lab1.raw').astype(np.float32);H,W=N.shape[:2];p=W/2400
T=[(250,250,690,92),(690,270,640,70),(1200,240,740,122),(1710,270,640,70),(2150,250,690,92)]
c3=lambda h:np.array([h&255,h>>8&255,h>>16&255],np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);X=xx/p;Y=1000-yy/p
def spline(P,n=160):# a smooth line through points (x,y,thickness)
    P=np.array(P,float);t=np.linspace(0,len(P)-1,n);o=[]
    for u in t:
        i=min(int(u),len(P)-2);f=u-i;q=[P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]]
        o.append(.5*((2*q[1])+(-q[0]+q[2])*f+(2*q[0]-5*q[1]+4*q[2]-q[3])*f*f+(-q[0]+3*q[1]-3*q[2]+q[3])*f**3))
    return np.array(o)
def body(m,L,cx,cy,s):
    for P in L:
        for x,y,r in spline(P):cv2.circle(m,(int((cx+x*s)*p*8),int((1000-cy-y*s)*p*8)),max(1,int(r*s*p*8)),1.,-1,cv2.LINE_AA,3)
# our own beasts, from the tales: a three headed lamya curled up, a horned karakondzhul, a root with fingers
def lamya(m,cx,cy,s):
    body(m,[[(-20,-200,4),(40,-190,10),(66,-140,20),(30,-90,30),(-34,-60,36),(-50,0,38),(-20,50,34)],[(-30,40,22),(-60,90,16),(-54,140,13),(-24,160,14),(4,146,17),(24,134,8)],[(-20,50,22),(10,96,16),(40,110,13),(60,92,15),(72,66,16),(80,46,7)],[(-26,20,20),(30,40,14),(50,14,12),(48,-14,14),(40,-36,6)],
     [(-50,-10,14),(-84,-40,9),(-74,-74,7),(-60,-84,3)],[(20,-90,14),(-14,-124,10),(4,-150,7),(20,-152,3)],[(-20,170,5),(-36,190,2)],[(56,112,5),(72,128,2)],[(-60,40,10),(-92,60,4),(-98,20,2)]],cx,cy,s)
def horned(m,cx,cy,s):
    body(m,[[(0,-150,10),(20,-120,24),(26,-70,34),(6,-20,40),(-6,30,38),(-6,60,26)],[(-6,70,30),(-14,96,30),(-34,84,17),(-52,72,10)],[(4,112,11),(34,136,9),(44,170,6),(30,196,2)],[(-20,116,10),(-34,146,8),(-24,180,5),(-8,196,2)],[(-20,30,15),(-54,-10,11),(-40,-50,9),(-16,-56,7)],[(20,20,14),(52,-24,10),(34,-62,8),(8,-70,6)],[(20,-110,18),(-30,-104,15),(-40,-150,10),(-20,-170,6)],[(24,-120,16),(50,-160,10),(30,-196,6)]],cx,cy,s)
def root(m,cx,cy,s):
    body(m,[[(0,180,6),(10,120,12),(-8,60,22),(4,0,28),(0,-40,26)],[(0,-40,20),(-34,-80,12),(-44,-130,8),(-30,-170,3)],[(0,-40,20),(-8,-100,11),(-16,-150,7),(-6,-190,2)],[(4,-40,20),(22,-96,11),(18,-150,7),(28,-186,2)],[(4,-30,18),(40,-60,11),(56,-110,7),(48,-150,3)],[(-4,60,12),(-36,90,7),(-50,130,3)],[(6,90,9),(34,120,5),(40,160,2)]],cx,cy,s)
rs=np.random.RandomState(4);G=np.zeros((H,W,4),np.float32);glow=np.zeros((H,W),np.float32)
for i,(x,y0,y1,r) in enumerate(T):
    u=np.clip((X-x)/r,-1.2,1.2);ins=((np.abs(u)<=1)&(Y>y0-r*.16)&(Y<y1+r*.16)).astype(np.float32)
    # light from below, brightest in the middle
    v=np.clip((Y-y0)/(y1-y0),0,1);nz=cv2.resize(rs.rand(9,9).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    br=(.42+.75*(1-u*u).clip(0)**.8)*(1.18-.62*v)*(.8+.4*nz);col=c3(0x2f4a08)*(1-br[...,None]*.7).clip(0)+c3(0xb7e02a)*br[...,None]
    m=np.zeros((H,W),np.float32);[horned,root,lamya,root,horned][i](m,x+(6 if i!=4 else -6),(y0+y1)/2-6,[.86,.72,1.06,.76,.9][i])
    if i in(3,4):# mirrored, so the two are not twins
        c0=int(x*p);k=int(r*1.1*p);m[:,c0-k:c0+k]=m[:,c0-k:c0+k][:,::-1].copy()
    sh=cv2.GaussianBlur(m,(0,0),2.2*p);rim=np.clip(cv2.GaussianBlur(m,(0,0),7*p)-sh,0,1)
    vol=np.clip(cv2.GaussianBlur(m,(0,0),9*p)-.35,0,1);col=col*(1-sh[...,None]*.86)+c3(0x101c06)*sh[...,None]*.86+c3(0x6f9a1c)*(sh*(1-vol)*.34)[...,None]+c3(0xe6ff8a)*(rim*.22)[...,None]
    for _ in range(int(26*r/92)):
        bx=x+(rs.rand()*1.7-.85)*r;by=y0+rs.rand()*(y1-y0);b=1.5+rs.rand()*4.5;o=(int(bx*p*8),int((1000-by)*p*8));cv2.circle(col,o,int(b*p*8),(150,250,225),max(1,int(1.1*p)),cv2.LINE_AA,3)
    for q,wd,al in((-.72,.06,.42),(-.56,.02,.3),(.80,.035,.26)):col+=(np.exp(-((u-q)/wd)**2)*al)[...,None]*np.array([190,235,225],np.float32)
    e=np.clip((np.abs(u)-.90)/.10,0,1)[...,None];col=col*(1-e*.55)
    G[...,:3]=G[...,:3]*(1-ins[...,None])+col*ins[...,None];G[...,3]=np.maximum(G[...,3],ins*255*.97);glow+=np.exp(-(((X-x)/(r*2.3))**2+((Y-(y0+y1)/2)/((y1-y0)*.62))**2)*1.2)
a=N[...,3:]/255;o=G.copy();o[...,:3]=G[...,:3]*(1-a)+N[...,:3]*a;o[...,3]=np.maximum(G[...,3],N[...,3])
gl=np.clip(glow,0,1)[...,None]
# colour: everything sinks into a dark green, tubes stay the brightest thing back there
solid=N[...,:3]*(.34+.16*gl)*np.array([.82,1.02,.90])+c3(0x0a120c)*.5;liq=G[...,:3]*np.array([.52,.42,.40])
o[...,:3]=np.where(N[...,3:]>8,solid*a+liq*(1-a),liq);o=np.clip(o,0,255)
B=cv2.GaussianBlur(A[...,:3],(0,0),1.1*p);sv=.17+.13*np.clip((Y-150)/700,0,1)[...,None];B=B*(sv+.10*gl)*np.array([.86,1.06,.92])+c3(0x0c1610)*.9+c3(0x5f8a14)*(gl*.10)
cv2.imwrite('../../img/lab0.jpg',np.clip(B,0,255).astype(np.uint8),[1,82]);cv2.imwrite('../../img/lab1.webp',o.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
z=o[...,3:]/255;cv2.imwrite('/tmp/labmix.jpg',cv2.resize((B*(1-z)+o[...,:3]*z).clip(0,255).astype(np.uint8),(1600,667),interpolation=cv2.INTER_AREA))
