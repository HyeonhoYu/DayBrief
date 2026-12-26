import json,subprocess,base64,os,sys;sys.path.insert(0,'.')
from episode import OUT
from playwright.sync_api import sync_playwright
D=json.load(open('tl.json'));N=round(D['dur']*30)
ff=subprocess.Popen('ffmpeg -v error -y -f image2pipe -c:v mjpeg -r 30 -i - -i mix.wav -map 0:v -map 1:a -vf scale=out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 21 -c:a aac -b:a 192k -shortest -movflags +faststart'.split()+['tmp_film.mp4'],stdin=subprocess.PIPE)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']);g=b.new_page(viewport={'width':1080,'height':1920});g.goto('file://'+os.getcwd()+'/ep.html');g.evaluate('d=>boot(d)',D)
    c=g.context.new_cdp_session(g)
    for i in range(N): g.evaluate('t=>render(t)',i/30);ff.stdin.write(base64.b64decode(c.send('Page.captureScreenshot',{'format':'jpeg','quality':93,'optimizeForSpeed':True})['data']))
ff.stdin.close();r=ff.wait();print('ffmpeg',r)
if r==0:os.replace('tmp_film.mp4',OUT);print(OUT)
