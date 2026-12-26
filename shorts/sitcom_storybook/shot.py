import json,sys,os,cv2,numpy as np
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']);g=b.new_page(viewport={'width':1080,'height':1920});g.on('pageerror',lambda e:print('ERR',e));g.goto('file://'+os.getcwd()+'/ep.html');g.evaluate('d=>boot(d)',json.load(open('tl.json')));I=[]
    T=[float(x) for x in sys.argv[1:]] or [round(x+.55,2) for x in g.evaluate('SH.map(s=>s[0])')]
    print(T)
    for t in T: g.evaluate('t=>render(t)',t);I.append(cv2.resize(cv2.imdecode(np.frombuffer(g.screenshot(type='jpeg',quality=90),np.uint8),1),(360,640),interpolation=cv2.INTER_AREA))
    while len(I)%5:I.append(I[0]*0)
    cv2.imwrite('a.jpg',np.vstack([np.hstack(I[i:i+5]) for i in range(0,len(I),5)]))
