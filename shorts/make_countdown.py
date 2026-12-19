"""Render a fast "countdown" style YouTube Short for the hobby channel.

Full-screen AI picture per scene (slow zoom, punch-in and flash on each cut), a big badge and title
at the top, word-by-word captions with the spoken word highlighted, whoosh and pop sound effects,
upbeat music, and a Gemini preset voice with a speaking style.

Usage:  python3 make_countdown.py spec.json out.mp4
Spec:
{
  "voice": "Zephyr",                          Gemini preset voice (or Henry's "voice_..." id)
  "tts_style": "Excited, fast, ...",          speaking direction for every line
  "voice_pitch": 3,                           optional: raise the voice this many semitones (sounds younger)
  "art_style": "bright 3D cartoon, ...",      added to every picture prompt
  "mascot": true,                             the channel mascot (shorts/mascot, 3D baby Juni) hosts every scene
  "mascot_set": "mascot_mochi",               optional: use another mascot folder (mascot_paper = old paper Juni, mascot_mochi = Mochi)
  "mascot_hat": "santa",                      optional hat from the set's props/ folder (Mochi only)
  "mascot_outfit": "mittens",                 optional outfit subfolder (Mochi only)
  "images_dir": "optional folder with i00.png... to reuse pictures instead of making new ones",
  "scenes": [
    {"line": "Narration", "badge": "#5", "title": "The Early Bird", "image": "picture prompt",
     "color": "yellow | coral | mint | sky | lilac", "sticker": "optional tilted label (hook scene)",
     "pose": "wave | point | shock | laugh | think | thumbs | shrug | whisper"   (mascot pose)}
  ]
}
Pictures and voice are made through GitHub Actions (gemini-image.yml, gemini-voice.yml) when the
Gemini API cannot be reached directly. Keep captions clear of the Shorts UI: nothing important
below y=1500 or right of x=930.
"""
import os, sys, json, math, re, shutil, subprocess, tempfile, time, secrets
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_short import tts_gemini_any, tts as kokoro_tts  # noqa: E402

W, H, FPS = 1080, 1920, 30
CX = 500                       # content centre, left of the Shorts buttons
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
COLORS = {"yellow": (255, 210, 40), "coral": (255, 92, 80), "mint": (60, 230, 160), "sky": (70, 170, 255), "lilac": (190, 130, 255)}
_fc = {}
def font(s):
    if s not in _fc: _fc[s] = ImageFont.truetype(FONT, s)
    return _fc[s]


# ---------------- pictures through GitHub Actions ----------------
def images_github(prompts, outdir, wait=900, ref_files=None):
    git = lambda *a, cwd=None: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()
    origin = git("-C", HERE, "remote", "get-url", "origin")
    branch = f"img/{time.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(3)}"
    d = tempfile.mkdtemp(prefix="img_req_")
    git("init", "-q", "-b", "req", cwd=d)
    json.dump({"prompts": prompts, "aspect": "9:16"}, open(os.path.join(d, "request.json"), "w"))
    for name, local in (ref_files or {}).items():  # pictures sent along to edit or match, named "refs/x.png"
        os.makedirs(os.path.join(d, "refs"), exist_ok=True)
        shutil.copy(local, os.path.join(d, name))
    git_files = ["request.json"] + (["refs"] if os.path.isdir(os.path.join(d, "refs")) else [])
    wf = os.path.join(".github", "workflows", "gemini-image.yml")
    os.makedirs(os.path.join(d, ".github", "workflows"))
    shutil.copy(os.path.join(git("-C", HERE, "rev-parse", "--show-toplevel"), wf), os.path.join(d, wf))
    git("add", *git_files, wf, cwd=d)
    git("-c", "user.name=DayBrief Bot", "-c", "user.email=bot@daybrief", "commit", "-q", "-m", "Gemini image request", cwd=d)
    sent = git("rev-parse", "HEAD", cwd=d)
    git("push", "-q", origin, f"HEAD:refs/heads/{branch}", cwd=d)
    print(f"images: requested on GitHub branch {branch}", file=sys.stderr)
    t0 = time.time()
    while time.time() - t0 < wait:
        time.sleep(15)
        try: head = git("ls-remote", origin, f"refs/heads/{branch}").split()
        except subprocess.CalledProcessError: continue
        if head and head[0] != sent:
            git("fetch", "-q", "--depth", "1", origin, f"refs/heads/{branch}", cwd=d)
            git("checkout", "-q", "FETCH_HEAD", cwd=d)
            st = json.load(open(os.path.join(d, "images", "status.json")))
            if not st.get("ok"): raise RuntimeError("image workflow: " + st.get("error", "unknown error"))
            os.makedirs(outdir, exist_ok=True)
            for i in range(len(prompts)):
                shutil.copy(os.path.join(d, "images", f"i{i:02d}.png"), os.path.join(outdir, f"i{i:02d}.png"))
            print(f"images: made with {st.get('model')}", file=sys.stderr)
            return st.get("model")
    raise RuntimeError(f"image workflow gave no pictures within {wait // 60} minutes (branch {branch})")


# ---------------- drawing helpers ----------------
def cover(path):
    im = cv2.imread(path)
    h, w = im.shape[:2]
    s = max(W / w, H / h)
    im = cv2.resize(im, (math.ceil(w * s), math.ceil(h * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2
    return im[y:y + H, x:x + W].copy()


def overlay(frame, rgba, x, y):
    """Alpha-blend an RGBA PIL image (or array) onto the BGR frame at top-left x, y."""
    a = np.asarray(rgba)
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return
    src = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = src[:, :, 3:4].astype(np.uint16)
    dst = frame[y0:y1, x0:x1].astype(np.uint16)
    rgb = src[:, :, 2::-1].astype(np.uint16)
    frame[y0:y1, x0:x1] = ((rgb * al + dst * (255 - al)) // 255).astype(np.uint8)


def text_img(lines, size, fill, stroke=12, colors=None, gap=0.08):
    """lines: list of lists of words; colors: same shape list of fills or None."""
    f = font(size)
    sp = f.getlength(" ")
    widths = [sum(f.getlength(w) for w in ln) + sp * (len(ln) - 1) for ln in lines]
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * (1 + gap))
    im = Image.new("RGBA", (int(max(widths)) + stroke * 2 + 8, lh * len(lines) + stroke * 2 + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        x = (im.width - widths[li]) / 2
        for wi, w in enumerate(ln):
            c = colors[li][wi] if colors else fill
            d.text((x, stroke + 4 + li * lh), w, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0))
            x += f.getlength(w) + sp
    return im


def wrap(words, size, maxw):
    f = font(size); lines, cur = [], []
    for w in words:
        t = cur + [w]
        if cur and f.getlength(" ".join(t)) > maxw: lines.append(cur); cur = [w]
        else: cur = t
    if cur: lines.append(cur)
    return lines


def badge_img(text, color):
    f = font(70); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw) + 70, 116), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, im.width - 6, 110), 26, fill=(0, 0, 0, 120))
    d.rounded_rectangle((0, 0, im.width - 10, 100), 26, fill=color + (255,))
    d.text(((im.width - 10 - tw) / 2, 8), text, font=f, fill=(15, 15, 20))
    return im


def sticker_img(text):
    f = font(64); tw = f.getlength(text)
    im = Image.new("RGBA", (int(tw) + 80, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 110), 18, fill=(255, 255, 255, 255), outline=(15, 15, 20), width=6)
    d.text((40, 16), text, font=f, fill=(230, 40, 60))
    return im.rotate(-5, expand=True, resample=Image.BICUBIC)


def ease_out(p): p = min(1, max(0, p)); return 1 - (1 - p) ** 3
def ease_back(p): p = min(1, max(0, p)); c = 1.7; return 1 + (c + 1) * (p - 1) ** 3 + c * (p - 1) ** 2


def scaled(im, s):
    if abs(s - 1) < 0.01: return im
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)


# ---------------- sound ----------------
SR = 48000
def resample(a, sr):
    if sr == SR: return a
    n = int(len(a) * SR / sr)
    return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)


def whoosh(d=0.45):
    n = int(SR * d); t = np.arange(n) / SR
    noise = np.random.default_rng(1).standard_normal(n)
    out, lp = np.zeros(n), 0.0
    for i in range(n):  # sweeping one-pole low-pass
        a = 0.02 + 0.5 * (i / n) ** 1.5
        lp += a * (noise[i] - lp); out[i] = lp
    env = np.sin(np.pi * t / d) ** 2
    return out * env / (np.max(np.abs(out * env)) + 1e-9) * 0.35


def pop(d=0.12):
    t = np.arange(int(SR * d)) / SR
    return 0.3 * np.sin(2 * np.pi * (900 - 500 * t / d) * t) * np.exp(-t * 35)


def music(dur):
    """Upbeat 124 bpm loop: kick, hats, bass and a bright chord stab."""
    n = int(SR * dur); out = np.zeros(n); beat = 60 / 124
    f = lambda m: 440 * 2 ** ((m - 69) / 12)
    prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
    k = 0
    while k * beat < dur:
        s = int(k * beat * SR); bar = int(k // 4); ch = prog[bar % 4]
        e = min(n, s + int(0.3 * SR)); tt = np.arange(e - s) / SR
        out[s:e] += 0.5 * np.exp(-tt * 14) * np.sin(2 * np.pi * (45 + 90 * np.exp(-tt * 40)) * tt)
        e = min(n, s + int(beat * SR)); tt = np.arange(e - s) / SR
        out[s:e] += 0.16 * np.exp(-tt * 3) * np.sign(np.sin(2 * np.pi * f(ch[0] - 24) * tt)) * 0.6
        if k % 2 == 1:
            for m in ch:
                out[s:e] += 0.05 * np.exp(-tt * 6) * (np.sin(2 * np.pi * f(m + 12) * tt) + 0.4 * np.sin(4 * np.pi * f(m + 12) * tt))
        hs = int((k + 0.5) * beat * SR)
        if hs < n:
            he = min(n, hs + int(0.05 * SR)); hn = np.random.default_rng(k).standard_normal(he - hs)
            out[hs:he] += 0.08 * hn * np.exp(-np.arange(he - hs) / SR * 80)
        k += 1
    fade = np.ones(n); fo = int(1.5 * SR); fade[-fo:] = np.linspace(1, 0, fo); fade[:int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR))
    out *= fade
    return out / (np.max(np.abs(out)) + 1e-9) * 0.5


# ---------------- mascot puppet ----------------
MASCOT_DIR = os.path.join(HERE, "mascot")
MASCOT_POSES = ["wave", "point", "shock", "laugh", "think", "thumbs", "shrug", "whisper"]
MASCOT_LAYOUT = ("Keep the top fifth as simple background with no faces. Put the main subject and faces between 20% and 50% "
                 "of the height. Keep the lower half calm and simple (floor, table top or ground) with nothing important in it, "
                 "because a host character and captions will stand there.")

def mascot_config(folder):
    """Each mascot folder has mascot.json: name, height, feet (y of the feet), caption_y."""
    cfg = {"height": 600, "feet": 1735, "caption_y": 1035}
    p = os.path.join(folder, "mascot.json")
    if os.path.exists(p): cfg.update(json.load(open(p)))
    return cfg

def mascot_hats(folder):
    d = os.path.join(folder, "props")
    return sorted(f[:-4] for f in os.listdir(d)) if os.path.isdir(d) else []

def with_hat(im, hat):
    """Put a hat sticker on Mochi's head: sized to the head, sitting a little over the top edge."""
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.where(a > 40)
    top = ys.min(); band = xs[ys < top + max(8, int(0.25 * (ys.max() - top)))]
    cx = (band.min() + band.max()) / 2 if len(band) else im.width / 2
    w = int(0.62 * (xs.max() - xs.min()))
    h_im = hat.resize((w, int(hat.height * w / hat.width)), Image.LANCZOS)
    sink = int(0.22 * h_im.height)
    extra = max(0, h_im.height - sink - top)
    out = Image.new("RGBA", (im.width, im.height + extra), (0, 0, 0, 0))
    out.paste(im, (0, extra), im)
    out.alpha_composite(h_im, (int(cx - w / 2), top + extra - h_im.height + sink))
    return out

def load_mascot(hat=None, outfit=None, mset=None):
    """mset: mascot folder name under shorts/ ("mascot" by default, "mascot_mochi" for Mochi).
    outfit: a subfolder of it (Mochi has "mittens"); hat: a name from its props/ folder, if it has one."""
    base_dir = os.path.join(HERE, mset) if mset else MASCOT_DIR
    cfg = mascot_config(base_dir); H_ = cfg["height"]
    folder = os.path.join(base_dir, outfit) if outfit and os.path.isdir(os.path.join(base_dir, outfit)) else base_dir
    hat_im = Image.open(os.path.join(base_dir, "props", hat + ".png")).convert("RGBA") if hat in mascot_hats(base_dir) else None
    out = {}
    for pose in MASCOT_POSES:
        out[pose] = {}
        for k in ("base", "blink", "mouth"):
            im = Image.open(os.path.join(folder, f"{pose}_{k}.png")).convert("RGBA")
            im = im.resize((int(im.width * H_ / im.height), H_), Image.LANCZOS)
            out[pose][k] = with_hat(im, hat_im) if hat_im else im
    return out, cfg

def mascot_shadow():
    sh = np.zeros((60, 440, 4), np.uint8); cv2.ellipse(sh, (220, 30), (200, 20), 0, 0, 360, (0, 0, 0, 90), -1)
    return cv2.GaussianBlur(sh, (31, 31), 0)


# ---------------- main ----------------
def main(spec_path, out_path):
    import soundfile as sf
    spec = json.load(open(spec_path))
    scenes = spec["scenes"]
    work = tempfile.mkdtemp(prefix="countdown_")

    # pictures
    img_dir = spec.get("images_dir")
    if not img_dir:
        img_dir = os.path.join(work, "img")
        style = spec.get("art_style", "")
        layout = (MASCOT_LAYOUT if spec.get("mascot") else
                  "Keep the top quarter of the frame as simple background (ceiling, sky or wall) with no faces in it, and put the main subject and faces in the middle of the frame.")
        prompts = [(s["image"] + (". " + style if style else "") + ". Vertical 9:16 composition. " + layout +
                    " No text, no letters, no logos, no watermark.") for s in scenes]
        model = images_github(prompts, img_dir)
    else:
        model = "reused"
    bgs = [cover(os.path.join(img_dir, f"i{i:02d}.png")) for i in range(len(scenes))]

    # voice
    lines = [s["line"] for s in scenes]
    voice_used = "gemini:" + spec.get("voice", "Zephyr")
    if spec.get("tts") == "kokoro":
        durs, vsr = kokoro_tts(lines, spec.get("fallback_voice", "af_heart"), float(spec.get("speed", 1.12)), work)
        voice_used = "kokoro:" + spec.get("fallback_voice", "af_heart")
    else:
        try:
            durs, vsr = tts_gemini_any(lines, spec.get("voice", "Zephyr"), work, spec.get("tts_model"), spec.get("tts_style"))
        except Exception as e:
            if not spec.get("fallback_voice"): raise
            # for example the daily Gemini voice quota: say so loudly, then use the free Kokoro voice
            print(f"WARNING: Gemini voice failed ({str(e)[:200]}); using Kokoro {spec['fallback_voice']}", file=sys.stderr)
            durs, vsr = kokoro_tts(lines, spec["fallback_voice"], float(spec.get("speed", 1.12)), work)
            voice_used = "kokoro:" + spec["fallback_voice"]
    # optional younger sound: raise pitch and formants together (rubberband), in semitones
    if spec.get("voice_pitch"):
        ratio = 2 ** (float(spec["voice_pitch"]) / 12)
        for i in range(len(lines)):
            src = os.path.join(work, f"v{i:02d}.wav"); tmp = os.path.join(work, f"p{i:02d}.wav")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-af", f"rubberband=pitch={ratio:.4f}:formant=shifted", tmp], check=True)
            os.replace(tmp, src)
    gap = 0.12
    starts, t = [], 0.25
    for d in durs: starts.append(t); t += d + gap
    total = t + 0.6
    nf = int(total * FPS)
    vtrack = np.zeros(int(total * vsr) + vsr)
    for i, s0 in enumerate(starts):
        a, _ = sf.read(os.path.join(work, f"v{i:02d}.wav"))
        if a.ndim > 1: a = a.mean(1)
        j = int(s0 * vsr); vtrack[j:j + len(a)] += a[:len(vtrack) - j]
    loud = np.array([np.sqrt(np.mean(vtrack[int(f / FPS * vsr):int((f + 1) / FPS * vsr)] ** 2)) for f in range(nf)])
    talk = loud > 0.03
    lenv = np.convolve(loud / (loud.max() + 1e-9), np.ones(3) / 3, "same")
    mascot, mcfg = load_mascot(spec.get("mascot_hat"), spec.get("mascot_outfit"), spec.get("mascot_set")) if spec.get("mascot") else (None, {})
    shadow = mascot_shadow()
    blink_t = set(int(x * FPS) for x in np.arange(1.7, total, 2.9))
    mouth_state = {"open": False, "hold": 0}

    # word timings: the real ones from the voice workflow (words.json, made by align_tts.py) when
    # they are there, otherwise proportional to word length with pauses after punctuation
    real = None
    wj = os.path.join(work, "words.json")
    if voice_used.startswith("gemini") and os.path.exists(wj):
        real = json.load(open(wj)).get("lines")
        if not real or len(real) != len(scenes): real = None
    print("captions: " + ("timed to the voice" if real else "estimated (no word times)"), file=sys.stderr)
    chunks = []  # (t0, t1, words, word_times, scene)
    for si, s in enumerate(scenes):
        words = s["line"].split()
        if real and real[si] and len(real[si]) == len(words):
            wt = [starts[si] + a for a, b in real[si]]
        else:
            wts = [len(re.sub(r"\W", "", w)) + 2 + (4 if re.search(r"[.!?]$", w) else 2 if w.endswith(",") else 0) for w in words]
            tot = sum(wts); acc = 0; wt = []
            for w in wts: wt.append(starts[si] + durs[si] * acc / tot); acc += w
        group, gstart = [], 0
        for i, w in enumerate(words):
            group.append(i)
            if len(group) == 3 or re.search(r"[.!?,]$", w) or i == len(words) - 1:
                chunks.append([wt[group[0]], None, [words[j].upper() for j in group], [wt[j] for j in group], si])
                group = []
    for i, c in enumerate(chunks):
        nxt = chunks[i + 1][0] if i + 1 < len(chunks) and chunks[i + 1][4] == c[4] else starts[c[4]] + durs[c[4]] + gap
        c[1] = nxt

    # precomputed layers
    grad = np.ones((H, W, 1), np.float32)
    ys = np.arange(H, dtype=np.float32)[:, None, None]
    grad *= np.clip(0.45 + 0.55 * (ys / 520), 0, 1) * np.clip(1 - 0.6 * ((ys - 900) / 700).clip(0, 1), 0.4, 1)
    grad = (grad * 255).astype(np.uint8)
    grad3 = cv2.merge([grad, grad, grad])
    headers = []
    for s in scenes:
        col = COLORS.get(s.get("color", "yellow"), COLORS["yellow"])
        b = badge_img(s.get("badge", ""), col) if s.get("badge") else None
        tl = wrap(s.get("title", "").upper().split(), 104, 860)
        title = text_img(tl, 104, (255, 255, 255), stroke=12) if s.get("title") else None
        st = sticker_img(s["sticker"].upper()) if s.get("sticker") else None
        headers.append((b, title, st, col))
    cap_cache = {}
    def caption(ci, k):
        if (ci, k) not in cap_cache:
            words = chunks[ci][2]; col = headers[chunks[ci][4]][3]
            lines = wrap(words, 112, 880)
            cols, idx = [], 0
            for ln in lines:
                cols.append([col if idx + j == k else (255, 255, 255) for j in range(len(ln))]); idx += len(ln)
            cap_cache[(ci, k)] = text_img(lines, 112, (255, 255, 255), stroke=14, colors=cols)
        return cap_cache[(ci, k)]

    # video
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", os.path.join(work, "video.mp4")], stdin=subprocess.PIPE)
    scene_at = lambda tt: max([i for i, st in enumerate(starts) if st <= tt] or [0])
    for fi in range(nf):
        tt = fi / FPS
        si = scene_at(tt)
        ts = tt - starts[si] if tt >= starts[si] else tt
        dur_s = (starts[si + 1] if si + 1 < len(starts) else total) - starts[si]
        # background: punch-in then slow zoom, alternating drift
        z = 1.04 + 0.07 * (ts / max(dur_s, 0.1)) + 0.14 * (1 - ease_out(ts / 0.35))
        dx = (1 if si % 2 == 0 else -1) * 30 * (ts / max(dur_s, 0.1))
        M = np.float32([[z, 0, (1 - z) * W / 2 + dx], [0, z, (1 - z) * H / 2]])
        frame = cv2.warpAffine(bgs[si], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        frame = cv2.multiply(frame, grad3, scale=1 / 255)
        # header
        b, title, st, col = headers[si]
        p = ease_back(ts / 0.4)
        y = 190
        if b is not None:
            bi = scaled(b, 0.6 + 0.4 * p)
            overlay(frame, bi, int(CX - bi.width / 2), int(y + 50 - bi.height / 2)); y += 130
        if title is not None:
            off = int(-60 * (1 - ease_out((ts - 0.08) / 0.35)))
            ta = title if ts > 0.08 else None
            if ta is not None: overlay(frame, ta, int(CX - ta.width / 2), y + off)
            y += title.height + 20
        if st is not None and ts > 0.5:
            si2 = scaled(st, ease_back((ts - 0.5) / 0.35))
            overlay(frame, si2, int(CX - si2.width / 2), int(max(y, 660) + 60 - si2.height / 2))
        # mascot: pops in each scene, flaps its mouth with the voice, bounces, sways, blinks
        if mascot:
            pose = scenes[si].get("pose") or MASCOT_POSES[si % len(MASCOT_POSES)]
            if pose not in mascot: pose = "point"
            if mouth_state["hold"] <= 0:
                mouth_state["open"] = (not mouth_state["open"]) if talk[fi] else False; mouth_state["hold"] = 3
            mouth_state["hold"] -= 1
            blinking = any(fi - b in (0, 1, 2) for b in blink_t)
            pup = mascot[pose]["blink" if blinking else ("mouth" if mouth_state["open"] else "base")]
            e = lenv[fi]; pin = ease_back(ts / 0.35)
            pw_, ph_ = max(1, int(pup.width * (1 + 0.035 * e) * pin)), max(1, int(pup.height * (1 - 0.035 * e) * pin))
            pimg = pup.resize((pw_, ph_), Image.BICUBIC)
            ang = 2.5 * math.sin(2 * math.pi * tt / 1.4) + 4 * e * math.sin(2 * math.pi * tt * 2.2)
            pimg = pimg.rotate(ang, resample=Image.BICUBIC, expand=True)
            feet = mcfg["feet"] - int(24 * e) - int(10 * abs(math.sin(2 * math.pi * tt / 0.7)) * (1 if talk[fi] else 0.3))
            overlay(frame, shadow, CX - 220, mcfg["feet"] - 30)
            overlay(frame, pimg, int(CX - pimg.width / 2), feet - pimg.height)
        # caption
        for ci, c in enumerate(chunks):
            if c[0] <= tt < c[1]:
                k = max([j for j, wtj in enumerate(c[3]) if wtj <= tt] or [0])
                ci_img = caption(ci, k)
                ci_img = scaled(ci_img, 0.85 + 0.15 * ease_back((tt - c[0]) / 0.18))
                overlay(frame, ci_img, int(CX - ci_img.width / 2), int((mcfg.get("caption_y", 1035) if mascot else 1250) - ci_img.height / 2))
                break
        # flash on each cut
        if si > 0 and ts < 0.12:
            a = 0.55 * (1 - ts / 0.12)
            frame = cv2.addWeighted(frame, 1 - a, np.full_like(frame, 255), a, 0)
        # progress bar
        pw = int((W - 160) * tt / total)
        cv2.rectangle(frame, (80, 120), (W - 80, 132), (60, 60, 60), -1)
        cv2.rectangle(frame, (80, 120), (80 + pw, 132), col[::-1], -1)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close(); ff.wait()

    # audio
    mix = music(total) * 0.22
    voice = np.zeros_like(mix)
    for i, s0 in enumerate(starts):
        a, sr = sf.read(os.path.join(work, f"v{i:02d}.wav"))
        if a.ndim > 1: a = a.mean(1)
        a = resample(a, sr); j = int(s0 * SR)
        voice[j:j + len(a)] += a[:len(voice) - j]
    # duck music under the voice
    env = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
    mix = mix * (1 - 0.45 * np.clip(env * 3, 0, 1)) + voice * 0.95
    wh, pp = whoosh(), pop()
    for i, s0 in enumerate(starts):
        j = max(0, int((s0 - 0.2) * SR)); mix[j:j + len(wh)] += wh[:len(mix) - j]
        if scenes[i].get("badge"):
            j = int((s0 + 0.05) * SR); mix[j:j + len(pp)] += pp[:len(mix) - j]
    mix = mix / max(1.0, np.max(np.abs(mix)) / 0.95)
    sf.write(os.path.join(work, "audio.wav"), mix, SR)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(work, "video.mp4"), "-i", os.path.join(work, "audio.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out_path], check=True)
    if spec.get("keep_images_to"):
        os.makedirs(spec["keep_images_to"], exist_ok=True)
        for i in range(len(scenes)): shutil.copy(os.path.join(img_dir, f"i{i:02d}.png"), spec["keep_images_to"])
    print(json.dumps({"out": out_path, "seconds": round(total, 1), "voice_used": voice_used, "image_model": model,
                      "bytes": os.path.getsize(out_path), "scene_starts": [round(s, 1) for s in starts]}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
