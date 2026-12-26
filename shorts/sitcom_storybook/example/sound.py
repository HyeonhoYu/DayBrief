# effects: (name, time). A(i)/E(i) = start/end of line i, w(i,k) = start of word k in line i
m0=E(5)+.3
S=[('dun',.05),('ding',.15),('crash',A(1)-.15),('rew',E(1)+.1),('stamp',E(1)+1.45),('stamp',E(1)+1.65),('ding',E(1)+1.7),('whoosh',A(2)-.3),
('whoosh',A(3)-.1),('ding',A(3)),('stamp',E(3)+.02),('page',A(4)-.25),('pop',w(4,2)),('scr',w(4,4)+.3),('ding',A(5)-.1),('pop',A(5)+.2),
('stamp',m0),('boing',m0+.1),('stamp',m0+.8),('stamp',m0+1.6),('stamp',m0+2.4),('snore',m0+2.55),
('click',A(6)-.25),('snore',w(6,7)+.2),('page',A(7)-.5),('ding',A(7)-.1),('pop',w(8,7)),('slide',w(8,8)),('pop',w(9,5)),
('page',A(10)-.6),('ding',w(10,1)),('pop',w(10,9)),('stamp',w(11,2)),('stamp',w(11,4)),
('whoosh',A(12)-.4),('whoosh',A(13)-.1),('ding',A(13)),('stamp',E(13)+.02),('dun',A(14)-.4),('sq',A(15)-.1),('ding',A(16)-.8),('choir',A(16)-.6),
('click',A(17)-.3),('pop',w(18,0)),('dun',A(19)-.15),('rim',E(19)+.2),('ding',E(19)+.5),('ding',E(19)+.75)]
# places where the music stops, so that a line or a silence lands
MU=[(E(9)+.1,A(10)-.6),(0,E(1)+1.35),(E(3)+.02,A(5)-.1),(A(6)-.3,A(7)-.5),(A(14)-.45,E(14)+.35),(A(17)-.35,E(19)+.3)]
MUSIC_START=E(1)+1.4
for j,n in enumerate((60,64,67,72)):add(mu,D['dur']-1.3+j*.1,piz(n,1.2),.2)
