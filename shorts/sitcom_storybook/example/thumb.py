import json,base64,subprocess,os
from playwright.sync_api import sync_playwright
J="""()=>{T=0;b=0;q0=0;X.setTransform(1,0,0,1,0,0);const m=IM[1],z=1080/m.width;X.drawImage(m,0,960-m.height*z/2+120,1080,m.height*z);
const O={f:'L',oc:'#fff',o:40};tx('STEP ONE:',540,190,120,'#3560c4',{...O,r:-.03});tx('WATCH A',540,330,140,'#e8443a',{...O,r:-.03});tx('VIDEO?!',540,480,160,'#e8443a',{...O,r:-.03})}"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']);g=b.new_page(viewport=dict(width=1080,height=1920));g.goto('file://'+os.getcwd()+'/ep.html');g.wait_for_timeout(500);g.evaluate('d=>window.boot(d)',json.load(open('tl.json')));g.evaluate(J)
    open('t.png','wb').write(base64.b64decode(g.evaluate("document.getElementById('c').toDataURL('image/png')").split(',')[1]))
subprocess.run(['ffmpeg','-v','error','-y','-i','t.png','-q:v','2','/tmp/short_2026-12-26_sitcom_thumb.jpg'],check=True)
