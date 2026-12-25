# original soundtrack, composed and synthesised here. E minor, 146 bpm, industrial metal
import numpy as np,subprocess,os
HERE=os.path.dirname(os.path.abspath(__file__))
from numpy.fft import rfft,irfft
sr=44100;rng=np.random.RandomState(4);bpm=146;s16=60/bpm/4
def filt(x,lo=0,hi=20000,o=4):
    f=np.fft.rfftfreq(len(x),1/sr);H=1/np.sqrt(1+(f/hi)**(2*o))
    if lo:H=H/np.sqrt(1+(lo/np.maximum(f,1e-3))**(2*o))
    return irfft(rfft(x)*H,len(x))
def env(n,a,d,p=1.):t=np.arange(n)/sr;return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d*p)
def rev(x,t=.6,mix=.2,lo=200,hi=5000):
    n=int(sr*t*1.6);ir=filt(rng.randn(n)*np.exp(-np.arange(n)/sr/(t*.28)),lo,hi);ir/=np.sqrt((ir**2).sum());N=len(x)+n;return np.concatenate([x,np.zeros(n)])+mix*irfft(rfft(x,N)*rfft(ir,N),N)
def saw(f,n,ph=0):return 2*((f*np.arange(n)/sr+ph)%1)-1
def cab(x):return filt(filt(x,95,4300,3)+.55*filt(x,1500,3300,2)-.35*filt(x,380,620,2),0,5200,5)
def gtr(f,dur,mute,seed):
    r=np.random.RandomState(seed);n=int(sr*dur);x=np.zeros(n)
    for m,g in((1,1),(1.4983,.85),(2,.6)):
        for d in(-.004,.0045):x+=g*(saw(f*m*(1+d+r.uniform(-.0008,.0008)),n,r.rand())+.4*np.sign(np.sin(2*np.pi*f*m*np.arange(n)/sr)))
    x=filt(x,70,5200 if not mute else 2300);e=env(n,.002,.062 if mute else 2.2);x=x*e+.05*rng.randn(n)*env(n,.0005,.012)
    x=np.tanh(x*(5.5 if not mute else 7.5));x=np.tanh(x*1.8+.12)-.12;k=min(n,int(.006*sr));x[-k:]*=np.linspace(1,0,k);return cab(x)*(.95 if mute else .8)
def bass(f,dur):
    n=int(sr*dur);x=np.sin(2*np.pi*f*np.arange(n)/sr)*1.1+.7*filt(saw(f,n)+saw(f*1.004,n,.3),0,900);x=np.tanh(x*2.2)*env(n,.003,.9);k=min(n,400);x[-k:]*=np.linspace(1,0,k);return x
def kick():
    n=int(.34*sr);t=np.arange(n)/sr;f=47+165*np.exp(-t/.018)+50*np.exp(-t/.06);x=np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t/.11);x+=filt(rng.randn(n),2500,9000)*np.exp(-t/.004)*.9;return np.tanh(x*2.2)
def snare():
    n=int(.42*sr);t=np.arange(n)/sr;x=.85*np.sin(2*np.pi*(192+60*np.exp(-t/.01))*t)*np.exp(-t/.07)+.4*np.sin(2*np.pi*331*t)*np.exp(-t/.05)+filt(rng.randn(n),900,9500)*np.exp(-t/.085)*1.05;return rev(np.tanh(x*1.7),.45,.32,300,7000)[:int(.6*sr)]
def hat(o):
    n=int((.32 if o else .07)*sr);t=np.arange(n)/sr;x=sum(np.sign(np.sin(2*np.pi*f*t))for f in(3170,4210,5430,6790,8120))*.2+rng.randn(n)*.7;return filt(x,7000,16000)*np.exp(-t/(.11 if o else .02))
def crash():
    n=int(2.4*sr);t=np.arange(n)/sr;x=sum(np.sin(2*np.pi*f*t+rng.rand()*6)for f in rng.uniform(2500,11000,60))*.1+rng.randn(n);return filt(x,2800,15000)*np.exp(-t/.6)
def anvil(f=1):
    n=int(.9*sr);t=np.arange(n)/sr;x=sum(a*np.sin(2*np.pi*q*f*t)*np.exp(-t/d)for q,a,d in((523,1,.3),(1187,.9,.22),(1741,.7,.16),(2713,.6,.12),(4180,.5,.07)))+filt(rng.randn(n),1500,9000)*np.exp(-t/.01);return rev(np.tanh(x),.9,.5,400,6000)[:int(1.2*sr)]
def tom(f):
    n=int(.4*sr);t=np.arange(n)/sr;return np.tanh((np.sin(2*np.pi*np.cumsum(f*(1+.7*np.exp(-t/.03)))/sr)*np.exp(-t/.14)+filt(rng.randn(n),400,3000)*np.exp(-t/.02)*.5)*1.8)
def brass(fs,dur):
    n=int(dur*sr);t=np.arange(n)/sr;x=sum(saw(f*(1+d),n,rng.rand())for f in fs for d in(-.006,0,.006));bright=700+2600*np.minimum(1,t/.05)*np.exp(-t/.5);y=filt(x,60,700)+filt(x,700,3200)*np.minimum(1,t/.05)*np.exp(-t/.45);y=np.tanh(y*.5)*np.minimum(1,t/.02)*np.exp(-np.maximum(0,t-dur*.7)/.12);return rev(y,1.1,.45,150,4000)[:n+int(.8*sr)]
E1=41.2;N=lambda s:E1*2**(s/12)
K,Sn,HC,HO,CR,AN,AN2=kick(),snare(),hat(0),hat(1),crash(),anvil(),anvil(.74)
def song(plan,seed=0):
    bars=len(plan);L=int(bars*16*s16*sr);T=L+int(3*sr);bus={k:np.zeros((2,T))for k in('dr','gt','bs','fx')}
    def put(b,x,st,g=1,p=0):
        i=int(st*s16*sr);j=min(T,i+len(x));bus[b][0,i:j]+=x[:j-i]*g*np.sqrt((1-p)/2)*1.414;bus[b][1,i:j]+=x[:j-i]*g*np.sqrt((1+p)/2)*1.414
    cache={}
    def G(n,d,m,sd):
        k=(n,round(d,3),m,sd)
        if k not in cache:cache[k]=gtr(N(n),d*s16,m,sd)
        return cache[k]
    for b,(sec,root) in enumerate(plan):
        o=b*16
        riff={'A':[(0,0,1,1),(2,0,1,1),(3,0,1,1),(4,0,3,0),(7,0,1,1),(8,0,1,1),(10,3,2,0),(12,5,2,0),(14,6,1,1),(15,5,1,1)],
              'B':[(0,0,1,1),(1,0,1,1),(2,0,1,1),(4,0,1,1),(5,0,1,1),(6,1,2,0),(8,0,1,1),(9,0,1,1),(10,0,1,1),(12,0,1,1),(13,0,1,1),(14,-2,2,0)],
              'C':[(0,0,6,0),(6,0,6,0),(12,0,4,0)],'D':[(0,0,2,1),(3,0,1,1),(6,0,2,1),(8,0,1,1),(11,0,1,1),(14,1,2,1)],'I':[]}[sec]
        for s,n,d,m in riff:
            for sd,p in((1,-.92),(2,.92)):put('gt',G(root+n+(12 if sec=='C' else 0),d,m,sd),o+s+(.03 if sd==2 else 0),.62,p)
            put('bs',bass(N(root+n),d*s16*.98),o+s,.62)
        kp={'A':[0,2,3,7,8,10,14],'B':[0,1,2,4,6,8,9,10,12,14],'C':[0,3,6,8,11,14],'D':[0,6,8,14],'I':[0,8]}[sec]
        for s in kp:put('dr',K,o+s,.95)
        if sec!='I':
            for s in(4,12):put('dr',Sn,o+s,.82)
            for s in range(0,16,2 if sec!='B' else 1):put('dr',HO if(sec=='C' and s%4==0) else HC,o+s,(.17 if s%4 else .24)*(1.3 if sec=='C' else 1),.35)
            for s in{'A':(6,),'B':(3,11),'C':(),'D':(2,10,13)}[sec]:put('dr',AN if s%2 else AN2,o+s,.16,-.5 if s%2 else .55)
        else:
            for s in(4,12):put('dr',AN2,o+s,.26,-.3)
        if b==0 or(b>0 and plan[b-1][0]!=sec):put('dr',CR,o,.30,.2)
        if sec=='C':
            r=root;put('fx',brass([N(r+12),N(r+19),N(r+24),N(r+27)],14*s16),o,.13)
            for i,n in enumerate([12,15,19,24,22,19,15,17]):x=saw(N(root+n+24),int(2*s16*sr))+saw(N(root+n+24)*1.006,int(2*s16*sr),.4);put('fx',rev(filt(x,300,3400)*env(len(x),.004,.16),.8,.5),o+i*2,.055,.5 if i%2 else -.5)
        if sec in'DI':
            n=int(16*s16*sr);t=np.arange(n)/sr;x=filt(saw(N(root),n)+saw(N(root)*1.01,n,.5),0,420)*(.6+.4*np.sin(2*np.pi*t/(4*s16)));put('fx',x*np.minimum(1,np.minimum(t,t[::-1])/.02),o,.20)
        if b%8==7:
            for i,s in enumerate((12,13,14,15)):put('dr',tom((150,125,100,80)[i]),o+s,.62,(-.5,-.15,.2,.5)[i])
    # sidechain guitars and bass under the kick, glue, wrap the tail so the loop is seamless
    duck=np.ones(T)
    for b,(sec,_) in enumerate(plan):
        for s in{'A':[0,2,3,7,8,10,14],'B':[0,1,2,4,6,8,9,10,12,14],'C':[0,3,6,8,11,14],'D':[0,6,8,14],'I':[0,8]}[sec]:
            i=int((b*16+s)*s16*sr);n=int(.09*sr);duck[i:i+n]=np.minimum(duck[i:i+n],.55+.45*np.linspace(0,1,n))
    m=bus['dr']+(bus['gt']+bus['bs']+bus['fx'])*duck;m[:,:T-L]+=m[:,L:];m=m[:,:L];m=m/np.percentile(np.abs(m),99.7);m=np.tanh(m*1.15);m=m/np.abs(m).max()*.80;return m
def save(m,f,br):
    pre=int(.1*sr);y=np.concatenate([m[:,-pre:],m,m[:,:int(.25*sr)]],1) # overlap for a click-free loop
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-','-b:a',br,f],stdin=subprocess.PIPE);p.communicate(y.T.astype(np.float32).tobytes());print(f,round(m.shape[1]/sr,3),'s')
fight=[('A',0),('A',0),('A',0),('A',-2)]*2+[('B',0),('B',0),('B',-4),('B',-2)]*2+[('D',0),('D',0),('D',1),('D',0)]+[('C',0),('C',-4),('C',-2),('C',3)]+[('C',0),('C',-4),('C',-5),('C',-2)]
menu=[('I',0),('I',0),('I',-4),('I',-2)]+[('D',0),('D',0),('D',-4),('D',-2)]
save(song(fight),os.path.join(HERE,'../../snd/fight.mp3'),'128k');save(song(menu),os.path.join(HERE,'../../snd/menu.mp3'),'96k')
