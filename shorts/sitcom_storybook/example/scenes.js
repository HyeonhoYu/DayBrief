const cls=()=>{X.fillStyle='#bfe6df';X.fillRect(-300,-300,1700,2600);F(rr(80,430,920,430,16),'#2f7a5f',14,'#b9793f');floor(1180,'#e9b377')};
const home=()=>{X.fillStyle='#ffe2b8';X.fillRect(-300,-300,1700,2600);F(rr(90,420,300,300,10),'#9ddcf0',10);L([[240,420],[240,720]],8);L([[90,570],[390,570]],8);floor(1250,'#d9934a')};
const desk=(y=1180,c='#f2b86f')=>{F([[60,y],[1020,y],[1080,y+60],[0,y+60]],c,9);F(rect(50,y+60,980,600),'#d9934a',9)};
const tv=(x,y,W,H,kind,k=1)=>at(x,y,k,()=>{F(rr(-W/2-20,-H/2-20,W+40,H+40,24),'#2b2540',9);F(rect(-W/2,-H/2,W,H),kind=='slide'?'#fff':'#6fc3f0',6);if(kind=='slide'){F(rect(-W*.38,-H*.36,W*.76,H*.16),'#3560c4',5);for(let i=0;i<3;i++){dot(-W*.32,-H*.02+i*H*.18,10,INK);L([[-W*.25,-H*.02+i*H*.18],[W*.3-i*40,-H*.02+i*H*.18]],8,'#8fa3c8')}}else{F([[-H*.18,-H*.24],[H*.26,0],[-H*.18,H*.24]],'#fff',8)}});
const browser=(x,y,W,H,head,sub,k=1)=>at(x,y,k,()=>{F(rr(-W/2,-H/2,W,H,18),'#fff',9);F(rr(-W/2,-H/2,W,62,18),'#c3cddb',9);for(let i=0;i<3;i++)dot(-W/2+40+i*36,-H/2+31,11,['#e8443a','#ffc531','#1f9d55'][i]);tx(head,0,-H/2+130,Math.min(80,W*.1),'#e8443a',{f:'L',o:0});tx(sub,0,-H/2+215,Math.min(46,W*.06),INK,{o:0});for(let i=0;i<3;i++)L([[-W*.38,-H/2+290+i*44],[W*(.2+.15*h(i)),-H/2+290+i*44]],8,'#8fa3c8')});
const page=()=>{X.fillStyle='#fffbef';X.fillRect(-300,-300,1700,2600);X.fillStyle='#d7e8f6';for(let y=200;y<1920;y+=62)X.fillRect(0,y,1080,3);X.fillStyle='#f3b0b0';X.fillRect(110,0,4,1920)};
function star(x,y,r){if(r<2)return;F(Array.from({length:10},(_,i)=>{const q=i%2?r*.5:r,g=-1.57+i*.628;return[x+Math.cos(g)*q,y+Math.sin(g)*q]}),'#ffc531',9);tx('FACT',x,y+6,r*.42,INK,{o:0})}
const SRC=()=>{tx('Trust and Maloy, UMass Amherst (2026).',670,1250,32,'#5b6378',{o:0});tx('3,161 activities from 8 chatbots. Via The Conversation.',670,1295,32,'#5b6378',{o:0})};
function fact(mode){page();{const m=FR(10,'H');if(m&&m.width){X.save();X.beginPath();X.arc(150,1330,105,0,7);X.clip();const z=350/m.width;X.drawImage(m,150-175,1330-105-z*m.height*.27,350,z*m.height);X.restore();L(ell(150,1330,105),9)}}star(200,340,120*bk(P(T,a(7)-.1,.25)));
 if(mode<2){const g=T>w(8,7,-.1),vk=mode==1&&T>w(9,5,-.1);tx('ACTIVITIES THAT USED TECH',590,440,48,INK,{o:0,f:'L'});
  for(let i=0;i<10;i++)for(let j=0;j<10;j++){const x=360+i*62,y=530+j*62,on=g&&j==9;if(on&&vk){F([[x-16,y-20],[x+20,y],[x-16,y+20]],i<7?'#e8443a':'#3560c4',5)}else dot(x,y,22,on?'#1f9d55':'#c3cddb')}
  if(g)tx('ABOUT 10%',640,1190,110,'#1f9d55',{f:'L',oc:'#fff',o:30,k:bk(P(T,w(8,7,-.05),.2))});
  if(vk){F(rr(130,1130,820,120,20),'#fff',8);tx('MOSTLY VIDEOS + SLIDES',540,1192,64,'#e8443a',{f:'L',o:0,k:bk(P(T,w(9,5,-.05),.2))})}
  if(!vk)SRC()}
 else{tx('MEANINGFUL TECH IDEAS',590,440,52,INK,{o:0,f:'L'});const n=T>w(10,1,-.1);
  for(let i=0;i<8;i++){const x=300+(i%4)*170,y=i<4?560:740,gold=n&&(i==1||i==6);at(x,y,1,()=>{F(rr(-62,-56,124,104,22),gold?'#ffc531':'#c3cddb',8);F(rr(-42,-36,84,58,12),'#fff3d2',6);dot(-18,-8,9,INK);dot(18,-8,9,INK);if(gold){L([[0,-56],[0,-84]],6);dot(0,-92,14,'#fff59a')}})}
  if(n)tx('2 OF 8',640,890,96,'#e8a400',{f:'L',oc:'#fff',o:28,k:bk(P(T,w(10,1,-.05),.2))});
  const bk2=bk(P(T,w(10,9,-.1),.3));if(bk2>0)browser(660,1120,620,330,'THE STUDENT TIMES','built by students',bk2)}
}
const rew=()=>{cls();at(540,900,1,()=>mia(0,0,1.5,{t:'scream',mw:70,J:90,shock:1,p:.12,noblink:1}));X.fillStyle='rgba(120,130,170,.35)';X.fillRect(0,0,1080,1920);for(let i=0;i<12;i++){X.fillStyle=`rgba(255,255,255,${.25+.4*h(i+Math.floor(T*20))})`;X.fillRect(0,(i*170+T*3000)%2000-60,1080,14+h(i)*26)}at(540+Math.sin(T*50)*7,880,1,()=>{F(rect(-470,-170,940,340),'#fff',12);tx('<<  ONE WEEK',0,-55,104,INK,{o:0,f:'L'});tx('EARLIER',0,70,104,INK,{o:0,f:'L'})},-.03)};
const MD=[['MONDAY','A VIDEO','video','#8fd3f5','#a9def8'],['TUESDAY','SLIDES','slide','#ffd84a','#ffe588'],['WEDNESDAY','A VIDEO OF SLIDES','video','#8c86d8','#a29ce6'],['THURSDAY','SLIDES OF A VIDEO','slide','#ff8a7a','#ffa598']];

const NIMG=16;const IM=[];window.IMGP=Promise.all(Array.from({length:NIMG},(_,i)=>new Promise(r=>{const m=new Image();m.onload=r;m.onerror=r;m.src=`img/i${String(i).padStart(2,'0')}.png`;IM[i]=m})));
const ANIM=[0,3,4,5,6,9,10,11,12,13,14,15],IMV={};window.IMGP=Promise.all([window.IMGP,...ANIM.flatMap(i=>['m','e'].map(k=>new Promise(r=>{const m=new Image();m.onload=()=>{IMV[i+k]=m;r()};m.onerror=r;m.src=`img/i${String(i).padStart(2,'0')}${k}.png`})))]);
const FR=(i,who)=>{if(who&&IMV[i+'m']&&E(who)>.2)return IMV[i+'m'];if(IMV[i+'e']&&(T+i*.7)%3.1>2.96)return IMV[i+'e'];return IM[i]};
const pic=(i,t0=0,dx=0,who)=>{const m=FR(i,who);const z=1080/m.width*(1.02+.05*P(T,t0,5));const w_=m.width*z,h_=m.height*z;X.drawImage(m,540-w_/2+dx,960-h_/2,w_,h_)};
const card=(i,fy=.32,who)=>{const m=FR(i,who);const z=980/m.width,h_=m.height*z;X.drawImage(m,50,330-(h_-1260)*fy,980,h_)};
const note=(lines,t0,y=1230)=>{const k=bk(P(T,t0,.22));if(k<=0)return;at(540,y,k,()=>{F(rect(-400,-110,800,220),'#fff',10);lines.forEach(([s,c],j)=>tx(s,0,-40+j*80,62,c,{o:0}))},-.03)};
let SH=[];
function build(){const m0=z(5)+.3;SH=[
[0,()=>{pic(0,0,0,'G');big('TECH DAY',540,1250,130,'#fff',.1,{oc:INK})}],
[a(1)-.15,()=>{const k=P(T,a(1)-.15,.9);at(540+Math.sin(T*70)*8,960,1+.12*k,()=>{X.translate(-540,-960);pic(1,a(1))})}],
[z(1)+.1,()=>{pic(1,a(1));X.fillStyle='rgba(120,130,170,.4)';X.fillRect(0,0,1080,1920);for(let i=0;i<12;i++){X.fillStyle=`rgba(255,255,255,${.25+.4*h(i+Math.floor(T*20))})`;X.fillRect(0,(i*170+T*3000)%2000-60,1080,14+h(i)*26)}at(540+Math.sin(T*50)*7,880,1,()=>{F(rect(-470,-170,940,340),'#fff',12);tx('<<  ONE WEEK',0,-55,104,INK,{o:0,f:'L'});tx('EARLIER',0,70,104,INK,{o:0,f:'L'})},-.03)}],
[z(1)+1.35,()=>{pic(2,z(1)+1.35);big('GRADEY PLANS',540,1180,120,'#e8443a',z(1)+1.45,{oc:'#fff',o:30});big('THE LESSON',540,1310,130,'#3560c4',z(1)+1.65,{oc:'#fff',o:30,r:-.02})}],
[a(2)-.3,()=>pic(3,a(2)-.3,0,'H')],
[a(3)-.06,()=>{const k=bk(P(T,a(3)-.06,.14));at(540,960,.85+.15*k,()=>{X.translate(-540,-960);pic(4,a(3),0,'G')});big('DONE!',540,1250,190,'#e8443a',a(3)-.02,{oc:'#fff',o:40,r:-.08})}],
[a(4)-.25,()=>{pic(5,a(4)-.25,0,'H');note([['Step 1:','#3560c4'],['Watch a video','#e8443a']],w(4,2,-.05))}],
[a(5)-.12,()=>{pic(6,a(5),0,'G');big('TECHNOLOGY!',540,1250,120,'#3560c4',a(5),{oc:'#fff',o:32})}],
...[['MONDAY','A VIDEO',7],['TUESDAY','SLIDES',7],['WEDNESDAY','A VIDEO OF SLIDES',8],['THURSDAY','SLIDES OF A VIDEO',8]].map(([d,c,im],i)=>[m0+i*.8,()=>{pic(im,m0+(im-7)*1.6,(i%2?-1:1)*20);big(d,540,1170,110,'#fff',m0+i*.8,{oc:INK});big(c,540,1300,i>1?84:110,'#ffd84a',m0+i*.8+.08,{r:-.02,oc:INK})}]),
[a(6)-.25,()=>{const n=T>w(6,7,-.1);frz('#8f8ab8',()=>{card(9,.28,'M');if(n)for(let j=0;j<3;j++){const k=(T*.9+j/3)%1;tx('Z',780+k*120,600-k*200,70+k*50,'#3560c4',{k:1,r:.2})}},'MIA','Last touched a keyboard: October')}],
[a(7)-.5,()=>fact(0)],
[a(9)-.3,()=>fact(1)],
[a(10)-.6,()=>fact(2)],
[a(11)-.3,()=>{pic(10,a(11)-.3,0,'H');if(T>w(11,2,-.1))big('MAKE',330,1250,120,'#1f9d55',w(11,2),{oc:'#fff',o:30});if(T>w(11,4,-.1))big('> WATCH',720,1250,110,'#e8443a',w(11,4),{oc:'#fff',o:30})}],
[a(12)-.4,()=>pic(11,a(12)-.4,0,'M')],
[a(13)-.06,()=>{const k=bk(P(T,a(13)-.06,.14));at(540,960,.85+.15*k,()=>{X.translate(-540,-960);pic(12,a(13),0,'G')});big('DONE!',540,1250,190,'#e8443a',a(13)-.02,{oc:'#fff',o:40,r:-.08})}],
[a(14)-.4,()=>{at(540,960,1+.1*P(T,a(14)-.4,1.6),()=>{X.translate(-540,-960);pic(13,a(14),0,'H')})}],
[a(15)-.2,()=>{pic(14,a(15)-.2,Math.sin(T*14)*3,'G');big('I CLAP.',540,1250,130,'#ffd84a',w(15,2),{oc:INK})}],
[a(16)-.9,()=>{const k=io(P(T,a(16)-.8,.6));pic(15,a(16)-.9,0,'M');browser(540,330,700,320,'THE MIA TIMES','BREAKING: I MADE THIS',k)}],
[a(17)-.3,()=>{const s=T>w(18,2,-.1),o=T>a(19)-.1;frz('#8fa8c8',()=>{card(3,.25,'H');if(o){X.fillStyle='rgba(255,90,60,.22)';X.fillRect(0,0,1080,1920)}const k=bk(P(T,w(18,0,-.1),.25));if(k>0)at(300,1050,k,()=>{F(rect(-200,-150,400,300),'#fff',8);tx('MY PLAN',0,-95,46,INK,{o:0});tx('Step 1:',0,-30,42,'#3560c4',{o:0});if(s)tx('Watch a video',0,30,42,'#e8443a',{o:0})},-.08)},'DR. HENRY YU',o?'Caught.':'Plans every lesson himself')}],
[z(19)+.4,()=>{const t0=z(19)+.4;pic(15,t0);X.fillStyle='rgba(255,251,239,.55)';X.fillRect(0,0,1080,1920);tx('ARE YOUR STUDENTS',540,280,92,'#3560c4',{f:'L',oc:'#fff',o:30,k:bk(P(T,t0+.05,.25))});tx('MAKING',540,420,150,'#1f9d55',{f:'L',oc:'#fff',o:36,k:bk(P(T,t0+.3,.25))});tx('OR JUST WATCHING?',540,560,96,'#e8443a',{f:'L',oc:'#fff',o:30,k:bk(P(T,t0+.55,.25))});F(rect(-60,1300,1200,190),'#fffbef',9);tx('Study: Trust and Maloy (2026), via The Conversation.',540,1350,34,INK,{o:0});tx('Characters are fictional. Henry\'s voice is an AI',540,1400,30,'#5b6378',{o:0});tx('version of his own.',540,1440,30,'#5b6378',{o:0})}]
].sort((p,q)=>p[0]-q[0])}
const HIDE=()=>[[a(3)-.1,z(3)+.3],[a(13)-.1,z(13)+.3],[a(5)-.1,z(5)+.2]];
