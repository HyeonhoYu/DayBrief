import os;DB=os.environ.get('DAYBRIEF','/home/claude/daybrief')
import sys,json,os,shutil,subprocess,time,glob;sys.argv=['x'];sys.path[:0]=[DB+'/shorts','.']
from make_short import tts_gemini_github,HENRY_VOICE
from episode import L,VOICE
V=dict(VOICE,H=HENRY_VOICE)
os.makedirs('got',exist_ok=True);O=subprocess.run(f'git -C {DB} remote get-url origin',shell=True,capture_output=True,text=True).stdout.strip()
W=json.load(open('got/w.json')) if os.path.exists('got/w.json') else {}
t0=time.time()
while time.time()-t0<470:
    M=[i for i in range(len(L)) if not os.path.exists(f'got/v{i:02d}.wav')]
    M.sort(key=lambda i:L[i][0]!='H')
    if not M:break
    B=M[:5];d='/tmp/bt';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);src=d
    try:tts_gemini_github([L[i][1] for i in B],[V[L[i][0]] for i in B],d,wait=200)
    except Exception as e:
        shutil.rmtree('/tmp/pp',ignore_errors=True)
        b=subprocess.run(['git','ls-remote','--heads',O,'tts/*'],capture_output=True,text=True).stdout.split()[-1].replace('refs/heads/','')
        subprocess.run(['git','clone','-q','--depth','1','-b',b,O,'/tmp/pp']);src='/tmp/pp/audio'
    w=json.load(open(src+'/words.json'))['lines'] if os.path.exists(src+'/words.json') else None;n=0
    for k,i in enumerate(B):
        p=f'{src}/v{k:02d}.wav'
        if os.path.exists(p):
            shutil.copy(p,f'got/v{i:02d}.wav');n+=1
            if w:W[str(i)]=w[k]
    json.dump(W,open('got/w.json','w'));print(int(time.time()-t0),B,'got',n,flush=True)
    if n<len(B):time.sleep(30)
print('missing',[i for i in range(len(L)) if not os.path.exists(f'got/v{i:02d}.wav')])
