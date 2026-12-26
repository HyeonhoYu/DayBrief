OUT="/tmp/short_2026-12-26_sitcom.mp4"
# speakers: H Henry (his own voice), G Gradey, M student, I interviewer
VOICE=dict(G="Puck",M="Leda",I="Kore")
L=[
 ('G', 'Step one. Watch a video.'),   # 0
 ('M', 'Noooooo!'),   # 1
 ('H', 'Gradey, plan a lesson with technology.'),   # 2
 ('G', 'Done!'),   # 3
 ('H', 'Step one. Watch a video?'),   # 4
 ('G', 'Technology!'),   # 5
 ('M', 'I love tech days. I get to nap.'),   # 6
 ('H', 'This part is real.'),   # 7
 ('H', 'Researchers checked chatbot civics lessons. Only about ten percent of the activities used any technology.'),   # 8
 ('H', 'And most of that was videos and slides.'),   # 9
 ('H', 'Only two of eight chatbots had a real idea. Students building their own news site.'),   # 10
 ('H', 'Students should make things. Not just watch.'),   # 11
 ('M', 'Can I build the news site?'),   # 12
 ('G', 'Done!'),   # 13
 ('H', 'Gradey.'),   # 14
 ('G', 'She builds. I clap.'),   # 15
 ('M', 'Breaking news. I made this!'),   # 16
 ('I', 'Professor, what is in your lesson plan?'),   # 17
 ('H', 'Step one. Watch a video.'),   # 18
 ('H', 'Oh no.'),   # 19
]
ST={0:.5,1:.1,2:3.3,3:.02,4:.3,5:.12,6:3.6,7:.6,8:.25,9:.3,10:.5,11:.4,12:.6,13:.02,14:.8,15:.3,16:1.0,17:.6,18:.3,19:.7}
KEEP={}
NOSPLIT=(0,4,11,16,18)
END=3.4
