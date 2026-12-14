import sys, os, json, numpy as np, cv2
from PIL import Image
S = sys.argv[1]; J = S + "/j3d"; OUT = sys.argv[2]; outline = int(sys.argv[3])
os.makedirs(OUT, exist_ok=True)
def load(i): return cv2.imread(f"{J}/i{i:02d}.png")
def alpha(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV).astype(int)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    bg = ((h > 135) & (h < 165) & (s > 90) & (v > 80)).astype(np.uint8)
    # keep only background connected to the border
    n, lab = cv2.connectedComponents(bg)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    _, _, stb, _ = cv2.connectedComponentsWithStats(bg); bgm = np.isin(lab, list(border) + [i for i in range(1, n) if stb[i, cv2.CC_STAT_AREA] > 60])
    fg = (~bgm).astype(np.uint8) * 255
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg)
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 1500]; fg = np.isin(lab, keep).astype(np.uint8) * 255
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    fg = cv2.erode(fg, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(fg, (3, 3), 0)
def despill(bgr, a):
    b, g, r = [bgr[..., k].astype(int) for k in range(3)]
    edge = (a > 0) & (a < 255) | (cv2.dilate((a < 128).astype(np.uint8), np.ones((5, 5))) > 0)
    lim = g + 10
    bgr = bgr.copy()
    bgr[..., 0] = np.where(edge, np.minimum(b, lim), b); bgr[..., 2] = np.where(edge, np.minimum(r, np.maximum(lim, r * 0 + g + 40)), r)
    return bgr
def face_merge(base, var):
    d = cv2.absdiff(base, var).max(axis=2)
    m = (d > 35).astype(np.uint8)
    H, W = m.shape; box = np.zeros_like(m); box[int(H*.12):int(H*.45), int(W*.2):int(W*.8)] = 1
    m = cv2.morphologyEx(m * box, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.dilate(m, np.ones((25, 25), np.uint8)) * box
    m = cv2.GaussianBlur(m.astype(np.float32), (31, 31), 0)[..., None]
    return (var * m + base * (1 - m)).astype(np.uint8)
sets = {"point": (0, 3, 4), "shock": (1, 5, 6), "laugh": (8, 2, 8)}
out = {}
for pose, (b, mo, bl) in sets.items():
    base = load(b)
    a = alpha(base)
    frames = {"base": base, "mouth": face_merge(base, load(mo)), "blink": face_merge(base, load(bl))}
    for k, im in frames.items():
        im = despill(im, a)
        rgba = np.dstack([im[..., ::-1], a])
        out[(pose, k)] = rgba
# crop all to a shared box, add outline, scale to 720 high
ys, xs = np.where(np.max([out[k][..., 3] for k in out], axis=0) > 0)
pad = outline + 4
for (pose, k), rgba in out.items():
    c = rgba[ys.min():ys.max()+1, xs.min():xs.max()+1]
    c = np.pad(c, ((pad, pad), (pad, pad), (0, 0)))
    if outline:
        a = c[..., 3]
        o = cv2.dilate((a > 100).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*outline+1, 2*outline+1))) * 255
        o = cv2.GaussianBlur(o, (3, 3), 0)
        wht = np.dstack([np.full(a.shape + (3,), 255, np.uint8), o])
        img = Image.fromarray(wht, "RGBA"); img.alpha_composite(Image.fromarray(c, "RGBA"))
    else:
        img = Image.fromarray(c, "RGBA")
    img = img.resize((int(img.width * 720 / img.height), 720), Image.LANCZOS)
    img.save(f"{OUT}/{pose}_{k}.png")
fill = {"wave": "point", "think": "point", "thumbs": "point", "whisper": "point", "shrug": "shock"}
for p, src in fill.items():
    for k in ("base", "mouth", "blink"):
        Image.open(f"{OUT}/{src}_{k}.png").save(f"{OUT}/{p}_{k}.png")
json.dump({"name": "juni3d", "height": 600, "feet": 1735, "caption_y": 1035}, open(f"{OUT}/mascot.json", "w"))
print("ok")
