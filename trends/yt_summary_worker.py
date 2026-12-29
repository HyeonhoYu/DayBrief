"""Summarize public YouTube videos with Gemini. Runs on GitHub Actions (.github/workflows/youtube-summary.yml),
because the cloud session cannot open YouTube or reach the Gemini API.

FREE TIER ONLY: it uses the GEMINI_FREE_API_KEY repository secret, which must be a key from a Google AI Studio
project with NO billing account linked. A key like that can never be charged; when the free quota is used up,
Gemini answers 429 and this script reports "free quota used up" instead of paying. If the secret is missing,
it stops and says so. It never falls back to GEMINI_API_KEY (that key may be on a paid project).

Usage:  python3 yt_summary_worker.py request.json out_dir
request.json: {"urls": ["https://www.youtube.com/watch?v=...", ...] (1 to 5),
               "lang": "ko" (summary language, default ko), "question": "optional extra question",
               "model": "" (optional), "max_minutes": 90 (refuse longer videos, default 90)}
Writes out_dir/summary_00.md ... and out_dir/status.json
({"ok": true, "model": ..., "videos": [...]} or {"ok": false, "error": ...}). Always exits 0.
"""
import json, os, re, sys, time, urllib.request, urllib.error, urllib.parse

API = "https://generativelanguage.googleapis.com/v1beta/"
FALLBACK_MODELS = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]

PROMPT_KO = """이 YouTube 영상을 직접 보고 들은 내용만으로 한국어로 정리해 주세요. 추측은 하지 말고, 확실하지 않은 부분은 "불확실"이라고 표시하세요.
다음 제목으로 Markdown을 써 주세요:
## 한 줄 요약
## 주요 내용 (5개 이내 글머리표)
## 장면 흐름 (MM:SS 시간표와 화면에 보이는 것, 말하는 것)
## 영상이 주장하는 사실 (각각 "확인 필요" 표시, 숫자와 이름은 들은 그대로)
## 말한 내용 정리 (중요한 대사를 순서대로 간단히. 받아 적은 것이라 정확하지 않을 수 있음)
## 쇼츠 소재로 쓸 만한 점 (이 영상과 다르게, 우리 말로 만들 수 있는 각도 2~3개)
문장에 '—' 기호와 이모티콘은 쓰지 마세요."""

PROMPT_EN = """Watch and listen to this YouTube video and summarize only what is actually in it. Do not guess; mark anything unclear as "unclear".
Write Markdown with these headings:
## One-line summary
## Main points (up to 5 bullets)
## Scene flow (MM:SS timeline: what is shown and said)
## Factual claims made (each marked "to check"; numbers and names as heard)
## What was said (key lines in order, briefly; heard, so may be inexact)
## Angles for our own Short (2 to 3 ideas that differ from this video, in our own words)
Do not use the em dash character or emoji."""


def call(path, key, body=None):
    r = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                               headers={"Content-Type": "application/json", "x-goog-api-key": key},
                               method="POST" if body else "GET")
    with urllib.request.urlopen(r, timeout=600) as f:
        return json.load(f)


def models(key, wanted):
    if wanted: return [wanted]
    names = []
    try:
        res = call("models?pageSize=200", key)
        for m in res.get("models", []):
            n = m["name"].split("/", 1)[1]
            if "generateContent" in m.get("supportedGenerationMethods", []) and "flash" in n and not any(
                    x in n for x in ("image", "tts", "live", "audio", "embedding", "thinking", "exp")):
                names.append(n)
    except Exception:
        pass
    ver = lambda n: [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)", n)[:1]] or [0]
    # newest stable flash first, then lite and previews; then the known free-tier models
    names = sorted(set(names), key=lambda n: (ver(n), "preview" not in n, "lite" not in n), reverse=True)
    return names[:3] + [m for m in FALLBACK_MODELS if m not in names[:3]]


def video_id(url):
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})", url)
    return m.group(1) if m else None


def video_info(vid):
    """Title, channel and length from the YouTube Data API (free quota, 1 unit). None if no key."""
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key: return None
    q = urllib.parse.urlencode({"part": "snippet,contentDetails,status", "id": vid, "key": key})
    with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/videos?" + q, timeout=60) as f:
        items = json.load(f).get("items", [])
    if not items: return {"missing": True}
    it = items[0]
    d = it["contentDetails"]["duration"]  # ISO 8601, e.g. PT1H2M3S
    h, m, s = [int(x or 0) for x in re.fullmatch(r"P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d).groups()]
    return {"title": it["snippet"]["title"], "channel": it["snippet"]["channelTitle"],
            "seconds": h * 3600 + m * 60 + s, "privacy": it["status"].get("privacyStatus")}


def explain(e):
    body = e.read().decode(errors="replace")[:600] if hasattr(e, "read") else ""
    code = getattr(e, "code", None)
    if code == 429:
        return "free quota used up (429). Nothing was charged; try again tomorrow or later. " + body[:300]
    return f"{e} {body}"


def summarize(key, model_list, url, prompt):
    errors = []
    for model in model_list:
        for attempt in range(2):
            try:
                body = {"contents": [{"parts": [{"fileData": {"fileUri": url, "mimeType": "video/*"}}, {"text": prompt}]}],
                        "generationConfig": {"mediaResolution": "MEDIA_RESOLUTION_LOW", "temperature": 0.2}}
                res = call(f"models/{model}:generateContent", key, body)
                text = "".join(p.get("text", "") for p in res["candidates"][0]["content"]["parts"])
                if not text.strip(): raise RuntimeError("empty answer")
                return model, text, res.get("usageMetadata", {})
            except urllib.error.HTTPError as e:
                msg = explain(e)
                errors.append(f"{model}: {msg[:300]}")
                if e.code == 429 and "limit: 0" not in msg and attempt == 0:
                    time.sleep(40); continue  # per-minute limit: wait once, then try again
                break
            except Exception as e:
                errors.append(f"{model}: {str(e)[:200]}")
                break
    raise RuntimeError(" | ".join(errors))


def main(req_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    status = {"ok": False, "key": "GEMINI_FREE_API_KEY", "videos": []}
    try:
        r = json.load(open(req_path))
        urls = r["urls"]
        assert 1 <= len(urls) <= 5, "1 to 5 urls"
        key = os.environ.get("GEMINI_FREE_API_KEY")
        if not key:
            raise RuntimeError("GEMINI_FREE_API_KEY secret is not set. Make a key in Google AI Studio in a project "
                               "with no billing account and add it under Settings > Secrets and variables > Actions. "
                               "This workflow never uses the other Gemini key, so nothing could be charged.")
        prompt = PROMPT_KO if r.get("lang", "ko") == "ko" else PROMPT_EN
        if r.get("question"): prompt += "\n\n추가 질문 / extra question: " + r["question"]
        max_s = int(r.get("max_minutes", 90)) * 60
        mlist = models(key, r.get("model"))
        any_ok = False
        for i, url in enumerate(urls):
            v = {"url": url}
            try:
                vid = video_id(url)
                if not vid: raise RuntimeError("not a YouTube video link")
                url = f"https://www.youtube.com/watch?v={vid}"
                try: info = video_info(vid)
                except Exception as e: info = None; v["info_error"] = str(e)[:150]
                if info:
                    if info.get("missing"): raise RuntimeError("video not found or not public")
                    v.update(info)
                    if info.get("privacy") != "public": raise RuntimeError("only public videos can be summarized")
                    if info["seconds"] > max_s:
                        raise RuntimeError(f"video is {info['seconds'] // 60} minutes, over the {max_s // 60} minute limit "
                                           "(the free tier allows 8 hours of YouTube video a day)")
                model, text, usage = summarize(key, mlist, url, prompt)
                head = f"# {v.get('title', url)}\n\n{url}" + (f"  \n{v['channel']}" if v.get("channel") else "") + \
                       f"  \nmodel: {model} (free tier key)\n\n"
                open(os.path.join(out_dir, f"summary_{i:02d}.md"), "w").write(head + text.strip() + "\n")
                v.update({"ok": True, "model": model, "file": f"summary_{i:02d}.md",
                          "tokens": usage.get("totalTokenCount")})
                status["model"] = model; any_ok = True
            except Exception as e:
                v.update({"ok": False, "error": str(e)[:600]})
            status["videos"].append(v)
        status["ok"] = any_ok
        if not any_ok: status["error"] = "; ".join(x.get("error", "") for x in status["videos"])[:900]
    except Exception as e:
        status["error"] = str(e)[:900]
    json.dump(status, open(os.path.join(out_dir, "status.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(status, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
