"""Build the 3D Juni puppet layers (base / mouth / blink per pose) from magenta-background renders.
Usage: python3 build_mascot.py src_dir out_dir outline_px
src_dir has <pose>.jpg, <pose>_mouth.jpg, <pose>_blink.jpg (renders on flat magenta).
Rebuild:  python3 shorts/mascot/build_mascot.py shorts/mascot/src shorts/mascot 12"""
import sys, os, numpy as np, cv2
from PIL import Image
SRC, OUT, outline = sys.argv[1], sys.argv[2], int(sys.argv[3])
POSES = ["wave", "point", "shock", "laugh", "think", "thumbs", "shrug", "whisper"]
os.makedirs(OUT, exist_ok=True)

def alpha(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(int)
    bg = ((hsv[..., 0] > 135) & (hsv[..., 0] < 165) & (hsv[..., 1] > 80) & (hsv[..., 2] > 70)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(bg)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgm = np.isin(lab, list(border) + [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 60])
    fg = (~bgm).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    fg = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 1500]).astype(np.uint8) * 255
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    fg = cv2.erode(fg, np.ones((5, 5), np.uint8))          # drop the magenta-tinted rim
    return cv2.GaussianBlur(fg, (3, 3), 0)

def despill(bgr, a):
    """Near the edge, magenta light shows as blue and red above green: pull blue down to green."""
    band = cv2.dilate((a < 250).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    b, g, r = [bgr[..., k].astype(int) for k in range(3)]
    spill = band & (b > g) & (r > g)
    out = bgr.copy()
    out[..., 0] = np.where(spill, g, b)
    out[..., 2] = np.where(spill, np.minimum(r, g + (r - b).clip(0) + 25), r)
    return out

def align(base, var):
    g1, g2 = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY).astype(np.float32) for x in (base, var)]
    (dx, dy), _ = cv2.phaseCorrelate(g1, g2)
    M = np.float32([[1, 0, -dx], [0, 1, -dy]])
    return cv2.warpAffine(var, M, (var.shape[1], var.shape[0]), borderMode=cv2.BORDER_REPLICATE)

def face_merge(base, var):
    var = align(base, var)
    d = cv2.absdiff(base, var).max(axis=2)
    H, W = d.shape; box = np.zeros((H, W), np.uint8); box[int(H * .10):int(H * .50), int(W * .2):int(W * .8)] = 1
    m = (d > 35).astype(np.uint8) * box
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.dilate(m, np.ones((25, 25), np.uint8)) * box
    m = cv2.GaussianBlur(m.astype(np.float32), (31, 31), 0)[..., None]
    return (var * m + base * (1 - m)).astype(np.uint8)

layers = {}
for p in POSES:
    base = cv2.imread(f"{SRC}/{p}.jpg"); a = alpha(base)
    for k, im in (("base", base), ("mouth", face_merge(base, cv2.imread(f"{SRC}/{p}_mouth.jpg"))),
                  ("blink", face_merge(base, cv2.imread(f"{SRC}/{p}_blink.jpg")))):
        layers[(p, k)] = np.dstack([despill(im, a)[..., ::-1], a])

pad = outline + 4
for p in POSES:   # crop each pose to its own box so every pose stands on the same feet line
    ys, xs = np.where(layers[(p, "base")][..., 3] > 0)
    for k in ("base", "mouth", "blink"):
        c = np.pad(layers[(p, k)][ys.min():ys.max() + 1, xs.min():xs.max() + 1], ((pad, pad), (pad, pad), (0, 0)))
        img = Image.fromarray(c, "RGBA")
        if outline:
            o = cv2.dilate((c[..., 3] > 100).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * outline + 1,) * 2)) * 255
            w = Image.fromarray(np.dstack([np.full(c.shape[:2] + (3,), 255, np.uint8), cv2.GaussianBlur(o, (3, 3), 0)]), "RGBA")
            w.alpha_composite(img); img = w
        img.resize((int(img.width * 720 / img.height), 720), Image.LANCZOS).save(f"{OUT}/{p}_{k}.png")
print("ok")
