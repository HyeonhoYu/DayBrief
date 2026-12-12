"""Make scene pictures with a Gemini image model. Runs on GitHub Actions (.github/workflows/gemini-image.yml).

Usage:  python3 gemini_image.py request.json out_dir
request.json: {"prompts": ["scene 1 picture", {"text": "same picture, eyes closed", "refs": ["i00.png"]}, ...],
              "model": "" (optional), "aspect": "9:16"}
Writes out_dir/i00.png ... and out_dir/status.json ({"ok": true, "model": ...} or {"ok": false, "error": ...}).
With no model given, it lists the models this key can use and picks the newest image model.
Always exits 0 so the workflow can send the status back.
"""
import base64, json, os, re, sys, time, urllib.request

API = "https://generativelanguage.googleapis.com/v1beta/"


def req(path, body=None):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                               headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                               method="POST" if body else "GET")
    with urllib.request.urlopen(r, timeout=180) as f:
        return json.load(f)


def pick_models():
    names, token = [], ""
    for _ in range(10):
        res = req("models?pageSize=200" + (f"&pageToken={token}" if token else ""))
        for m in res.get("models", []):
            if "generateContent" in m.get("supportedGenerationMethods", []) and "image" in m["name"] \
                    and "imagen" not in m["name"] and "tts" not in m["name"]:
                names.append(m["name"].split("/", 1)[1])
        token = res.get("nextPageToken")
        if not token: break
    ver = lambda n: [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)", n)[:1]] or [0]
    # newest first; flash before pro (faster), previews after stable of the same version
    return sorted(names, key=lambda n: (ver(n), "flash" in n, "preview" not in n), reverse=True)


def one(model, prompt, aspect, refs=()):
    """refs: paths of pictures to edit or match (for example an earlier picture of the same character)."""
    cfg = {"responseModalities": ["IMAGE"]}
    if aspect: cfg["imageConfig"] = {"aspectRatio": aspect}
    parts = [{"inlineData": {"mimeType": "image/png", "data": base64.b64encode(open(r, "rb").read()).decode()}} for r in refs]
    res = req(f"models/{model}:generateContent", {"contents": [{"parts": parts + [{"text": prompt}]}], "generationConfig": cfg})
    for p in res["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            return base64.b64decode(p["inlineData"]["data"])
    raise RuntimeError("no image in the answer")


def main(req_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    status = {"ok": False}
    try:
        r = json.load(open(req_path))
        # a prompt is text, or {"text": ..., "refs": ["i00.png" (made earlier in this run) or "refs/x.png" (sent with the request)]}
        prompts = r["prompts"]
        base = os.path.dirname(os.path.abspath(req_path))
        def parts_of(p):
            if isinstance(p, str): return p, []
            refs = [os.path.join(out_dir, x) if re.fullmatch(r"i\d\d\.png", x) else os.path.join(base, x) for x in p.get("refs", [])]
            return p["text"], refs
        assert 1 <= len(prompts) <= 16, "1 to 16 prompts"
        if not os.environ.get("GEMINI_API_KEY"):
            raise RuntimeError("GEMINI_API_KEY secret is not set in the GitHub repository")
        models = [r["model"]] if r.get("model") else pick_models()
        if not models: raise RuntimeError("this key lists no Gemini image model")
        aspect = r.get("aspect", "9:16")
        used, errors = None, []
        for model in models[:4]:
            try:
                data = one(model, *parts_of(prompts[0])[:1], aspect, parts_of(prompts[0])[1])
                used = model; break
            except Exception as e:
                detail = e.read().decode()[:200] if hasattr(e, "read") else ""
                errors.append(f"{model}: {e} {detail}")
        if not used: raise RuntimeError("no image model worked: " + " | ".join(errors))
        open(os.path.join(out_dir, "i00.png"), "wb").write(data)
        for i, p in enumerate(prompts[1:], 1):
            for attempt in range(3):
                try:
                    text, refs = parts_of(p)
                    open(os.path.join(out_dir, f"i{i:02d}.png"), "wb").write(one(used, text, aspect, refs)); break
                except Exception as e:
                    if attempt == 2: raise RuntimeError(f"picture {i + 1}: {e}")
                    time.sleep(4 * (attempt + 1))
        status = {"ok": True, "model": used, "count": len(prompts)}
    except Exception as e:
        status = {"ok": False, "error": str(e)[:800]}
    json.dump(status, open(os.path.join(out_dir, "status.json"), "w"))
    print(json.dumps(status))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
