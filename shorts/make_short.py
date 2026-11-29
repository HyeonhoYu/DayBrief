"""Render a 1080x1920 YouTube Short with Henry's pose avatar from a JSON spec.

Usage:  python3 make_short.py spec.json out.mp4
See README.md for the spec format and the pose catalog.
"""
import os, sys, math, json, random, subprocess, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
X0, X1 = 90, 950; CW = X1 - X0

# ---------------- fonts ----------------
FONT_DIRS = ["/usr/share/fonts/opentype/inter/", "/usr/share/fonts/truetype/inter/"]
def _fontfile(name):
    for d in FONT_DIRS:
        if os.path.exists(d + name): return d + name
    for fb in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]:
        if os.path.exists(fb): return fb
    raise SystemExit("no usable font found")
_fc = {}
def font(n, s):
    if (n, s) not in _fc: _fc[(n, s)] = ImageFont.truetype(_fontfile(n), s)
    return _fc[(n, s)]
BLACK = "InterDisplay-Black.otf"; BOLD = "InterDisplay-Bold.otf"; SEMI = "InterDisplay-SemiBold.otf"; MED = "InterDisplay-Medium.otf"

INK = (14, 22, 40); TEXT = (246, 243, 236); MUTED = (150, 164, 186)
COLORS = {"yellow": (255, 201, 74), "coral": (255, 104, 88), "mint": (88, 222, 176), "sky": (104, 164, 255), "lilac": (178, 140, 255)}
CARD2 = (40, 56, 86)

def cl(p): return max(0.0, min(1.0, p))
def eout(p): p = cl(p); return 1 - (1 - p) ** 3
def eback(p): p = cl(p); c = 1.9; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2
def prog(t, t0, d=0.45): return cl((t - t0) / d)

def put(im, img, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if abs(scale - 1) > 1e-3:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
    im.paste(img, (int(cx - img.width / 2), int(cy - img.height / 2)), img)

def put_tl(im, img, x, y, alpha=1.0): put(im, img, x + img.width / 2, y + img.height / 2, 1.0, alpha)

class Headline:
    def __init__(self, text, accents, color, size, y):
        fnt = font(BLACK, size); sp = fnt.getlength(" "); step = int(size * 1.08)
        acc = {a.lower().strip(".,?:!'\"") for a in accents}
        words = []; lines = [[]]; cw = 0
        for w in text.split():
            c = color if w.lower().strip(".,?:!'\"") in acc else TEXT
            wl = fnt.getlength(w)
            if lines[-1] and cw + sp + wl > CW: lines.append([]); cw = 0
            cw += (sp if lines[-1] else 0) + wl; lines[-1].append((w, c, wl))
        self.words = []
        for li, line in enumerate(lines):
            xx = X0
            for w, c, wl in line:
                img = Image.new("RGBA", (int(wl) + 8, int(size * 1.3)), (0, 0, 0, 0))
                ImageDraw.Draw(img).text((2, 0), w, font=fnt, fill=c)
                self.words.append((img, xx + img.width / 2, y + li * step + img.height / 2)); xx += wl + sp
        self.bottom = y + len(lines) * step
    def draw(self, im, t, t0, alpha=1.0):
        for k, (img, cx, cy) in enumerate(self.words):
            p = prog(t, t0 + k * 0.06, 0.4)
            if p > 0: put(im, img, cx, cy + (1 - eout(p)) * 40, 0.7 + 0.3 * eback(p), eout(p) * alpha)

def kicker(num, label, color):
    img = Image.new("RGBA", (CW, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 8, 14, 50), 7, fill=color)
    d.text((36, 4), (num + "   " if num else "") + label.upper(), font=font(BOLD, 40), fill=color)
    return img

def pill(label, color, size=40):
    fnt = font(SEMI, size)
    while fnt.getlength(label) + 70 > CW and size > 26: size -= 2; fnt = font(SEMI, size)
    w = int(fnt.getlength(label)) + 70; h = size + 46
    im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * 2, h * 2), h, fill=color)
    im = im.resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((35, 18), label, font=fnt, fill=INK)
    return im

# ---------------- background ----------------
BASE = Image.new("RGB", (W, H), INK); _g = ImageDraw.Draw(BASE)
for y in range(H):
    k = y / H; _g.line([(0, y), (W, y)], fill=(int(14 + 8 * k), int(22 + 6 * k), int(40 + 18 * k)))
for gx in range(0, W, 90): _g.line([(gx, 0), (gx, H)], fill=(24, 34, 56))
for gy in range(0, H, 90): _g.line([(0, gy), (W, gy)], fill=(24, 34, 56))
_bl = {}
def blob(c, r):
    if (c, r) not in _bl:
        s = 2 * r + 240; im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((120, 120, 120 + 2 * r, 120 + 2 * r), fill=c + (80,))
        _bl[(c, r)] = im.filter(ImageFilter.GaussianBlur(100))
    return _bl[(c, r)]
random.seed(7)
PARTS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(3, 7), random.uniform(10, 30), random.random() * 6) for _ in range(40)]
def background(T, a1, a2):
    im = BASE.copy()
    b = blob(a1, 400); im.paste(b, (int(560 + 140 * math.sin(T * .45)) - b.width // 2, int(520 + 90 * math.cos(T * .38)) - b.height // 2), b)
    b = blob(a2, 320); im.paste(b, (int(300 + 110 * math.cos(T * .4)) - b.width // 2, int(1450 + 90 * math.sin(T * .33)) - b.height // 2), b)
    d = ImageDraw.Draw(im)
    for x, y, r, sp, ph in PARTS:
        yy = (y - T * sp) % H; a = 0.5 + 0.5 * math.sin(T * 1.3 + ph)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=tuple(int(INK[k] + (TEXT[k] - INK[k]) * 0.25 * a) for k in range(3)))
    return im

def wipe(im, t, color):
    p = eout(t / 0.45)
    if p >= 1: return
    h = int(H * 0.35); y0 = int(-h + (H + h) * (1 - p))
    ImageDraw.Draw(im).rectangle((0, y0, W, y0 + h), fill=color)

# ---------------- avatar poses ----------------
POSE_FILES = {k: os.path.join(HERE, "poses", f"pose{k:02d}.png") for k in range(1, 11)}
PEYES = {  # eye boxes (x, y, w, h) in pose-image pixels; poses 1, 5 and 7 have no blink
    2: [(66.2, 99.4, 26, 15), (113.8, 99.4, 26, 15)], 3: [(90.8, 96.6, 25, 19), (138.4, 96.6, 25, 19)],
    4: [(111, 121.8, 21, 21), (155.8, 113.4, 21, 21)], 6: [(170.2, 96.6, 25, 19), (219.2, 96.6, 25, 19)],
    8: [(139, 92.4, 24, 20), (188, 95.2, 24, 20)], 9: [(80.4, 96.6, 25, 19), (126.6, 96.6, 25, 19)],
    10: [(88.8, 96.6, 25, 19), (132.2, 96.6, 25, 19)],
}
PH = 1060
_pimg = {}
def pose_img(k):
    if k not in _pimg: _pimg[k] = Image.open(POSE_FILES[k]).convert("RGBA")
    return _pimg[k]

def pose_blinked(k, bl):
    img = pose_img(k)
    if bl <= 0.08 or k not in PEYES: return img
    S = 3; img = img.copy()
    xs = [e[0] for e in PEYES[k]]; ys = [e[1] for e in PEYES[k]]
    x0, y0 = int(min(xs) - 30), int(min(ys) - 25); x1, y1 = int(max(xs) + 30), int(max(ys) + 25)
    patch = img.crop((x0, y0, x1, y1)).resize(((x1 - x0) * S, (y1 - y0) * S), Image.BICUBIC)
    d = ImageDraw.Draw(patch)
    for (ex, ey, ew, eh) in PEYES[k]:
        px = [img.getpixel((int(ex + dx), int(ey + eh * 0.85))) for dx in (-4, 0, 4)]
        col = tuple(int(sum(p[c] for p in px) / 3 * (1.0, 0.97, 0.95)[c]) for c in range(3)) + (255,)
        cx, cy = (ex - x0) * S, (ey - y0) * S; rw, rh = ew * 0.56 * S, eh * 0.6 * S
        m = Image.new("L", patch.size, 0); ImageDraw.Draw(m).ellipse((cx - rw, cy - rh, cx + rw, cy + rh), fill=255)
        cut = Image.new("L", patch.size, 0); ImageDraw.Draw(cut).rectangle((0, 0, patch.width, cy - rh + 2 * rh * bl), fill=255)
        m = Image.fromarray(np.minimum(np.array(m), np.array(cut))).filter(ImageFilter.GaussianBlur(1.2 * S))
        patch.paste(Image.new("RGBA", patch.size, col), (0, 0), m)
        if bl > 0.6:
            ly = cy - rh + 2 * rh * bl
            d.arc((cx - rw * 0.95, ly - rh * 0.9, cx + rw * 0.95, ly + S), 15, 165, fill=(62, 40, 30, 255), width=int(1.6 * S))
    patch = patch.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    img.paste(patch, (x0, y0), patch)
    return img

_scaled = {}
def scaled(k, bl):
    key = (k, round(bl, 2) if bl > 0.08 and k in PEYES else 0)
    if key not in _scaled:
        img = pose_blinked(k, bl); s = PH / 595.0
        _scaled[key] = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    return _scaled[key]

_glow = None
def stage(im):
    global _glow
    if _glow is None:
        g = Image.new("RGBA", (1000, 1000), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((150, 150, 850, 850), fill=(255, 214, 150, 70))
        _glow = g.filter(ImageFilter.GaussianBlur(110))
    im.paste(_glow, (W // 2 - 500, 980), _glow)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).ellipse((W / 2 - 300, 1852, W / 2 + 300, 1912), fill=(0, 0, 0, 110))
    L = L.filter(ImageFilter.GaussianBlur(18)); im.paste(L, (0, 0), L)

# ---------------- voice ----------------
KOKORO_DIR = os.path.expanduser("~/.cache/kokoro")
KOKORO_URLS = {"kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
               "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"}
PRON = {"pedagogy": "pˈɛdɐɡˌoʊʤi", "pedagogical": "pˌɛdɐɡˈɑʤɪkəl"}

def tts(lines, voice, speed, outdir):
    os.makedirs(KOKORO_DIR, exist_ok=True)
    for fn, url in KOKORO_URLS.items():
        p = os.path.join(KOKORO_DIR, fn)
        if not os.path.exists(p) or os.path.getsize(p) < 1000:
            subprocess.run(["curl", "-sSL", "-o", p, url], check=True)
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    durs = []
    for i, line in enumerate(lines):
        ph = k.tokenizer.phonemize(line, "en-us")
        for word, fix in PRON.items():
            if word in line.lower():
                ph = ph.replace(k.tokenizer.phonemize(word, "en-us").strip(), fix)
        a, sr = k.create(ph, voice=voice, speed=speed, lang="en-us", is_phonemes=True)
        idx = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, idx[0] - int(.03 * sr)):idx[-1] + int(.08 * sr)]
        sf.write(os.path.join(outdir, f"v{i:02d}.wav"), a, sr); durs.append(len(a) / sr)
    return durs, sr

def music(dur, path):
    sr = 44100; n = int(sr * dur); t = np.arange(n) / sr
    beat = 60 / 92; bar = beat * 4
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[57, 60, 64], [53, 57, 60], [48, 55, 60, 64], [55, 59, 62]]
    out = np.zeros(n)
    for i in range(int(dur / bar) + 1):
        s = int(i * bar * sr); e = min(n, int((i + 1) * bar * sr) + int(0.6 * sr))
        if s >= n: break
        tt = np.arange(e - s) / sr; L = bar + 0.6
        env = np.minimum(1, tt / 0.8) * np.minimum(1, (L - tt) / 0.6).clip(0)
        for m in chords[i % 4]:
            for hh, a in [(1, 1), (2, .25), (3, .08)]:
                out[s:e] += 0.05 * a * env * np.sin(2 * np.pi * f(m) * hh * tt + np.sin(2 * np.pi * 0.3 * tt) * 0.4)
        out[s:e] += 0.10 * env * np.sin(2 * np.pi * f(chords[i % 4][0] - 12) * tt)
    k = 0; step = beat / 2
    while k * step < dur:
        s = int(k * step * sr); ch = chords[int(k * step / bar) % 4]
        m = ch[[0, 1, 2, 1, len(ch) - 1, 1, 2, 1][k % 8]] + 12
        e = min(n, s + int(0.5 * sr)); tt = np.arange(e - s) / sr
        out[s:e] += 0.06 * np.exp(-tt * 7) * (np.sin(2 * np.pi * f(m) * tt) + 0.3 * np.sin(2 * np.pi * 2 * f(m) * tt)); k += 1
    k = 0
    while k * beat * 2 < dur:
        s = int(k * beat * 2 * sr); e = min(n, s + int(0.25 * sr)); tt = np.arange(e - s) / sr
        out[s:e] += 0.18 * np.exp(-tt * 18) * np.sin(2 * np.pi * (50 + 60 * np.exp(-tt * 30)) * tt); k += 1
    fade = np.ones(n); fi = int(sr); fo = int(2.5 * sr)
    fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
    out = out * fade; out = out / np.max(np.abs(out)) * 0.5
    import soundfile as sf
    sf.write(path, np.column_stack([out, out]), sr)

# ---------------- main ----------------
def main(spec_path, out_path):
    spec = json.load(open(spec_path))
    scenes = spec["scenes"]; assert 3 <= len(scenes) <= 7, "use 3 to 7 scenes"
    work = os.path.splitext(out_path)[0] + "_work"; os.makedirs(work, exist_ok=True)
    lines = [s["line"] for s in scenes]
    speed = float(spec.get("speed", 1.1)); voice = spec.get("voice", "am_michael")
    LEAD, TAIL = 0.25, 0.45
    while True:
        ND, SR = tts(lines, voice, speed, work)
        total = sum(LEAD + d + TAIL for d in ND) + 0.9
        if total <= 59.0 or speed >= 1.25: break
        speed = round(speed + 0.05, 2)
    if total > 59.5: print(f"WARNING: video is {total:.1f}s; shorten the lines")
    n = len(scenes)
    DURS = [LEAD + ND[i] + TAIL + (0.9 if i == n - 1 else 0) for i in range(n)]
    OFFS = []; o = 0
    for d in DURS: OFFS.append(o); o += d
    TOTAL = o

    def at(i, word):
        s = lines[i].lower(); p = s.find(word.lower())
        if p < 0: return LEAD + ND[i] * 0.3
        return max(0, LEAD + ND[i] * p / len(s) - 0.15)

    # scene graphics
    TOPY = 300
    G = []
    for i, s in enumerate(scenes):
        col = COLORS.get(s.get("color", "yellow"), COLORS["yellow"])
        hsize = s.get("headline_size", 92 if len(s["headline"]) < 40 else 84)
        hd = Headline(s["headline"], s.get("accent", []), col, hsize, TOPY + 80)
        psize = 34 if len(s.get("pills", [])) > 3 else 40
        pills = [(pill(p["text"], COLORS.get(p.get("color", ""), col), psize), p.get("cue", "")) for p in s.get("pills", [])]
        G.append((col, kicker(f"0{i+1}", s.get("kicker", ""), col), hd, pills))

    # pose schedule
    sched = []
    for i, s in enumerate(scenes):
        sched.append((OFFS[i], int(s.get("pose", 3))))
        for ch in s.get("pose_changes", []):
            sched.append((OFFS[i] + max(0.1, at(i, ch["cue"]) - 0.1), int(ch["pose"])))
    sched.sort()

    # captions
    cf = font(BLACK, 62)
    caps = []
    for i, line in enumerate(lines):
        words = line.split(); chunks = []; cur = []
        for x in words:
            if cur and cf.getlength(" ".join(cur + [x])) > 820: chunks.append(" ".join(cur)); cur = []
            cur.append(x)
            if x.endswith((".", "?", ",", ":", "!")) and len(cur) >= 2: chunks.append(" ".join(cur)); cur = []
        if cur: chunks.append(" ".join(cur))
        pos = 0
        for c in chunks:
            p = line.find(c, pos); pos = p + len(c)
            caps.append((OFFS[i] + LEAD + ND[i] * p / len(line), OFFS[i] + LEAD + ND[i] * pos / len(line), c))
    _ci = {}
    def cap_img(s):
        if s not in _ci:
            tw = int(cf.getlength(s)); im = Image.new("RGBA", (tw + 60, 110), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((30, 18), s, font=cf, fill=TEXT, stroke_width=9, stroke_fill=(10, 14, 26)); _ci[s] = im
        return _ci[s]

    random.seed(3); BL = []; tt = 1.2
    while tt < TOTAL: BL.append(tt); tt += random.uniform(2.4, 4.8)
    series = spec.get("series", "AI IN THE CLASSROOM").upper()
    credit = spec.get("credit", "")
    credit_img = None
    if credit:
        cfn = font(MED, 32); credit_img = Image.new("RGBA", (int(cfn.getlength(credit)) + 10, 50), (0, 0, 0, 0))
        ImageDraw.Draw(credit_img).text((0, 6), credit, font=cfn, fill=MUTED)

    def frame(fi):
        T = fi / FPS
        i = max(k for k in range(n) if OFFS[k] <= T + 1e-6); t = T - OFFS[i]; dur = DURS[i]
        col, kik, hd, pills = G[i]
        im = background(T, col, COLORS["sky"] if col != COLORS["sky"] else COLORS["mint"])
        # avatar
        cur = [k for t0, k in sched if t0 <= T + 1e-6]; k = cur[-1]
        t0 = [tq for tq, kk in sched if tq <= T + 1e-6][-1]; prev = cur[-2] if len(cur) > 1 else None
        if prev == k: prev = None
        bl = 0
        for b in BL:
            if 0 <= T - b < 0.2: bl = math.sin(math.pi * (T - b) / 0.2)
        stage(im)
        p = eout(prog(T, t0, 0.35)); breathe = 1 + 0.006 * math.sin(T * 1.7); sway = 6 * math.sin(T * 0.9)
        def draw(kk, alpha, sc):
            img = scaled(kk, bl); w, h = int(img.width * sc), int(img.height * sc * breathe)
            if (w, h) != img.size: img = img.resize((w, h), Image.BICUBIC)
            if alpha < 0.999: img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
            im.paste(img, (int(W / 2 - w / 2 + sway), int(1882 - h)), img)
        if prev is not None and p < 1: draw(prev, 1 - p, 1.0 - 0.04 * p)
        draw(k, p if prev is not None else eout(prog(T, 0, 0.4)), 0.9 + 0.1 * eback(prog(T, t0, 0.45)))
        # chrome
        d = ImageDraw.Draw(im)
        d.text((X0, 150), series, font=font(BOLD, 34), fill=MUTED)
        gap = 12; sw = (CW - gap * (n - 1)) / n
        for q in range(n):
            x = X0 + q * (sw + gap); d.rounded_rectangle((x, 216, x + sw, 226), 5, fill=(45, 60, 88))
            fl = 1 if q < i else (cl(t / dur) if q == i else 0)
            if fl > 0: d.rounded_rectangle((x, 216, x + max(10, sw * fl), 226), 5, fill=COLORS["yellow"])
        ex = 1 - eout((t - (dur - 0.3)) / 0.3) if t > dur - 0.3 else 1
        put_tl(im, kik, X0, TOPY, eout(prog(t, 0.05)) * ex)
        hd.draw(im, t, 0.15, alpha=ex)
        x = X0; row_y = hd.bottom + 26
        for img, cue in pills:
            pp = prog(t, at(i, cue) if cue else 0.8, 0.4)
            if x + img.width > X1: x = X0; row_y += img.height + 12
            if pp > 0: put(im, img, x + img.width / 2, row_y + img.height / 2, 0.6 + 0.4 * eback(pp), eout(pp) * ex)
            x += img.width + 14
        for c0, c1, c in caps:
            if c0 <= T < c1 + 0.05:
                ci = cap_img(c); pc = eout(prog(T, c0, 0.15)); put(im, ci, W / 2 - 20, 1560, 0.85 + 0.15 * pc, pc); break
        if credit_img is not None and i == n - 1:
            put_tl(im, credit_img, X0, 1780, eout(prog(t, 0.5)))
        if t < 0.45 and i > 0: wipe(im, t, col)
        return im

    nfr = int(round(TOTAL * FPS))
    vid = os.path.join(work, "video.mp4"); tmp = vid + ".tmp.mp4"
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for fi in range(nfr):
        pr.stdin.write(frame(fi).convert("RGB").tobytes())
        if fi % 300 == 0: print(f"frame {fi}/{nfr}", flush=True)
    pr.stdin.close()
    if pr.wait() != 0: raise SystemExit("ffmpeg video encode failed")
    os.replace(tmp, vid)

    mus = os.path.join(work, "music.wav"); music(TOTAL + 0.1, mus)
    inp = []; flt = []
    for i in range(n):
        inp += ["-i", os.path.join(work, f"v{i:02d}.wav")]; ms = int((OFFS[i] + LEAD) * 1000)
        flt.append(f"[{i+1}:a]aresample=44100,pan=stereo|c0=c0|c1=c0,adelay={ms}|{ms}[n{i}]")
    flt.append("".join(f"[n{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0,volume=1.6,apad=whole_dur={TOTAL:.2f}[voice]")
    flt += ["[voice]asplit[v1][v2]", f"[{n+1}:a]volume=0.35[mus]",
            "[mus][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[duck]",
            "[duck][v2]amix=inputs=2:normalize=0,alimiter=limit=0.9[a]"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid] + inp + ["-i", mus, "-filter_complex", ";".join(flt),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{TOTAL:.2f}", out_path], check=True)
    print(json.dumps({"out": out_path, "seconds": round(TOTAL, 1), "speed": speed, "bytes": os.path.getsize(out_path)}))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
