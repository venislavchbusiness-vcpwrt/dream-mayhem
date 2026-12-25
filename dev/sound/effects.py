# every sound effect, made from scratch and packed into snd/fx.mp3. New sound: add FX['name']=... above the packing loop, then snd('name',volume,x) in game.js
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
def pad(*xs):
    n=max(len(x)for x in xs);return sum(np.pad(x,(0,n-len(x)))for x in xs)
def nb(d,lo,hi,dec,g=1):n=int(d*sr);return filt(rng.randn(n),lo,hi)*np.exp(-np.arange(n)/sr/dec)*g
def sw(d,f0,f1,dec,g=1,sh=0):n=int(d*sr);t=np.arange(n)/sr;f=f1+(f0-f1)*np.exp(-t/(d*.22));p=2*np.pi*np.cumsum(f)/sr;return(np.sin(p) if not sh else np.sign(np.sin(p))*.6)*np.exp(-t/dec)*g
def gun(i):return rev(np.tanh(pad(nb(.16,1400,9000,.010,1.6),nb(.2,180,2600,.032,1.3),sw(.18,230,58,.045,1.3),nb(.1,3000,7000,.004,1.),np.pad(nb(.06,2500,6000,.006,.35),(int((.028+i*.003)*sr),0)))*1.7),.35,.22,250,4500)[:int(.3*sr)]
def expl():return rev(np.tanh(pad(nb(1.6,30,900,.34,1.9),nb(.5,600,7000,.06,1.1),sw(1.3,120,30,.38,1.7),np.pad(nb(1.,1500,6000,.16,.35),(int(.09*sr),0)))*1.8),1.5,.45,60,3000)[:int(2.1*sr)]
def ting(fs,d,g=1):n=int(d*4*sr);t=np.arange(n)/sr;return sum(np.sin(2*np.pi*f*t)*np.exp(-t/(d*(1-.12*i)))for i,f in enumerate(fs))*g/len(fs)
FX={'g0':gun(0),'g1':gun(1),'g2':gun(2),'boom':expl(),
'bow':pad(nb(.14,900,5000,.02,.9),sw(.2,310,85,.05,.9),ting((196,392,611),.06,.7)),'draw':nb(.5,500,1900,.25,.18)*np.linspace(.2,1,int(.5*sr)),
'thunk':np.tanh(pad(nb(.12,300,3000,.018,1.5),sw(.2,190,55,.05,1.4))*1.5),'hit':np.tanh(pad(nb(.05,1200,6000,.006,1.1),sw(.06,420,150,.018,.7))),'metal':pad(nb(.03,3000,12000,.004,.8),ting((2380,3710,5120),.035,.5)),
'rocket':rev(pad(nb(.7,300,4200,.2,1.1)*np.minimum(1,np.arange(int(.7*sr))/sr/.03),sw(.6,90,190,.25,.7)),.6,.3)[:int(1.*sr)],
'dash':nb(.28,500,5200,.07,.9)*np.minimum(1,np.arange(int(.28*sr))/sr/.02),'jump':pad(nb(.12,250,1600,.03,.55),sw(.14,120,210,.04,.35)),'jump2':pad(nb(.2,900,6000,.05,.5),sw(.16,170,330,.05,.4)),'land':pad(nb(.14,80,900,.03,1.),sw(.12,110,45,.03,.8)),
'kick':np.tanh(pad(nb(.2,200,3500,.03,1.6),sw(.3,210,40,.07,1.6))*1.6),'stim':rev(pad(nb(.6,700,5000,.16,.45),sw(.6,160,520,.24,.7),ting((523,784,1046),.2,.6)),.7,.35)[:int(1.*sr)],
'heal':rev(ting((659,988,1319),.17,.8),.6,.35)[:int(.8*sr)],'orb':rev(pad(ting((1244,1865),.07,.5),np.pad(ting((1661,2489),.07,.5),(int(.05*sr),0))),.5,.35)[:int(.5*sr)],
'power':rev(np.tanh(pad(sw(1.1,55,220,.6,1.,1),nb(1.,800,6000,.3,.5),np.pad(ting((392,587,784,1174),.3,.9),(int(.12*sr),0)))*1.3),1.1,.45)[:int(1.7*sr)],
'plant':pad(nb(.1,300,3000,.02,1.1),np.pad(ting((310,622,1240),.08,.8),(int(.06*sr),0)),np.pad(sw(.5,130,430,.2,.4),(int(.1*sr),0))),'zap':np.tanh(pad(nb(.4,1200,9000,.1,1.)*np.sign(np.sin(2*np.pi*73*np.arange(int(.4*sr))/sr)),sw(.35,900,120,.09,.6,1))),
'die':rev(np.tanh(pad(nb(.5,60,1400,.11,1.5),sw(.5,150,34,.15,1.4),nb(.2,1500,6000,.03,.7))*1.5),.7,.3)[:int(.9*sr)],'fan':rev(pad(nb(.9,200,2600,.28,1.1)*np.minimum(1,np.arange(int(.9*sr))/sr/.05),sw(.8,80,310,.3,.7)),.8,.35)[:int(1.3*sr)],
'say':rev(np.tanh(pad(brass([N(12),N(19),N(24)],.42)[:int(.9*sr)]*1.2,K[:int(.3*sr)]*.8,AN[:int(.7*sr)]*.35)),.9,.35)[:int(1.3*sr)],'kill':pad(ting((880,1760,2640),.07,.8),np.pad(ting((1318,2637),.10,.8),(int(.07*sr),0))),
'win':rev(np.concatenate([brass([N(12),N(19),N(24)],.26)[:int(.27*sr)],brass([N(15),N(22),N(27)],.26)[:int(.27*sr)],brass([N(19),N(24),N(31),N(36)],1.3)]),1.3,.4)[:int(3*sr)],'lose':rev(np.concatenate([brass([N(12),N(15),N(19)],.4)[:int(.42*sr)],brass([N(8),N(11),N(15)],.4)[:int(.42*sr)],brass([N(0),N(7),N(12)],1.4)]),1.3,.4)[:int(3*sr)],
'go':rev(np.tanh(pad(AN*.7,K*.9,brass([N(0),N(12),N(19)],.6))),1,.35)[:int(1.6*sr)],'tick':ting((740,1480),.05,.8),'ui':pad(nb(.03,1500,6000,.005,.5),ting((520,1040),.03,.5))}
out=[];off={};p=0
def L(d):return int(d*sr)
def bell(f,d=1.1):return rev(ting([f,f*2.76,f*5.4,f*8.9],d,1.3)[:L(1.4)],1.,.4)
def add(*xs):
    n=max(len(x) for _,x in xs)+L(max(o for o,_ in xs));y=np.zeros(n)
    for o,x in xs:y[L(o):L(o)+len(x)]+=x
    return y
_t=np.arange(L(.34))/sr
FX['flame']=filt(rng.randn(L(.34)),90,2400)*np.minimum(1,_t/.03)*np.minimum(1,(.34-_t)/.12)*(.75+.25*np.sin(2*np.pi*23*_t))*.9
FX['shot']=rev(np.tanh(pad(nb(.5,120,3800,.07,2.2),nb(.2,1500,8000,.018,1.6),sw(.3,190,42,.09,1.9))*1.9),.7,.32,120,4200)[:L(.62)]
FX['pump']=add((0,nb(.05,900,5200,.012,1.1)),(.13,nb(.06,600,4200,.016,1.2)))
FX['smg']=rev(np.tanh(pad(nb(.09,1800,9000,.007,1.6),nb(.1,350,3400,.018,1.1),sw(.1,320,120,.022,.8))*1.5),.25,.18,400,5000)[:L(.17)]
FX['crack']=rev(np.tanh(pad(nb(.12,2200,10000,.009,2.4),nb(.9,90,2600,.10,1.5),sw(.6,240,36,.13,1.4))*2),1.5,.5,150,3600)[:L(1.3)]
FX['roar']=add((0,bell(311)),(.05,bell(415)*.8),(.11,bell(262)*.9),(0,sw(.8,150,34,.22,1.2)),(0,nb(.7,60,700,.2,.9)))[:L(1.2)]
FX['whirl']=(lambda n:filt(rng.randn(n),300,3000)*np.sin(np.pi*np.arange(n)/n)**1.4*(.6+.4*np.sin(2*np.pi*np.cumsum(5+16*np.arange(n)/n)/sr))*1.3)(L(.75))
FX['blink']=add((0,sw(.22,2600,300,.09,.6)),(.06,sw(.26,260,2300,.10,.5)),(0,nb(.25,2500,9000,.05,.5)))
FX['ghost']=rev(sw(.7,900,180,.3,.35)+nb(.7,800,3600,.25,.35),1.2,.6)[:L(.9)]
FX['frost']=rev(add((0,ting([2093,3136,4699],.35,.9)),(.05,ting([2637,3951],.3,.6)),(0,nb(.5,3500,10000,.12,.7))),.9,.45)[:L(.9)]
FX['nade']=add((0,nb(.05,500,2600,.012,.9)),(.02,sw(.14,420,150,.05,.5)))
def tr(d):return np.arange(L(d))/sr
# the new abilities: hook, chain pull, saw, vortex, ice canister, poison, fire aura, healing storm, shock skin, throw
FX['hookf']=add((0,nb(.12,900,6000,.03,1.2)),(0,sw(.3,700,260,.12,.5)),*[(.05+i*.045,nb(.03,2200,7000,.006,.8)) for i in range(7)],(0,ting((980,1510,2330),.05,.5)))[:L(.5)]
FX['hookp']=rev(np.tanh(add((0,nb(.1,300,3500,.02,1.6)),(0,sw(.3,240,60,.07,1.4)),*[(.04+i*.03,nb(.03,1600,6000,.007,.9)) for i in range(9)],(0,ting((640,1130,1890),.09,.8)))*1.4),.4,.2)[:L(.6)]
FX['saw']=np.tanh(sum(np.sin(2*np.pi*f*(1+.02*np.sin(2*np.pi*31*tr(1.5)))*tr(1.5)) for f in(410,823,1240,2075))*.5+filt(rng.randn(L(1.5)),1800,8000)*(.5+.5*np.sign(np.sin(2*np.pi*31*tr(1.5)))))*np.minimum(1,tr(1.5)/.06)*np.minimum(1,(1.5-tr(1.5))/.5)
FX['vort']=rev(filt(rng.randn(L(1.4)),120,1500)*(.5+.5*np.sin(2*np.pi*np.cumsum(4+7*tr(1.4)/1.4)/sr))*np.sin(np.pi*tr(1.4)/1.4)*1.4+np.sin(2*np.pi*np.cumsum(180-95*tr(1.4)/1.4)/sr)*np.sin(np.pi*tr(1.4)/1.4)*.7,.8,.35)[:L(1.6)]
FX['ice']=rev(add((0,nb(.08,1500,9000,.02,1.4)),(.02,nb(1.,3000,9000,.4,.55)),(.03,ting([1760,2793,4186],.25,.7)),(0,sw(.2,300,90,.05,.9))),.8,.35)[:L(1.1)]
FX['gas']=rev(add((0,nb(.06,400,3000,.015,1.2)),(.03,filt(rng.randn(L(1.1)),1400,5200)*np.minimum(1,tr(1.1)/.05)*np.exp(-tr(1.1)/.4)*.8),*[(.1+i*.11,sw(.09,190+37*(i*3%5),330,.03,.5)) for i in range(7)]),.5,.25)[:L(1.2)]
FX['burnup']=rev(add((0,filt(rng.randn(L(1.2)),70,1600)*np.minimum(1,tr(1.2)/.12)*np.exp(-tr(1.2)/.45)*1.5*(.8+.2*np.sin(2*np.pi*17*tr(1.2)))),(0,sw(.7,70,190,.3,.8)),*[(.08+i*.09,nb(.03,2500,8000,.005,.7)) for i in range(9)]),.5,.25)[:L(1.2)]
FX['storm']=rev(add(*[(i*.09,ting((523*2**(q/12),1046*2**(q/12)),.16,.6)) for i,q in enumerate((0,4,7,12,16))],(0,nb(.8,900,4500,.3,.35))),1.,.45)[:L(1.3)]
FX['shock']=np.tanh(filt(rng.randn(L(.7)),900,8000)*(np.sin(2*np.pi*97*tr(.7))>.2)*np.exp(-tr(.7)/.28)*1.6+np.sign(np.sin(2*np.pi*97*tr(.7)))*np.exp(-tr(.7)/.3)*.35)
FX['throw']=add((0,filt(rng.randn(L(.26)),500,3200)*np.sin(np.pi*tr(.26)/.26)**2*1.3),(.12,sw(.12,360,170,.05,.4)))
for k,x in FX.items():
    x=np.asarray(x);x=x/np.abs(x).max()*.92;f=min(len(x),300);x[-f:]*=np.linspace(1,0,f);off[k]=[round(p/sr,4),round(len(x)/sr,4)];out+=[x,np.zeros(int(.06*sr))];p+=len(x)+int(.06*sr)
y=np.concatenate(out);q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-b:a','112k',os.path.join(HERE,'../../snd/fx.mp3')],stdin=subprocess.PIPE);q.communicate(y.astype(np.float32).tobytes())
import json;json.dump(off,open(os.path.join(HERE,'offsets.json'),'w'));print('fx',round(len(y)/sr,1),'s',len(off),'sounds')
