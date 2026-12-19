"""Check and time the Gemini narration. Runs on GitHub Actions right after gemini_tts.py
(.github/workflows/gemini-voice.yml), because the cloud session cannot download speech models.

Usage:  python3 align_tts.py request.json audio_dir

For every line (audio_dir/v00.wav ...) it listens with faster-whisper and:
  - catches a repeated or extra phrase (the Gemini voice sometimes says part of a line twice):
    the line is made again (up to 2 more tries); if it still repeats, only the one full pass
    through the line is kept and the extra part is cut away;
  - writes audio_dir/words.json: {"lines": [[[start, end], ...one per word of the line...], ...]},
    the real time of each written word, so the captions follow the voice.
Updates status.json durations and adds "aligned": true and "fixed": [line numbers].
Never fails the job: if anything goes wrong, the audio is left as it was and no words.json is written.
"""
import json, os, re, sys, difflib, shutil, tempfile, traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

_model = None
def model():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel("small.en", device="cpu", compute_type="int8")
    return _model


def norm(w):
    w = w.lower().replace("\u2019", "'")
    return re.sub(r"[^a-z0-9']", "", w)


def load16k(path):
    """The wav as 16 kHz mono float32 (given to whisper as an array, so PyAV is not needed)."""
    import numpy as np, soundfile as sf
    a, sr = sf.read(path, dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    if sr != 16000:
        n = int(len(a) * 16000 / sr)
        a = np.interp(np.arange(n) * sr / 16000, np.arange(len(a)), a).astype("float32")
    return a


def listen(path, line):
    segs, _ = model().transcribe(load16k(path), language="en", word_timestamps=True, beam_size=5,
                                 initial_prompt=line, condition_on_previous_text=False, vad_filter=False)
    out = []
    for s in segs:
        for w in (s.words or []):
            n = norm(w.word)
            if n: out.append((n, float(w.start), float(w.end)))
    return out


def repeated(expected, heard):
    """True when the voice clearly said more than the line (a phrase twice)."""
    e, h = [norm(w) for w in expected], [w[0] for w in heard]
    e = [x for x in e if x]
    if len(h) > len(e) + max(2, round(0.2 * len(e))): return True
    # the same run of 3 written words heard twice
    grams = lambda seq: [tuple(seq[i:i + 3]) for i in range(len(seq) - 2)]
    eg = set(grams(e)); hg = grams(h)
    for g in eg:
        if hg.count(g) > grams(e).count(g): return True
    return False


def match(expected, heard):
    """Map each written word to a heard word (index or None) along the first pass through the line."""
    e = [norm(w) for w in expected]; h = [w[0] for w in heard]
    idx = [None] * len(e)
    sm = difflib.SequenceMatcher(None, e, h, autojunk=False)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): idx[a + k] = b + k
    return idx


def times(expected, heard, dur):
    idx = match(expected, heard)
    n = len(expected); t = [None] * n
    for i, j in enumerate(idx):
        if j is not None: t[i] = [heard[j][1], heard[j][2]]
    # fill words that were not matched between their neighbours
    known = [i for i in range(n) if t[i]]
    if not known: return None
    for i in range(n):
        if t[i]: continue
        p = max([k for k in known if k < i], default=None); q = min([k for k in known if k > i], default=None)
        a = t[p][1] if p is not None else 0.0
        b = t[q][0] if q is not None else min(dur, a + 0.4 * (i - (p if p is not None else -1)))
        gap_n = (q if q is not None else n) - (p if p is not None else -1)
        k = i - (p if p is not None else -1)
        s = a + (b - a) * (k - 1) / gap_n; e = a + (b - a) * k / gap_n
        t[i] = [s, max(e, s + 0.05)]
    for i in range(1, n):  # keep them in order
        if t[i][0] < t[i - 1][0]: t[i][0] = t[i - 1][0]
        if t[i][1] < t[i][0]: t[i][1] = t[i][0] + 0.05
    return [[round(a, 3), round(b, 3)] for a, b in t]


def keep_one_pass(path, expected, heard):
    """Keep only the audio of the one full pass through the line that matches the text best,
    so an extra half-sentence before or after it is cut away."""
    idx = [j for j in match(expected, heard) if j is not None]
    if not idx: return
    start, end = max(0.0, heard[min(idx)][1] - 0.15), heard[max(idx)][2] + 0.25
    import soundfile as sf
    a, sr = sf.read(path)
    sf.write(path, a[int(start * sr):int(end * sr)], sr)


def main(req_path, out_dir):
    import soundfile as sf
    st_path = os.path.join(out_dir, "status.json")
    st = json.load(open(st_path))
    if not st.get("ok"): return
    req = json.load(open(req_path))
    lines = [str(x) for x in req["lines"]]
    fixed, words = [], []
    try:
        from make_short import tts_gemini
        for i, line in enumerate(lines):
            p = os.path.join(out_dir, f"v{i:02d}.wav")
            expected = line.split()
            heard = listen(p, line)
            tries = 0
            while repeated(expected, heard) and tries < 2:
                tries += 1
                print(f"line {i}: heard {' '.join(w[0] for w in heard)!r}; making it again", file=sys.stderr)
                tmp = tempfile.mkdtemp()
                voice = req.get("voice", "voice_hpqiwu7uw0z1")
                if isinstance(voice, list): voice = voice[i]
                try:
                    tts_gemini([line], voice, tmp, req.get("model"), req.get("style"))
                except Exception as e:  # for example the daily quota: keep this take and cut it below
                    print(f"line {i}: could not make it again ({str(e)[:150]})", file=sys.stderr); break
                shutil.copy(os.path.join(tmp, "v00.wav"), p)
                heard = listen(p, line)
            if repeated(expected, heard):
                print(f"line {i}: still repeats; keeping only one full pass", file=sys.stderr)
                keep_one_pass(p, expected, heard)
                heard = listen(p, line)
            if tries or repeated(expected, heard): fixed.append(i)
            info = sf.info(p); dur = info.frames / info.samplerate
            st["durations"][i] = round(dur, 3)
            words.append(times(expected, heard, dur))
        json.dump({"lines": words}, open(os.path.join(out_dir, "words.json"), "w"))
        st["aligned"] = True; st["fixed"] = fixed
    except Exception as e:
        traceback.print_exc()
        st["aligned"] = False; st["align_error"] = str(e)[:300]
    json.dump(st, open(st_path, "w"))
    print(json.dumps(st))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
