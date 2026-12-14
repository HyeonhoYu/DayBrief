"""Make Henry's Gemini voice audio for a Short. Runs on GitHub Actions (.github/workflows/gemini-voice.yml).

Usage:  python3 gemini_tts.py request.json out_dir
request.json: {"lines": ["scene 1 narration", ...], "voice": "voice_...", "model": "gemini-3.8-flash-tts"}
Writes out_dir/v00.wav ... and out_dir/status.json ({"ok": true} or {"ok": false, "error": "..."}).
Always exits 0 so the workflow can send the status back.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main(req_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    status = {"ok": False}
    try:
        req = json.load(open(req_path))
        lines = [str(x) for x in req["lines"]]
        assert 1 <= len(lines) <= 40, "1 to 40 lines"
        if not os.environ.get("GEMINI_API_KEY"):
            raise RuntimeError("GEMINI_API_KEY secret is not set in the GitHub repository")
        from make_short import tts_gemini
        durs, sr = tts_gemini(lines, req.get("voice", "voice_hpqiwu7uw0z1"), out_dir, req.get("model"), req.get("style"))
        status = {"ok": True, "durations": [round(d, 3) for d in durs], "rate": sr,
                  "mime": open(os.path.join(out_dir, "raw00.mime")).read() if os.path.exists(os.path.join(out_dir, "raw00.mime")) else ""}
    except Exception as e:
        status = {"ok": False, "error": str(e)[:500]}
    json.dump(status, open(os.path.join(out_dir, "status.json"), "w"))
    print(json.dumps(status))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
