"""Render a YouTube video with Henry's pose avatar from a JSON spec.

"format": "portrait" (default) makes a 1080x1920 Short; "landscape" makes a 1920x1080 video
and also writes a 1280x720 thumbnail next to the output (out_thumb.jpg).

Usage:  python3 make_short.py spec.json out.mp4
See README.md for the spec format and the pose catalog.
"""
import os, sys, math, json, random, subprocess, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
X0, X1 = 90, 950; CW = X1 - X0
LAYOUTS = {
    "portrait": dict(W=1080, H=1920, X0=90, X1=950, TOPY=300, SERIES_Y=150, BAR_Y=216, AV_CX=540, AV_FEET=1882, PH=1060,
                     # captions and credit stay out of the YouTube Shorts UI: the channel name, title and
                     # Share bar cover roughly y > 1500 and the Like/Save buttons cover x > 890 below y 1000
                     GLOW=(40, 980), SHADOW_W=300, CAP_X=490, CAP_Y=1320, CAP_W=740, CREDIT=(90, 244),
                     BLOB1=(560, 520), BLOB2=(300, 1450), HSIZE=(92, 84)),
    "landscape": dict(W=1920, H=1080, X0=110, X1=1140, TOPY=210, SERIES_Y=60, BAR_Y=118, AV_CX=1500, AV_FEET=1060, PH=900,
                      GLOW=(1000, 260), SHADOW_W=260, CAP_X=625, CAP_Y=940, CAP_W=1000, CREDIT=(110, 1030),
                      BLOB1=(1450, 380), BLOB2=(420, 820), HSIZE=(104, 92)),
}
L = LAYOUTS["portrait"]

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
# theme-dependent colours (see use_theme); defaults are the original dark look
BG_TOP = (14, 22, 40); BG_BOT = (22, 28, 58); GRID = (24, 34, 56); BAR_BG = (45, 60, 88)
PILL_TEXT = INK; STROKE = (10, 14, 26); PART_MIX = 0.25; GLOW_RGBA = (255, 214, 150, 70); BLOB_A = 80
THEMES = {
    "dark": dict(TEXT=(246, 243, 236), MUTED=(150, 164, 186), BG_TOP=(14, 22, 40), BG_BOT=(22, 28, 58), GRID=(24, 34, 56),
                 BAR_BG=(45, 60, 88), PILL_TEXT=(14, 22, 40), STROKE=(10, 14, 26), PART_MIX=0.25,
                 GLOW_RGBA=(255, 214, 150, 70), BLOB_A=80,
                 COLORS={"yellow": (255, 201, 74), "coral": (255, 104, 88), "mint": (88, 222, 176), "sky": (104, 164, 255), "lilac": (178, 140, 255)}),
    # light: soft off-white page, navy text, deeper accents that read on a light background
    "light": dict(TEXT=(24, 32, 56), MUTED=(108, 116, 134), BG_TOP=(250, 248, 243), BG_BOT=(240, 237, 230), GRID=(234, 230, 222),
                  BAR_BG=(224, 220, 212), PILL_TEXT=(255, 255, 255), STROKE=(255, 255, 255), PART_MIX=0.10,
                  GLOW_RGBA=(255, 226, 180, 90), BLOB_A=55,
                  COLORS={"yellow": (196, 128, 0), "coral": (222, 72, 56), "mint": (16, 146, 106), "sky": (38, 106, 214), "lilac": (122, 80, 210)}),
}
def use_theme(name):
    global TEXT, MUTED, BG_TOP, BG_BOT, GRID, BAR_BG, PILL_TEXT, STROKE, PART_MIX, GLOW_RGBA, BLOB_A
    th = THEMES.get(name, THEMES["dark"])
    TEXT, MUTED, BG_TOP, BG_BOT, GRID = th["TEXT"], th["MUTED"], th["BG_TOP"], th["BG_BOT"], th["GRID"]
    BAR_BG, PILL_TEXT, STROKE, PART_MIX = th["BAR_BG"], th["PILL_TEXT"], th["STROKE"], th["PART_MIX"]
    GLOW_RGBA, BLOB_A = th["GLOW_RGBA"], th["BLOB_A"]
    COLORS.clear(); COLORS.update(th["COLORS"]); _bl.clear()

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
    ImageDraw.Draw(im).text((35, 18), label, font=fnt, fill=PILL_TEXT)
    return im

# ---------------- background ----------------
BASE = None; PARTS = []
def use_layout(fmt):
    global L, W, H, X0, X1, CW, PH, BASE, PARTS, _glow
    L = LAYOUTS[fmt]; W, H, X0, X1, PH = L["W"], L["H"], L["X0"], L["X1"], L["PH"]; CW = X1 - X0
    BASE = Image.new("RGB", (W, H), BG_TOP); g = ImageDraw.Draw(BASE)
    for y in range(H):
        k = y / H; g.line([(0, y), (W, y)], fill=tuple(int(BG_TOP[c] + (BG_BOT[c] - BG_TOP[c]) * k) for c in range(3)))
    for gx in range(0, W, 90): g.line([(gx, 0), (gx, H)], fill=GRID)
    for gy in range(0, H, 90): g.line([(0, gy), (W, gy)], fill=GRID)
    rnd = random.Random(7)
    PARTS = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(3, 7), rnd.uniform(10, 30), rnd.random() * 6) for _ in range(40)]
    _glow = None; _scaled.clear()
_bl = {}
def blob(c, r):
    if (c, r) not in _bl:
        s = 2 * r + 240; im = Image.new("RGBA", (s, s), c + (0,))   # transparent pixels keep the blob colour so the blur never greys the edge
        ImageDraw.Draw(im).ellipse((120, 120, 120 + 2 * r, 120 + 2 * r), fill=c + (BLOB_A,))
        _bl[(c, r)] = im.filter(ImageFilter.GaussianBlur(100))
    return _bl[(c, r)]
def background(T, a1, a2):
    im = BASE.copy()
    (bx1, by1), (bx2, by2) = L["BLOB1"], L["BLOB2"]
    b = blob(a1, 400); im.paste(b, (int(bx1 + 140 * math.sin(T * .45)) - b.width // 2, int(by1 + 90 * math.cos(T * .38)) - b.height // 2), b)
    b = blob(a2, 320); im.paste(b, (int(bx2 + 110 * math.cos(T * .4)) - b.width // 2, int(by2 + 90 * math.sin(T * .33)) - b.height // 2), b)
    d = ImageDraw.Draw(im)
    for x, y, r, sp, ph in PARTS:
        yy = (y - T * sp) % H; a = 0.5 + 0.5 * math.sin(T * 1.3 + ph)
        d.ellipse((x - r, yy - r, x + r, yy + r), fill=tuple(int(BG_TOP[k] + (TEXT[k] - BG_TOP[k]) * PART_MIX * a) for k in range(3)))
    return im

def wipe(im, t, color):
    p = eout(t / 0.45)
    if p >= 1: return
    h = int(H * 0.35); y0 = int(-h + (H + h) * (1 - p))
    ImageDraw.Draw(im).rectangle((0, y0, W, y0 + h), fill=color)

# ---------------- avatar poses ----------------
import glob as _glob
POSE_FILES = {int(os.path.basename(p)[4:6]): p for p in _glob.glob(os.path.join(HERE, "poses", "pose??.png"))}
# eye boxes (x, y, w, h) in pose-image pixels; poses without an entry do not blink
PEYES = {int(k): v for k, v in json.load(open(os.path.join(HERE, "poses", "eyes.json"))).items()}
PH = 1060
_scaled = {}
_pimg = {}
def pose_img(k):
    if k not in POSE_FILES:
        print(f"WARNING: pose {k} does not exist, using pose 11"); k = 11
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
        g = Image.new("RGBA", (1000, 1000), GLOW_RGBA[:3] + (0,)); ImageDraw.Draw(g).ellipse((150, 150, 850, 850), fill=GLOW_RGBA)
        _glow = g.filter(ImageFilter.GaussianBlur(110))
    im.paste(_glow, L["GLOW"], _glow)
    cx, fy, sw = L["AV_CX"], L["AV_FEET"], L["SHADOW_W"]
    sh = Image.new("RGBA", (2 * sw + 80, 140), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((40, 40, 2 * sw + 40, 100), fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(18)); im.paste(sh, (int(cx - sw - 40), int(fy - 70)), sh)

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

GEMINI_TTS_MODEL = "gemini-3.8-flash-tts"
HENRY_VOICE = "voice_hpqiwu7uw0z1"

def decode_audio(data, mime):
    """Gemini sends either raw 16-bit PCM (audio/L16;rate=...) or a whole WAV file. Reading a WAV
    header as samples makes a loud click, so files are parsed properly."""
    import io
    import soundfile as sf
    if data[:4] == b"RIFF" or "wav" in mime.lower():
        a, sr = sf.read(io.BytesIO(data), dtype="float32")
        return (a.mean(axis=1) if a.ndim > 1 else a), sr
    sr = 24000
    for p in mime.split(";"):
        if p.strip().lower().startswith("rate="): sr = int(p.split("=", 1)[1])
    order = ">i2" if "endian=big" in mime.lower() else "<i2"
    return np.frombuffer(data[: len(data) // 2 * 2], dtype=order).astype(np.float32) / 32768, sr

def tts_gemini(lines, voice, outdir, model=None, style=None):
    """Henry's own cloned voice through the Gemini API (REST, no SDK needed).
    The key comes from a cloud-environment network secret that the agent proxy attaches to requests
    for generativelanguage.googleapis.com, or from GEMINI_API_KEY if that is set.
    Raises on any failure so the caller can fall back to Kokoro."""
    import base64, time
    import soundfile as sf
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model or GEMINI_TTS_MODEL}:generateContent"
    headers = {"Content-Type": "application/json"}
    if os.environ.get("GEMINI_API_KEY"): headers["x-goog-api-key"] = os.environ["GEMINI_API_KEY"]
    durs, sr = [], 24000
    for i, line in enumerate(lines):
        v = voice[i] if isinstance(voice, list) else voice
        # Henry's cloned voice ids start with "voice_"; anything else is a Gemini preset name (Zephyr, Leda...)
        vc = {"voice": v} if str(v).startswith("voice_") else {"prebuiltVoiceConfig": {"voiceName": v}}
        # say the transcript once: without this line the preset voices sometimes read it twice
        # or read the style notes aloud (align_tts.py on GitHub Actions still checks every line)
        text = ("Read the transcript aloud exactly once, word for word. Do not read the style notes or the headings.\n\n"
                + ("## Style:\n" + style + "\n\n" if style else "") + "## Transcript:\n" + line)
        body = json.dumps({"contents": [{"role": "user", "parts": [{"text": text}]}],
                           "generationConfig": {"temperature": 1, "responseModalities": ["AUDIO"],
                                                "speechConfig": {"voiceConfig": vc}}}).encode()
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, data=body, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=120) as r: res = json.load(r)
                part = next(p["inlineData"] for p in res["candidates"][0]["content"]["parts"] if "inlineData" in p)
                break
            except Exception as e:
                detail = e.read().decode()[:300] if hasattr(e, "read") else ""
                if attempt == 2: raise RuntimeError(f"scene {i + 1}: {e} {detail}")
                print(f"gemini retry {i}: {e} {detail}", file=sys.stderr); time.sleep(3 * (attempt + 1))
        pcm = base64.b64decode(part["data"]); mime = part.get("mimeType", "")
        if os.environ.get("TTS_KEEP_RAW"):
            open(os.path.join(outdir, f"raw{i:02d}.bin"), "wb").write(pcm)
            open(os.path.join(outdir, f"raw{i:02d}.mime"), "w").write(mime)
        a, sr = decode_audio(pcm, mime)
        idx = np.where(np.abs(a) > 0.01)[0]
        if len(idx) == 0: raise RuntimeError(f"silent audio for scene {i + 1}")
        a = a[max(0, idx[0] - int(.03 * sr)):idx[-1] + int(.08 * sr)].copy()
        f = min(int(.012 * sr), len(a) // 4); ramp = np.linspace(0, 1, f)
        a[:f] *= ramp; a[-f:] *= ramp[::-1]   # soft edges so a cut never clicks
        sf.write(os.path.join(outdir, f"v{i:02d}.wav"), a, sr); durs.append(len(a) / sr)
    return durs, sr

def tts_gemini_github(lines, voice, outdir, model=None, wait=600, style=None):
    """Ask the GitHub Actions workflow (.github/workflows/gemini-voice.yml) to make the Gemini audio,
    for sessions that cannot reach the Gemini API. Pushes the narration to a new tts/* branch, waits
    for the workflow to push audio/ back, and copies the wav files into outdir."""
    import tempfile, time, secrets, shutil
    import soundfile as sf
    git = lambda *a, cwd=None: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()
    origin = git("-C", HERE, "remote", "get-url", "origin")
    branch = f"tts/{time.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(3)}"
    d = tempfile.mkdtemp(prefix="tts_req_")
    git("init", "-q", "-b", "req", cwd=d)
    json.dump({"lines": lines, "voice": voice, "model": model or GEMINI_TTS_MODEL, "style": style}, open(os.path.join(d, "request.json"), "w"))
    # a push only starts a workflow that is in the pushed commit, so the request carries it too
    wf = os.path.join(".github", "workflows", "gemini-voice.yml")
    os.makedirs(os.path.join(d, ".github", "workflows"))
    shutil.copy(os.path.join(git("-C", HERE, "rev-parse", "--show-toplevel"), wf), os.path.join(d, wf))
    git("add", "request.json", wf, cwd=d)
    git("-c", "user.name=DayBrief Bot", "-c", "user.email=bot@daybrief", "commit", "-q", "-m", "Gemini voice request", cwd=d)
    sent = git("rev-parse", "HEAD", cwd=d)
    git("push", "-q", origin, f"HEAD:refs/heads/{branch}", cwd=d)
    print(f"gemini: requested audio on GitHub branch {branch}", file=sys.stderr)
    t0 = time.time()
    while time.time() - t0 < wait:
        time.sleep(15)
        try: head = git("ls-remote", origin, f"refs/heads/{branch}").split()
        except subprocess.CalledProcessError: continue
        if head and head[0] != sent:
            git("fetch", "-q", "--depth", "1", origin, f"refs/heads/{branch}", cwd=d)
            git("checkout", "-q", "FETCH_HEAD", cwd=d)
            st = json.load(open(os.path.join(d, "audio", "status.json")))
            if not st.get("ok"): raise RuntimeError("GitHub workflow: " + st.get("error", "unknown error"))
            durs, sr = [], 24000
            for i in range(len(lines)):
                p = os.path.join(outdir, f"v{i:02d}.wav"); shutil.copy(os.path.join(d, "audio", f"v{i:02d}.wav"), p)
                info = sf.info(p); durs.append(info.frames / info.samplerate); sr = info.samplerate
            wj = os.path.join(d, "audio", "words.json")  # real word times from align_tts.py, if it ran
            if os.path.exists(wj): shutil.copy(wj, os.path.join(outdir, "words.json"))
            if st.get("fixed"): print(f"gemini: lines {st['fixed']} had a repeated phrase and were fixed", file=sys.stderr)
            return durs, sr
    raise RuntimeError(f"GitHub workflow gave no audio within {wait // 60} minutes (branch {branch})")

def tts_gemini_any(lines, voice, outdir, model=None, style=None):
    """Gemini voice: the API directly if this machine can reach it, otherwise through GitHub Actions.
    voice: Henry's "voice_..." id, a Gemini preset name such as "Zephyr", or a list with one per line.
    style: optional speaking direction, for example "Excited, fast, like a fun YouTube host"."""
    try:
        return tts_gemini(lines, voice, outdir, model, style)
    except Exception as e:
        print(f"gemini direct failed ({str(e)[:120]}); trying GitHub Actions", file=sys.stderr)
        return tts_gemini_github(lines, voice, outdir, model, style=style)

def tempo(outdir, n, factor):
    """Speed the recorded scene audio up by `factor` without changing pitch."""
    import soundfile as sf
    durs = []
    for i in range(n):
        p = os.path.join(outdir, f"v{i:02d}.wav"); q = p + ".tmp.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-filter:a", f"atempo={factor:.3f}", q], check=True)
        os.replace(q, p); info = sf.info(p); durs.append(info.frames / info.samplerate)
    return durs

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
    use_theme(spec.get("theme", "light"))
    fmt = spec.get("format", "portrait"); use_layout(fmt); land = fmt == "landscape"
    scenes = spec["scenes"]
    assert (3 <= len(scenes) <= 40) if land else (3 <= len(scenes) <= 7), "portrait: 3 to 7 scenes; landscape: 3 to 40"
    work = os.path.splitext(out_path)[0] + "_work"; os.makedirs(work, exist_ok=True)
    lines = [s["line"] for s in scenes]
    speed = float(spec.get("speed", 1.1))
    # Henry's own Gemini voice is the default; "tts": "kokoro" uses the standard voice only.
    sv = spec.get("voice", "")
    use_gemini = spec.get("tts", "gemini") == "gemini"
    voice = sv if sv.startswith("voice_") else HENRY_VOICE
    fallback = spec.get("fallback_voice") or (sv if sv and not sv.startswith("voice_") else "am_michael")
    if not use_gemini: voice = sv if sv and not sv.startswith("voice_") else fallback
    LEAD, TAIL = 0.25, 0.45
    voice_used = None
    if use_gemini:
        try:
            ND, SR = tts_gemini_any(lines, voice, work, spec.get("tts_model"), spec.get("tts_style"))
            pad = len(ND) * (LEAD + TAIL) + 0.9; speed = 1.0
            if not land and sum(ND) + pad > 59.0:
                speed = round(min(1.25, sum(ND) / (59.0 - pad)) + 0.005, 3)
                ND = tempo(work, len(ND), speed)
            total = sum(ND) + pad; voice_used = "gemini:" + voice
        except Exception as e:
            print(f"WARNING: Gemini voice failed ({e}); using Kokoro {fallback}", file=sys.stderr)
            voice = fallback; speed = float(spec.get("speed", 1.1))
    while voice_used is None:
        ND, SR = tts(lines, voice, speed, work)
        total = sum(LEAD + d + TAIL for d in ND) + 0.9
        if land or total <= 59.0 or speed >= 1.25: voice_used = "kokoro:" + voice; break
        speed = round(speed + 0.05, 2)
    if not land and total > 59.5: print(f"WARNING: video is {total:.1f}s; shorten the lines")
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
    TOPY = L["TOPY"]
    G = []
    for i, s in enumerate(scenes):
        col = COLORS.get(s.get("color", "yellow"), COLORS["yellow"])
        hsize = s.get("headline_size", L["HSIZE"][0] if len(s["headline"]) < 40 else L["HSIZE"][1])
        hd = Headline(s["headline"], s.get("accent", []), col, hsize, TOPY + 80)
        psize = 34 if len(s.get("pills", [])) > 3 else 40
        pills = [(pill(p["text"], COLORS.get(p.get("color", ""), col), psize), p.get("cue", "")) for p in s.get("pills", [])]
        num = s.get("number", f"0{i+1}" if not land else "")
        cr = s.get("credit", "")
        crimg = None
        if cr:
            cfn = font(MED, 30); crimg = Image.new("RGBA", (int(cfn.getlength(cr)) + 10, 46), (0, 0, 0, 0))
            ImageDraw.Draw(crimg).text((0, 6), cr, font=cfn, fill=MUTED)
        G.append((col, kicker(num, s.get("kicker", ""), col), hd, pills, crimg))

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
            if cur and cf.getlength(" ".join(cur + [x])) > L["CAP_W"]: chunks.append(" ".join(cur)); cur = []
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
            ImageDraw.Draw(im).text((30, 18), s, font=cf, fill=TEXT, stroke_width=9, stroke_fill=STROKE); _ci[s] = im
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
        col, kik, hd, pills, crimg = G[i]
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
            im.paste(img, (int(L["AV_CX"] - w / 2 + sway), int(L["AV_FEET"] - h)), img)
        if prev is not None and p < 1: draw(prev, 1 - p, 1.0 - 0.04 * p)
        draw(k, p if prev is not None else eout(prog(T, 0, 0.4)), 0.9 + 0.1 * eback(prog(T, t0, 0.45)))
        # chrome
        d = ImageDraw.Draw(im)
        d.text((X0, L["SERIES_Y"]), series, font=font(BOLD, 34), fill=MUTED)
        by = L["BAR_Y"]
        if land:
            d.rounded_rectangle((X0, by, X1, by + 10), 5, fill=BAR_BG)
            d.rounded_rectangle((X0, by, X0 + max(10, CW * cl(T / TOTAL)), by + 10), 5, fill=COLORS["yellow"])
        else:
            gap = 12; sw = (CW - gap * (n - 1)) / n
            for q in range(n):
                x = X0 + q * (sw + gap); d.rounded_rectangle((x, by, x + sw, by + 10), 5, fill=BAR_BG)
                fl = 1 if q < i else (cl(t / dur) if q == i else 0)
                if fl > 0: d.rounded_rectangle((x, by, x + max(10, sw * fl), by + 10), 5, fill=COLORS["yellow"])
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
                ci = cap_img(c); pc = eout(prog(T, c0, 0.15)); put(im, ci, L["CAP_X"], L["CAP_Y"], 0.85 + 0.15 * pc, pc); break
        if crimg is not None:
            put_tl(im, crimg, L["CREDIT"][0], L["CREDIT"][1] - (40 if land else 0), eout(prog(t, 0.5)) * ex)
        elif credit_img is not None and i == n - 1:
            put_tl(im, credit_img, L["CREDIT"][0], L["CREDIT"][1] - (40 if land else 0), eout(prog(t, 0.5)))
        if t < 0.45 and i > 0: wipe(im, t, col)
        return im

    nfr = int(round(TOTAL * FPS))
    vid = os.path.join(work, "video.mp4"); tmp = vid + ".tmp.mp4"
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-crf", "23" if land else "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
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
    if land and spec.get("thumbnail"):
        th = spec["thumbnail"]; tim = background(3.0, COLORS.get(th.get("color", "yellow")), COLORS["sky"])
        stage(tim)
        img = scaled(int(th.get("pose", 41)), 0); sc = 1.12; img = img.resize((int(img.width * sc), int(img.height * sc)), Image.LANCZOS)
        tim.paste(img, (int(L["AV_CX"] - img.width / 2), int(L["AV_FEET"] + 40 - img.height)), img)
        tcol = COLORS.get(th.get("color", "yellow")); acc = {a.lower() for a in th.get("accent", [])}
        f = font(BLACK, 150); lines = []; cur = ""
        for w in th["title"].split():
            tt = (cur + " " + w).strip()
            if f.getlength(tt) <= 1050: cur = tt
            else: lines.append(cur); cur = w
        lines.append(cur)
        dd = ImageDraw.Draw(tim); y = 540 - len(lines) * 160 // 2
        for ln in lines:
            x = 110
            for w in ln.split():
                c = tcol if w.lower().strip(".,?!:") in acc else TEXT
                dd.text((x, y), w, font=f, fill=c, stroke_width=6, stroke_fill=STROKE); x += f.getlength(w + " ")
            y += 160
        if th.get("label"):
            lf = font(BLACK, 54); lw = lf.getlength(th["label"]) + 60
            dd.rounded_rectangle((110, y + 20, 110 + lw, y + 110), 45, fill=tcol); dd.text((140, y + 32), th["label"], font=lf, fill=PILL_TEXT)
        tim.convert("RGB").resize((1280, 720), Image.LANCZOS).save(os.path.splitext(out_path)[0] + "_thumb.jpg", quality=90)
    print(json.dumps({"out": out_path, "seconds": round(TOTAL, 1), "speed": speed, "voice_used": voice_used, "bytes": os.path.getsize(out_path), "scene_starts": [round(x, 1) for x in OFFS]}))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
