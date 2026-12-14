import sys, json
sys.path.insert(0, "/home/claude/daybrief/shorts")
from make_countdown import images_github
S = sys.argv[1]
M = "/home/claude/daybrief/shorts/mascot/"
STY = ("Soft 3D animated-film style render, cute chubby toddler-like proportions with a big head, smooth matte clay-like skin, "
       "soft rosy cheeks, gentle studio lighting, high detail fabric texture. Full body, standing, facing the viewer, whole figure "
       "visible from the pompom to the shoes with some empty space around. Background: one flat solid pure magenta color (#FF00FF) "
       "everywhere, no floor, no shadow on the background, no other objects, no text, no white outline.")
ID = ("The same girl character as the reference picture: a little girl with a mustard-yellow knit beanie with a pompom, short "
      "chestnut-brown bob hair with bangs, big friendly eyes, a teal oversized hoodie with drawstrings and a front pocket, bare legs, "
      "white sneakers. Keep her outfit and colors exactly. ")
def pose(desc): return ID + desc + " " + STY
P = [
  {"text": "Turn this paper cut-out character into a 3D character. " + pose("She smiles with mouth closed in a big grin, pointing up with her right index finger, other hand in the hoodie pocket."), "refs": ["refs/point.png"]},
  {"text": "Same 3D character as the first picture, new pose matching the second picture. " + pose("Surprised: both hands on her cheeks, eyes wide, small round open mouth."), "refs": ["i00.png", "refs/shock.png"]},
  {"text": "Same 3D character as the first picture, new pose matching the second picture. " + pose("Laughing happily with eyes squeezed shut, one hand on her tummy."), "refs": ["i00.png", "refs/laugh.png"]},
  {"text": "Edit this picture: change ONLY the mouth to wide open as if saying 'ah' while talking. Keep everything else identical: pose, body, hands, hat, hair, eyes, colors, framing, magenta background.", "refs": ["i00.png"]},
  {"text": "Edit this picture: change ONLY the eyes to closed in a happy curve, as in a blink. Keep everything else identical: pose, body, hands, hat, hair, mouth, colors, framing, magenta background.", "refs": ["i00.png"]},
  {"text": "Edit this picture: change ONLY the mouth to a bigger open 'oh' shape as if talking. Keep everything else identical, magenta background.", "refs": ["i01.png"]},
  {"text": "Edit this picture: change ONLY the eyes to closed, as in a blink. Keep everything else identical, magenta background.", "refs": ["i01.png"]},
  {"text": "Edit this picture: change ONLY the mouth to wide open laughing. Keep everything else identical, magenta background.", "refs": ["i02.png"]},
  {"text": "Edit this picture: change ONLY the mouth to a closed smile. Keep everything else identical, eyes stay closed, magenta background.", "refs": ["i02.png"]},
]
refs = {f"refs/{p}.png": M + f"{p}_base.png" for p in ["point", "shock", "laugh"]}
print(images_github(P, S + "/j3d", ref_files=refs))
