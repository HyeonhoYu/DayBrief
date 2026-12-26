import json,re,subprocess,numpy as np,soundfile as sf
import sys;sys.path.insert(0,'.')
from episode import L,KEEP,ST,NOSPLIT,END
SR=24000;WHO=sorted({s for s,_ in L}|set('HGM'))
def rd(p):
    x,_=sf.read(p);return x if x.ndim==1 else x.mean(1)
def lvl(x,db=-19):
    a=x[np.abs(x)>.02];return x*10**(db/20)/np.sqrt((a**2).mean())
def robot(x):
    sf.write('/tmp/r.wav',x,SR);subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/r.wav','-af',f'asetrate={int(SR*1.07)},aresample={SR},atempo=0.96,aecho=0.85:0.7:9|17:0.28|0.16','-ar',str(SR),'/tmp/r2.wav'],check=True);return rd('/tmp/r2.wav')
H=240
def sil(x,m):
    e=np.array([np.sqrt((x[j:j+H]**2).mean()) for j in range(0,len(x)-H,H)])>.012;o=[];s=None
    for i,v in enumerate(e):
        if not v and s is None:s=i
        if v and s is not None:
            if i-s>=m and s>0:o.append((s,i))
            s=None
    return o
def tight(x,keep):
    for s,e in reversed(sil(x,keep+4)):
        c=(e-s-keep)*H;m=(s+keep//2)*H;x=np.concatenate([x[:m],x[m+c:]])
    return x
t=0;O=[];seg=[]
for i,(s,txt) in enumerate(L):
    x=lvl(rd(f'got/v{i:02d}.wav'))
    if s=='G':x=robot(x)
    x=tight(x,KEEP.get(i,24));a=np.where(np.abs(x)>.012)[0];x=x[max(0,a[0]-480):a[-1]+int(.1*SR)]
    w=txt.split();idx=[k for k,u in enumerate(w[:-1]) if u[-1] in '.,?!'];S=sorted(sil(x,9),key=lambda q:q[0]-q[1])
    if len(S)<len(idx):idx=[k for k in idx if w[k][-1]!=','][:len(S)] if len([k for k in idx if w[k][-1]!=','])>=1 else idx[:len(S)]
    S=sorted(S[:len(idx)]);B=[0]+[k+1 for k in idx]+[len(w)];E=[0]+[v for q in S for v in q]+[len(x)//H];W=[]
    for n in range(len(B)-1):
        p,q=E[2*n]*H/SR,E[2*n+1]*H/SR;ws=w[B[n]:B[n+1]];c=np.cumsum([0]+[len(u)+1.5 for u in ws]);W+=[[u,p+(q-p)*c[k]/c[-1],p+(q-p)*c[k+1]/c[-1]] for k,u in enumerate(ws)]
    t+=ST.get(i,.4);O.append(dict(i=i,who=s,a=round(t,3),b=round(t+len(x)/SR,3),words=[[u,round(t+p,3),round(t+q,3)] for u,p,q in W]));seg.append((s,t,x));t+=len(x)/SR
DUR=round(t+END,1);N=int(DUR*SR);Y={k:np.zeros(N) for k in WHO}
for s,a,x in seg:j=int(a*SR);Y[s][j:j+len(x)]+=x
def env(x): e=np.sqrt((x[:N//800*800].reshape(-1,800)**2).mean(1));e/=np.percentile(e[e>.01],88);return np.convolve(e.clip(0,1.1),[.2,.6,.2],'same').round(3).tolist()
C=[]
for l in O:
    s=0;w=l['words']
    for j,x in enumerate(w):
        if j==len(w)-1 or (x[0][-1] in '.?!' and not (l['i'] in NOSPLIT)):C.append([w[s][1]-.04,x[2]+.35,' '.join(z[0] for z in w[s:j+1]),l['who']]);s=j+1
for a,b in zip(C,C[1:]):a[1]=min(a[1],b[0])
for k in WHO:sf.write(k+'.wav',Y[k],SR)
json.dump(dict(dur=DUR,lines=O,caps=C,env={k:env(Y[k]) for k in WHO}),open('tl.json','w'));print(DUR)
for o in O:print(o['i'],o['who'],o['a'],o['b'],' '.join(f'{u}@{p:.1f}' for u,p,q in o['words']))
