"""Summarize public YouTube videos from a cloud session, through GitHub Actions (youtube-summary.yml).
Free tier only: the workflow uses the GEMINI_FREE_API_KEY secret (a key from a project with no billing).

Usage:  python3 trends/yt_summary.py URL [URL ...] [--lang en] [--question "..."] [--out DIR]
Prints each summary (Markdown) and saves summary_00.md ... in --out (default ./yt_summary).
Exit code 1 if no video could be summarized; the reason is printed (for example "free quota used up").
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time, secrets

HERE = os.path.dirname(os.path.abspath(__file__))


def run(urls, lang="ko", question=None, out="yt_summary", wait=1200):
    git = lambda *a, cwd=None: subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()
    origin = git("-C", HERE, "remote", "get-url", "origin")
    top = git("-C", HERE, "rev-parse", "--show-toplevel")
    branch = f"yts/{time.strftime('%Y%m%d-%H%M%S')}-{secrets.token_hex(3)}"
    d = tempfile.mkdtemp(prefix="yts_req_")
    git("init", "-q", "-b", "req", cwd=d)
    json.dump({"urls": urls, "lang": lang, "question": question}, open(os.path.join(d, "request.json"), "w"))
    wf = os.path.join(".github", "workflows", "youtube-summary.yml")  # a push only starts a workflow it carries
    os.makedirs(os.path.join(d, ".github", "workflows"))
    shutil.copy(os.path.join(top, wf), os.path.join(d, wf))
    git("add", "request.json", wf, cwd=d)
    git("-c", "user.name=DayBrief Bot", "-c", "user.email=bot@daybrief", "commit", "-q", "-m", "YouTube summary request", cwd=d)
    sent = git("rev-parse", "HEAD", cwd=d)
    git("push", "-q", origin, f"HEAD:refs/heads/{branch}", cwd=d)
    print(f"yt_summary: requested on GitHub branch {branch}", file=sys.stderr)
    t0 = time.time()
    while time.time() - t0 < wait:
        time.sleep(15)
        try: head = git("ls-remote", origin, f"refs/heads/{branch}").split()
        except subprocess.CalledProcessError: continue
        if head and head[0] != sent:
            git("fetch", "-q", "--depth", "1", origin, f"refs/heads/{branch}", cwd=d)
            git("checkout", "-q", "FETCH_HEAD", cwd=d)
            src = os.path.join(d, "summary")
            os.makedirs(out, exist_ok=True)
            for f in os.listdir(src): shutil.copy(os.path.join(src, f), out)
            return json.load(open(os.path.join(src, "status.json"))), out
    raise RuntimeError(f"no answer from the workflow within {wait // 60} minutes (branch {branch})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--lang", default="ko")
    ap.add_argument("--question")
    ap.add_argument("--out", default="yt_summary")
    a = ap.parse_args()
    st, out = run(a.urls, a.lang, a.question, a.out)
    for v in st.get("videos", []):
        if v.get("ok"): print(open(os.path.join(out, v["file"])).read())
        else: print(f"FAILED {v.get('url')}: {v.get('error')}")
    if not st.get("ok"):
        print("yt_summary: " + st.get("error", "unknown error"), file=sys.stderr); sys.exit(1)
