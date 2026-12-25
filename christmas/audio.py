# Synthesised sound effects only (no music), timed to index.html
import numpy as np, sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;N=16*SR;L=np.zeros(N);Rr=np.zeros(N);g=np.random.default_rng(4)
def add(t,x,v,pan=0):
    i=int(t*SR);x=x[:N-i]*v;L[i:i+len(x)]+=x*np.sqrt((1-pan)/2);Rr[i:i+len(x)]+=x*np.sqrt((1+pan)/2)
T=lambda d:np.arange(int(d*SR))/SR
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
noise=lambda d:g.standard_normal(int(d*SR))
def bell(f,d=.5):
    t=T(d);return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in((1,1,9),(2.76,.5,14),(5.4,.25,22)))
def thud(f,d=.5):
    t=T(d);return np.sin(2*np.pi*(f*t+18*(1-np.exp(-t*30))/30))*np.exp(-t*11)+.25*bp(noise(d),150,1200)*np.exp(-t*30)
# lights rattle: small glassy ticks as bulbs appear
for a,b,n,p0,p1 in((.35,2,21,-.8,.8),(2,3.1,15,-.6,-.6),(3.1,4.4,21,-.8,.8)):
    for i in range(n*2):
        u=(i+g.random()*.7)/(n*2);t=T(.06);add(a+(b-a)*u,np.sin(2*np.pi*g.uniform(2600,5200)*t)*np.exp(-t*90)+.3*noise(.06)*np.exp(-t*160),g.uniform(.04,.1),p0+(p1-p0)*u)
add(4.6,bp(noise(.4),500,2500)*np.sin(np.pi*T(.4)/.4)**2,.25,-.5)      # hat whoosh
add(5.0,thud(110,.3),.3,-.5)
t=T(.03);add(5.75,noise(.03)*np.exp(-t*220),.5,-.5)                      # plug click
t=T(.35);add(5.8,bp(noise(.35),2500,11000)*np.exp(-t*12)*(g.random(len(t))>.6),.4,-.5)  # spark
t=T(9.9);hum=sum(np.sin(2*np.pi*f*t)*a for f,a in((100,1),(200,.5),(300,.2)));add(6,hum*np.minimum(t/.5,1)*np.exp(-t*.25),.035)
for i in range(16):add(6+i*.05,bell(1200*2**(g.choice([0,2,4,7,9,12])/12),.5),.03,-.8+i*.1)
t=T(1.2);add(7.6,bp(noise(1.2),700,5000)*(.4+.6*np.abs(np.sin(2*np.pi*5*t)))*np.sin(np.pi*t/1.2),.22,.6)       # tree rustle
add(8.7,thud(80,.4),.35,.5)
for k in range(12):                                                    # sleigh bells
    for f in g.uniform(2300,4600,5):add(8.95+k*.17+g.random()*.015,bell(f,.3),.028 if k%2 else .045,g.uniform(-.5,.5))
add(9.55,bp(noise(.42),300,1800)*(T(.42)/.42)**2,.3,-.3)                # gift falling
add(9.95,thud(62,.7),1.0,-.3);add(10.22,thud(75,.4),.35,-.3);add(10.4,thud(85,.3),.12,-.3)
add(11.1,bp(noise(.9),300,2600)*np.sin(np.pi*T(.9)/.9)**2,.28)          # rise to centre
for tt,f in((11.7,1047),(12.5,1319),(13.2,1568)):add(tt,bell(f,1.4)+.5*bell(f*2,1.4),.09)
wind=bp(noise(16),200,700);add(0,wind*(.6+.4*np.sin(2*np.pi*T(16)/7))*np.minimum(T(16)/1.5,1),.035)
x=np.stack([L,Rr],1);d=np.zeros_like(x)
for ms,a in((37,.22),(61,.16),(97,.1)):k=int(ms*SR/1000);d[k:]+=x[:-k,::-1]*a
x+=d;x*=np.clip((16-np.arange(N)/SR)/.6,0,1)[:,None];x=np.tanh(x*1.4);x*=.8/np.abs(x).max()
wavfile.write(sys.argv[1],SR,(x*32767).astype('int16'))
