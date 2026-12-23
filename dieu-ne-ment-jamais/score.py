# Original instrumental, synced to the cut (120 BPM, half-time feel, D minor). python3 score.py out.wav
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=44100; N=SR*60; R=np.random.default_rng(7)
dry=np.zeros((N+SR*8,2)); wet=np.zeros((N+SR*8,2))
hz=lambda m:440*2**((m-69)/12)
def filt(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
def put(x,t,g=1,pan=0,w=.3):
    i=int(t*SR); x=x[:len(dry)-i]*g; st=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.3
    dry[i:i+len(x)]+=st*(1-w*.5); wet[i:i+len(x)]+=st*w
T=lambda d:np.arange(int(d*SR))/SR
def env(n,a,r):
    e=np.ones(n); a=min(int(a*SR),n//2); r=min(int(r*SR),n//2); e[:a]=np.linspace(0,1,a)**1.5; e[n-r:]*=np.linspace(1,0,r)**1.5; return e
def piano(m,d=3.2,v=1):
    t=T(d); f=hz(m); x=sum(np.sin(2*np.pi*f*k*(1+.0004*k*k)*t+k)*np.exp(-t*(1.1+k*1.0+f/500))/k**(1.7-.3*v) for k in range(1,8))
    n=filt(R.standard_normal(len(t)),200,1400)*np.exp(-t*60)*.12; return (x+n)*env(len(t),.004,.1)*.35*v
def pad(m,d,bright=900,a=.8,r=1.0):
    t=T(d); f=hz(m); x=sum(((f*q*t+p)%1)*2-1 for q,p in((1,.1),(1.004,.4),(.996,.7),(1.007,.2))); return filt(x,hi=bright)*env(len(t),a,r)*.09
def voice(m,d,form=((480,1),(850,.6),(2400,.12)),a=.05,r=.15,vib=5.2):
    t=T(d); f=hz(m); out=0
    for k in range(3):
        ph=np.cumsum(f*(1+.006*np.sin(2*np.pi*(vib+k*.3)*t+k)+.004*(k-1)))/SR; s=((ph%1)*2-1); out=out+sum(filt(s,c*.86,c*1.16,1)*g for c,g in form)
    return out*env(len(t),a,r)*.3
def bell(m,d=2.5): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*5)+.2*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*9))*np.exp(-t*2)*.22
def kick(g=1): t=T(.5); return np.sin(2*np.pi*(46*t+9*(1-np.exp(-t*28))/3))*np.exp(-t*8)*g
def snare(): t=T(.35); return filt(R.standard_normal(len(t)),900,6500)*np.exp(-t*17)*.4+np.sin(2*np.pi*185*t)*np.exp(-t*24)*.35
def hat(): t=T(.09); return filt(R.standard_normal(len(t)),lo=7000)*np.exp(-t*60)*.25
def noise(d,lo,hi,a,r): n=int(d*SR); return filt(R.standard_normal(n),lo,hi)*env(n,a,r)
def bass(m,d): t=T(d); f=hz(m); return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*env(len(t),.01,.08)*.42
def click(): t=T(.06); return (filt(R.standard_normal(len(t)),1500,6000)*np.exp(-t*160)+np.sin(2*np.pi*320*t)*np.exp(-t*110)*.6)*.5
# room: vinyl crackle + hiss
cr=np.zeros(N)
for i in R.integers(0,N-300,900): cr[i:i+60]+=np.exp(-np.arange(60)/9)*R.uniform(-1,1)*R.random()**3
put(filt(cr,700,7000),0,.35,0,.05); put(filt(R.standard_normal(N),300,3000)*env(N,2,4),0,.0035,0,0)
CH={'Dm':(38,[62,65,69,76]),'Bb':(34,[58,62,65,69]),'F':(41,[60,65,69,72]),'C':(36,[60,64,67,74]),'Gm':(43,[58,62,67,69]),'A':(33,[57,61,64,67]),'D':(38,[62,66,69,76])}
def chords(seq,t0,step,g,br):
    for i,c in enumerate(seq):
        b,ns=CH[c]
        for j,m in enumerate(ns): put(pad(m-12,step+1.0,br),t0+i*step,g,(j-1.5)*.4,.5)
        put(pad(b,step+.8,300),t0+i*step,g*1.3,0,.2)
def mel(notes,g=.8):
    for t,m,v in notes: put(piano(m,3.4,v),t,g,(m-68)*.03,.45)
# 1-3 sparse
chords(['Dm','Dm','Bb','F','Gm','A','A'][:7],0,2,.55,520)
mel([(.5,62,.6),(1.0,69,.7),(1.75,77,.8),(2.5,76,.7),(3.5,74,.5),(4.5,69,.5),(5.0,70,.7),(5.75,74,.6),(6.5,77,.6),(7.0,72,.6),(8.0,69,.6),(9.0,67,.7),(9.75,70,.5),(10.5,74,.5),(11.5,73,.5),(12.75,69,.4)])
put(bell(93,1.4),2.3,.25,.4,.7); put(noise(1.3,3000,9000,.6,.6),2.9,.05,.4,.6)
for b in range(4):
    for o,g in((.5,.8),(.68,.5)): put(filt(kick(),hi=130),5+b+o,g,0,.1)
def lights(t0,t1,a,n,g):
    for k in range(n): put(click(),t0+a+(t1-a)*(1-(1-k/(n-1))**.8),g*(.6+.4*R.random()),R.uniform(-.8,.8),.35)
lights(9,3.7,.35,30,.32); put(noise(1.0,60,500,.9,.05),13.0,.20,0,.3)
if '--fence' in sys.argv: # 9:16 cut: the wire mesh weaving itself shut over the house
    for k in range(34):
        u=k/33; t=T(.5); f=1900+900*R.random(); x=sum(np.sin(2*np.pi*f*q*t)*np.exp(-t*(16+9*q)) for q in(1,1.47,2.09)); put(x*.12,5.7+1.75*u,.32*(.5+.5*R.random()),(-1)**k*(1-u)*.9,.35)
    t=T(1.2); put(sum(np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,d in((410,7),(655,9),(1210,12),(1930,16)))*.16,7.5,.7,0,.5)
# 4-5a chorus
for i,c in enumerate(['Dm','Bb','Gm','A','Dm']):
    t0=14+i*2; b,ns=CH[c]
    if t0>=22: break
    for j,m in enumerate(ns): put(pad(m-12,2.1,1500,.02,.2),t0,.8,(j-1.5)*.4,.3)
    for o,d in((0,.7),(.75,.3),(1.25,.6)): put(bass(b,d),t0+o,.9,0,.05)
    for o in(0,.75,1.25): put(kick(),t0+o,.95,0,.05)
    put(snare(),t0+1.0,.75,0,.25); put(snare(),t0+1.9,.18,.2,.3)
    for h in range(8): put(hat(),t0+h*.25,.55 if h%2 else .3,.3,.1)
    for h,o in enumerate((0,.5,.75,1.0,1.5)):
        for m,p in((ns[0]-12,-.6),(ns[1]-12,.6),(ns[2]-12,0),(ns[0]-24,0)): put(voice(m+(0 if h<3 else (2 if m%12 in(2,5) else 0)),.32 if h else .42),t0+o+R.uniform(0,.02),.85,p,.35)
put(noise(1.6,200,2500,1.0,.5),19.2,.22,0,.4)
for t0 in(21.5,22.5): put((lambda x:np.tanh(x*3))(voice(74,.45,((1100,1),(2700,.8),(3600,.5)),.02,.2,23))*.5,t0,.38,.3 if t0<22 else -.4,.5)
# angels, drowned
for i,(o,m) in enumerate(((0,81),(.0,77),(.5,84),(.5,81),(1.0,86),(1.0,81))): put(voice(m,.62,((900,1),(1400,.6),(3000,.3)),.12,.25,5.8),22+o,.42*(1 if o<1 else .7),(-.4 if i%2 else .4),.8)
put(np.tanh(pad(26,1.6,400,.7,.1)*9)*.5,22.0,.75,0,.3); put(kick(1.2),22,.9); put(kick(1.2),23,.9); put(filt(kick(1.4),hi=90),23.5,1.2,0,.6)
for i,m in enumerate((93,89,86,84,81,77,74)): put(bell(m,1.8),23.55+i*.2,.42*(1-i*.11),(-1)**i*.5,.8)
# 6-7
chords(['Dm','Bb','F','C','Gm'],25,2,.55,650)
mel([(25,74,.7),(25.5,69,.5),(26,65,.5),(27,74,.6),(27.5,70,.5),(28,77,.8),(29,76,.6),(29.5,72,.5),(30,69,.7),(30.5,72,.5),(31,76,.7),(32,74,.6),(32.5,67,.4),(33,70,.6),(34,69,.5)])
for k in range(5): put(filt(kick(),hi=120),25.5+k,.4)
put(noise(.5,1500,8000,.02,.45),28.7,.12,.5,.4)
for k in range(8): put(noise(.09,500,2500,.01,.07),30.05+k*.42*(1+k*.0),.10*(1-k*.09),0,.3)
put(noise(1.8,2500,9000,.8,.9),32.2,.05,-.3,.6)
# 8 the gold
put(click(),35.0,.9,.4,.3); chords(['F','C','Bb'],35.1,2,.0,900)
for i,c in enumerate(['F','Dm','Bb']):
    t0=35.25+i*1.75; b,ns=CH[c]; L=min(1.9,40-t0)
    for j,m in enumerate(ns): put(pad(m-12,L,1300,.1,.2),t0,.7,(j-1.5)*.4,.3); put(piano(m,1.8,.5),t0+j*.03,.5,(j-1.5)*.3,.3)
    put(bass(b,L*.8),t0,.7)
for t,m in((35.5,81),(35.9,79),(36.3,77),(37.0,81),(37.4,84),(37.8,81),(38.4,86),(38.8,84),(39.2,81),(39.6,77)): put(piano(m,2.2,.9),t,.75,.2,.4); put(bell(m,1.2),t,.16,-.2,.6)
for k in range(9): put(kick(.6) if k%2==0 else snare()*.35,35.5+k*.5,.55,0,.1)
# 9 the "shot"
for k in range(4):
    for m in(50,51,57): put(np.tanh(voice(m,.24,((700,1),(1200,.9),(2600,.4)),.01,.05)*5)*.4,40+k*.25,.5+.1*k,(m-52)*.1,.15)
put(noise(1.0,300,5000,.98,.01),40,.16,0,.1)
t=T(2.5); put(np.sin(2*np.pi*(34*t+14*(1-np.exp(-t*14))))*np.exp(-t*2.2),41,1.25,0,.35); put(noise(.7,100,3500,.002,.65)*np.exp(-T(.7)*7),41,.9,0,.6)
for k in range(46): put(noise(.05+.06*R.random(),1800,8000,.003,.04),41.25+1.5*R.random()**1.4,.16*R.random(),R.uniform(-.8,.8),.3)
put(click(),42.55,.7,.2,.2); put(noise(.7,1200,7000,.03,.6),42.6,.10,.2,.3); put(noise(2.6,300,1500,1.4,1.0),42.9,.05,0,.6)
mel([(42.25,62,.6),(43,69,.6),(43.75,74,.7),(44.5,77,.7)])
# 10 ascent
chords(['Bb','C'],44.6,2.7,.75,1100)
for i in range(22): t=45+i*.25; ns=CH['Bb' if i<11 else 'C'][1]; put(piano(ns[i%4]+12*(i//8),2.4,.45+.02*i),t if t<50 else 49.9,.5,np.sin(i)*.6,.6)
for m,p in((65,-.4),(70,.4),(74,0)): put(voice(m,3.4,((600,1),(1000,.5),(2600,.15)),1.6,1.2),46.6,.34,p,.9)
put(noise(4.6,200,1800,3,1.2),45,.07,0,.5)
# 11 dark into gold
put(np.tanh(pad(26,3.4,260,.8,1.4)*7)*.4,50,.55,0,.3); put(noise(2.6,150,900,1.2,1.2),50.2,.14,.5,.4)
chords(['Gm'],50,2.6,.45,500); chords(['D'],52.5,3.0,.8,1100)
for t,m,v in((50.5,70,.5),(51.5,69,.5),(52.6,74,.7),(53.0,78,.8),(53.5,81,.8),(54.25,86,.7)): put(piano(m,3.5,v),t,.8,0,.5)
for m,t in((86,53.2),(90,53.6),(93,54.0)): put(bell(m,3),t,.22,.2,.8)
# 12
chords(['Dm','Bb'],55,2,.5,480); lights(55,2.1,.25,30,.26)
mel([(55.25,69,.6),(56,65,.5),(57,62,.5),(58,57,.4)])
for k in range(4): put(voice(38,.5,a=.1,r=.3),55.9+k,.35*(1-k*.22),-.7,.7)
for k in range(4): put(filt(kick(),hi=120),55.5+k,.5*(1-k*.2))
# space
L=int(3.2*SR); ir=R.standard_normal((L,2))*np.exp(-np.arange(L)/SR*2.1)[:,None]; ir=np.stack([filt(ir[:,c],180,5200) for c in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(wet)] for c in(0,1)],1); m=(dry+rv*.9)[:N]
m[:,0]=filt(m[:,0],lo=28); m[:,1]=filt(m[:,1],lo=28); f=np.ones(N); k=int(1.6*SR); f[-k:]=np.linspace(1,0,k)**1.4; m*=f[:,None]
m/=np.percentile(np.abs(m),99.7); m=np.tanh(m*.95); m*=.89/np.abs(m).max(); wavfile.write(sys.argv[1],SR,(m*32767).astype(np.int16))
for s in range(0,60,5): print(s,round(20*np.log10(np.sqrt((m[s*SR:(s+5)*SR]**2).mean())+1e-9),1),end=' | ')
