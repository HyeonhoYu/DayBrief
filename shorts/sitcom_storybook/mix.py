import json,numpy as np,soundfile as sf,subprocess
SR=44100;D=json.load(open('tl.json'));N=int(D['dur']*SR);rng=np.random.default_rng(5);LN={l['i']:l for l in D['lines']}
f=lambda m:440*2**((m-69)/12); tt=lambda d:np.arange(int(d*SR))/SR
nz=lambda t:np.diff(rng.normal(size=len(t)+1))
def lp(x,k):
    k=int(k);g=np.hanning(k+2)[1:-1];return np.convolve(x,g/g.sum(),'same')
fx=np.zeros(N+SR*3);mu=np.zeros(N+SR*3)
def add(b,t,x,g):
    i=max(0,int(t*SR))
    if i<N:b[i:i+len(x)]+=x*g
t=tt(.3);gav=(np.sin(2*np.pi*190*t)*np.exp(-t*38)+.6*np.sin(2*np.pi*410*t)*np.exp(-t*60)+.7*nz(t)*np.exp(-t*120)+.6*np.sin(2*np.pi*85*t)*np.exp(-t*20))
t=tt(.35);thud=np.sin(2*np.pi*(70*t+6*(1-np.exp(-t*40))))*np.exp(-t*14)+.35*nz(t)*np.exp(-t*60)
t=tt(.13);pop=np.sin(2*np.pi*(420*t+1700*t*t))*np.exp(-t*26)
t=tt(.45);wh=lp(rng.normal(size=len(t)),14)*np.sin(np.pi*t/.45)**2*2.2
t=tt(.05);tick=np.sin(2*np.pi*1100*t)*np.exp(-t*90)
t=tt(1.6);low=(np.sin(2*np.pi*55*t)+.5*np.sin(2*np.pi*82.4*t))*np.minimum(1,t/.05)*np.exp(-t*2.2)
bell=lambda m,d=1.:(lambda t:(np.sin(2*np.pi*f(m)*t)+.4*np.sin(2*np.pi*f(m)*2.76*t)*np.exp(-t*8))*np.exp(-t*5))(tt(d))
t=tt(.14);beep=np.sign(np.sin(2*np.pi*880*t))*.3*np.minimum(1,(.14-t)/.02);beepup=np.sign(np.sin(2*np.pi*1320*t))*.3*np.minimum(1,(.14-t)/.02);beepup=np.concatenate([beepup,beepup])
t=tt(.95);fr=900*np.exp(-1.7*t);slide=np.sin(2*np.pi*np.cumsum(fr)/SR+.5*np.sin(2*np.pi*7*t))*np.minimum(1,t/.03)*np.minimum(1,(.95-t)/.1)
t=tt(1.);crash=(lp(nz(t)*3,2))*np.exp(-t*6)+np.sin(2*np.pi*70*t)*np.exp(-t*12);
t=tt(.3);scr=lp(rng.normal(size=len(t)),3)*np.abs(np.sin(2*np.pi*9*t))*np.sin(np.pi*t/.3)
sn=lambda:(lambda t:nz(t)*np.exp(-t*22)+.5*np.sin(2*np.pi*190*t)*np.exp(-t*26))(tt(.2))
t=tt(1.);cym=nz(t)*np.exp(-t*4.5);rim=np.zeros(int(1.5*SR));
for a,x,g in((0,sn(),.8),(.14,sn(),.8),(.42,thud,.9),(.42,cym,.5)):i=int(a*SR);rim[i:i+len(x)]+=x[:len(rim)-i]*g
t=tt(.5);gasp=lp(rng.normal(size=len(t)),9)*np.sin(np.pi*np.minimum(1,t/.5))**1.2*(1+t*2)
gasp+=.05*sum(np.sin(2*np.pi*(q*(1+.6*t))*t) for q in(520,610,700,830))*np.sin(np.pi*t/.5)
X=dict(gavel=(gav,.55),stamp=(thud,.5),pop=(pop,.2),whoosh=(wh,.35),tick=(tick,.1),low=(low,.28),ding=(bell(88),.13),beep=(beep,.16),beepup=(beepup,.16),slide=(slide,.17),crash=(crash,.3),scr=(scr,.5),rim=(rim,.38),gasp=(gasp,.6))

rub=np.zeros(int(1.2*SR));q=tt(1.2);rub=lp(rng.normal(size=len(q)),6)*np.abs(np.sin(2*np.pi*4.6*q))**.7*np.minimum(1,(1.2-q)/.1)*2;X['rub']=(rub,.42);X['blink']=(np.concatenate([bell(84,.12),bell(79,.3)]),.12)

def piz(m,d=.4):t=tt(d);return (np.sin(2*np.pi*f(m)*t)+.6*np.sin(4*np.pi*f(m)*t)*np.exp(-t*10)+.3*np.sin(6*np.pi*f(m)*t)*np.exp(-t*18))*np.exp(-t*11)*np.minimum(1,t/.003)

t=tt(.9);X['rew']=(np.sin(2*np.pi*np.cumsum(500+2600*(t/.9)+600*np.sin(2*np.pi*22*t))/SR)*.5*np.minimum(1,(.9-t)/.1)+nz(t)*.12,.22)
t=tt(.45);X['boing']=(np.sin(2*np.pi*np.cumsum(180+260*np.abs(np.sin(2*np.pi*5*t))*np.exp(-t*3))/SR)*np.exp(-t*6),.45)
t=tt(1.2);X['dun']=(sum(np.sin(2*np.pi*f(k)*t)+.4*np.sin(4*np.pi*f(k)*t) for k in(36,42,48))*np.exp(-t*2.6)*np.minimum(1,t/.005)+.6*nz(t)*np.exp(-t*50),.24)
t=tt(.09);X['click']=(nz(t)*np.exp(-t*90),.35)
t=tt(.6);X['sq']=(np.sin(2*np.pi*np.cumsum(1400+500*np.sin(2*np.pi*7*t))/SR)*np.sin(np.pi*t/.6)*.6,.14)
t=tt(1.0);X['hiss']=(nz(t)*np.sin(np.pi*t)**.6*.6,.24)
t=tt(.32);X['bite']=(nz(t)*(np.exp(-((t-.05)/.025)**2)+.8*np.exp(-((t-.16)/.03)**2)+.5*np.exp(-((t-.26)/.02)**2)),.45)
t=tt(.7);X['snore']=(lp(rng.normal(size=len(t)),40)*(1+np.sin(2*np.pi*28*t))*np.sin(np.pi*t/.7)*5,.3)
t=tt(1.5);X['choir']=(sum(np.sin(2*np.pi*f(k)*t*(1+.002*np.sin(2*np.pi*5*t))) for k in(60,64,67,72,76))*np.sin(np.pi*t/1.5)**.6*.4,.3)
t=tt(1.6);X['trom']=(np.concatenate([(lambda u,k:np.tanh(2*np.sin(2*np.pi*f(k)*u+.3*np.sin(2*np.pi*6*u)))*np.minimum(1,u/.02)*np.minimum(1,(u[-1]-u)/.05))(tt(d),k) for k,d in((55,.28),(54,.28),(53,.28),(52,.75))]),.2)
A=lambda i:LN[i]['a'];E=lambda i:LN[i]['b'];w=lambda i,k:LN[i]['words'][k][1]
t=tt(.35);X['page']=(lp(rng.normal(size=len(t)),5)*np.sin(np.pi*t/.35)**1.5*1.5,.3);t=tt(.5);X['horn']=(np.sin(2*np.pi*2100*t+3*np.sin(2*np.pi*38*t))*np.minimum(1,t/.01)*np.minimum(1,(.5-t)/.05),.2)
exec(open('sound.py').read())   # gives S (effects), MU (music pauses), MUSIC_START and any extra notes
for k,t0 in S:add(fx,t0,*X[k])
B=60/138;bl=[48,55,52,55,53,57,55,47];hi=[72,None,76,79,None,76,74,None,77,None,76,74,None,71,72,None]
i=0;t0=MUSIC_START
while t0<D['dur']-1.2:
    if not any(p<t0<q for p,q in MU):
        if i%2==0:add(mu,t0,piz(bl[(i//2)%8],.4),.26)
        else:add(mu,t0,piz(bl[(i//2)%8]+12,.2)+piz(bl[(i//2)%8]+19,.2),.08);add(mu,t0,nz(tt(.04))*np.exp(-tt(.04)*110),.07)
        if hi[i%16]:add(mu,t0,piz(hi[i%16]),.12)
    i+=1;t0+=B/2
for q0,n in((A(14)-.3,36),(E(14)+.15,35),(A(19)-.1,38),(w(4,4)+.25,41)):add(mu,q0,piz(n,.9),.3)
def up(p):
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-ar',str(SR),'/tmp/u.wav'],check=True);x,_=sf.read('/tmp/u.wav');return np.pad(x,(0,max(0,N-len(x))))[:N]
ta=np.arange(N)/SR
# 1. every line of dialogue gets the same loudness and a little presence
from scipy.signal import butter,sosfiltfilt,sosfilt
from scipy.ndimage import maximum_filter1d,uniform_filter1d
db=lambda x:10**(x/20)
def clean(x,pres):
    x=sosfilt(butter(2,85,'hp',fs=SR,output='sos'),x);return x+pres*sosfiltfilt(butter(1,[1800,5200],'bp',fs=SR,output='sos'),x)
V={k:clean(up(k+'.wav'),.6 if k=='G' else .35) for k in {l['who'] for l in D['lines']}};v=np.zeros(N)
for l in D['lines']:
    a,b=max(0,int((l['a']-.05)*SR)),min(N,int((l['b']+.12)*SR));x=V[l['who']][a:b].copy();r=np.sqrt((x**2).mean());x*=db(-19)/r
    e=np.sqrt(np.maximum(uniform_filter1d(x**2,int(.03*SR)),0));x*=np.minimum(1,(np.maximum(e,1e-6)/db(-17))**-.4)   # gentle compression
    x*=db(-19)/np.sqrt((x**2).mean());k=int(.02*SR);x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);v[a:b]+=x
# 2. effects and music step back before each word and return after it
e=maximum_filter1d(np.abs(v)[::441],45);on=uniform_filter1d((e>.02).astype(float),16);on=np.interp(ta,np.arange(len(on))*.01,on)
f1=np.tanh(fx[:N]*1.1)*db(-10)*db(-11*on);m1=mu[:N]*db(-3)*db(-8*on)
c=f1+m1;rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
print('line, voice minus everything else (dB):',[(l['i'],round(rms(v[int(l['a']*SR):int(l['b']*SR)])-rms(c[int(l['a']*SR):int(l['b']*SR)]),1)) for l in D['lines']]);print('loudest effect',np.abs(f1).max(),'loudest voice',np.abs(v).max())
sf.write('pre.wav',np.stack([v+c,v+c],1)*.6,SR)
# 3. one fixed gain and a limiter, so quiet gaps are never pumped up
import re
q=subprocess.run('ffmpeg -hide_banner -i pre.wav -af ebur128 -f null -',shell=True,capture_output=True,text=True).stderr;I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',q)[-1])
subprocess.run(f'ffmpeg -v error -y -i pre.wav -af volume={-15.5-I}dB,aresample=192000,alimiter=limit=0.8:attack=2:release=60:level=false,aresample=48000 mix.wav',shell=True,check=True)

