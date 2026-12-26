"""Make the talking (mouth open) and blink (eyes closed) versions of storybook pictures.
Usage: python3 make_variants.py WORK/img 0 3 4 5 ...   (picture numbers of shots where a character speaks)
Asks Gemini (through img.py) for two edits of each picture, then face.py pastes only the changed face
area onto the original, so nothing else moves. Writes WORK/img/iNNm.png and iNNe.png.
Look at the results: delete any iNNe.png / iNNm.png that changed the character (lost glasses, tears,
another face), the shot then just keeps the still picture for that frame type."""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
img = sys.argv[1]; nums = [int(x) for x in sys.argv[2:]]
K = ("Edit the reference picture. Keep everything else exactly the same: same character, same pose, same clothes, "
     "same background, same colors, same art style, same framing and size. ")
P, refs = [], {}
for b in nums:
    r = f"refs/b{b:02d}.png"; refs[r] = os.path.join(img, f"i{b:02d}.png")
    P.append({"text": K + "Only change the mouth: open it wide in a talking 'ah' shape, showing the inside of the mouth. No text.", "refs": [r]})
    P.append({"text": K + "Only change the eyes: close them in a gentle blink, drawn as curved eyelid lines. Do not change the mouth. No text.", "refs": [r]})
raw = os.path.join(os.path.dirname(img.rstrip('/')), 'var_raw')
for s in range(0, len(P), 16):  # the workflow takes 16 prompts per request
    part = P[s:s + 16]; used = {k: v for k, v in refs.items() if any(k in p['refs'] for p in part)}
    json.dump({"prompts": part, "refs": used}, open('/tmp/var_req.json', 'w'))
    subprocess.run([sys.executable, os.path.join(HERE, 'img.py'), '/tmp/var_req.json', f'{raw}_{s}'], check=True)
sys.path.insert(0, HERE); from face import comp
for k, b in enumerate(nums):
    for j, kind in enumerate(('mouth', 'eyes')):
        n = 2 * k + j; src = f"{raw}_{n // 16 * 16}/i{n % 16:02d}.png"
        comp(os.path.join(img, f"i{b:02d}.png"), src, os.path.join(img, f"i{b:02d}{'m' if kind == 'mouth' else 'e'}.png"), kind)
