"""Collect today's popular YouTube videos in the US and South Korea for Henry's hobby channel.

Runs in GitHub Actions (.github/workflows/youtube-trends.yml) with the YOUTUBE_API_KEY secret,
because the daily cloud session cannot reach the YouTube API.

Two lists per region:
  popular        the official "most popular" chart (videos.list chart=mostPopular), 1 unit a page
  popular_by_category  the same chart for non-gaming, non-music categories
  rising_shorts  Shorts (under 4 min) posted in the last 48 hours with the most views
                 (search.list, 100 units), then their stats (videos.list, 1 unit)
Each video gets views per hour since posting, so fast risers stand out.
Videos that cannot be remade as an original Short (music videos, live streams, trailers)
are marked "skip" with the reason, not removed, so the data stays complete.

Usage:  python3 trends/fetch_trends.py OUT_DIR
Writes OUT_DIR/YYYY-MM-DD.json, OUT_DIR/latest.json and OUT_DIR/latest.md.
Free quota is 10,000 units a day; one run uses about 230.
"""
import os, sys, json, re, datetime, urllib.request, urllib.parse, urllib.error

API = "https://www.googleapis.com/youtube/v3/"
REGIONS = {"US": ("en", "#shorts"), "KR": ("ko", "#쇼츠")}
# popular chart per category too, because the overall chart is now mostly gaming and music
CHART_CATEGORIES = ["24", "23", "22", "26", "28", "15", "17", "27"]
CATEGORIES = {
    "1": "Film & Animation", "2": "Autos & Vehicles", "10": "Music", "15": "Pets & Animals",
    "17": "Sports", "19": "Travel & Events", "20": "Gaming", "22": "People & Blogs", "23": "Comedy",
    "24": "Entertainment", "25": "News & Politics", "26": "Howto & Style", "27": "Education",
    "28": "Science & Technology", "29": "Nonprofits & Activism",
}
TRAILER = re.compile(r"\b(official )?(trailer|teaser)\b|예고편|티저", re.I)
LIVE = re.compile(r"\bLIVE\b|livestream|생방송|라이브", re.I)
MV = re.compile(r"\b(official (music )?video|M/?V)\b|뮤직비디오", re.I)


def call(endpoint, soft=False, **params):
    params["key"] = os.environ["YOUTUBE_API_KEY"]
    url = API + endpoint + "?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:500]
        if soft:
            print(f"  (skipped {endpoint} {params.get('videoCategoryId', '')}: {e.code})")
            return {}
        raise SystemExit(f"YouTube API error {e.code} on {endpoint}: {body}")


def seconds(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m: return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def describe(item, now):
    sn, st, cd = item["snippet"], item.get("statistics", {}), item.get("contentDetails", {})
    posted = datetime.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
    hours = max(1.0, (now - posted).total_seconds() / 3600)
    views = int(st.get("viewCount", 0))
    dur = seconds(cd.get("duration"))
    cat = CATEGORIES.get(sn.get("categoryId", ""), sn.get("categoryId", ""))
    title = sn.get("title", "")
    skip = None
    if sn.get("liveBroadcastContent", "none") != "none" or LIVE.search(title) or dur > 3 * 3600:
        skip = "live stream"
    elif cat == "Music" or MV.search(title):
        skip = "music video"
    elif TRAILER.search(title):
        skip = "trailer"
    return {
        "id": item["id"],
        "url": f"https://www.youtube.com/watch?v={item['id']}",
        "title": title,
        "channel": sn.get("channelTitle", ""),
        "category": cat,
        "posted": sn["publishedAt"],
        "hours_since_posted": round(hours, 1),
        "views": views,
        "views_per_hour": round(views / hours),
        "likes": int(st.get("likeCount", 0)),
        "comments": int(st.get("commentCount", 0)),
        "duration_s": dur,
        "is_short": dur and dur <= 180,
        "tags": (sn.get("tags") or [])[:12],
        "description": (sn.get("description") or "")[:300],
        "language": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "",
        "skip": skip,
    }


def details(ids, now):
    out = []
    for i in range(0, len(ids), 50):
        r = call("videos", part="snippet,statistics,contentDetails,liveStreamingDetails",
                 id=",".join(ids[i:i + 50]), maxResults=50)
        out += [describe(it, now) for it in r.get("items", [])]
    return out


def popular(region, now):
    items, token = [], None
    for _ in range(2):  # up to 100 videos
        params = dict(part="snippet,statistics,contentDetails,liveStreamingDetails",
                      chart="mostPopular", regionCode=region, maxResults=50)
        if token: params["pageToken"] = token
        r = call("videos", **params)
        items += [describe(it, now) for it in r.get("items", [])]
        token = r.get("nextPageToken")
        if not token: break
    return items


def popular_by_category(region, now):
    out, seen = [], set()
    for cat in CHART_CATEGORIES:
        r = call("videos", soft=True, part="snippet,statistics,contentDetails", chart="mostPopular",
                 regionCode=region, videoCategoryId=cat, maxResults=25)
        for it in r.get("items", []):
            if it["id"] not in seen:
                seen.add(it["id"]); out.append(describe(it, now))
    return out


def rising_shorts(region, lang, query, now):
    after = (now - datetime.timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = call("search", part="id", type="video", order="viewCount", videoDuration="short",
             publishedAfter=after, regionCode=region, relevanceLanguage=lang, maxResults=50, q=query)
    ids = [it["id"]["videoId"] for it in r.get("items", []) if it.get("id", {}).get("videoId")]
    vids = details(ids, now)
    return sorted(vids, key=lambda v: v["views_per_hour"], reverse=True)


def markdown(data):
    lines = [f"# YouTube trends {data['date']}", "",
             "Ranked by views per hour since posting. Skipped videos are left out of these tables.", ""]
    for region, lists in data["regions"].items():
        for name, label in (("rising_shorts", "Rising Shorts (last 48 h)"), ("popular", "Popular chart"),
                            ("popular_by_category", "Popular by category (not gaming or music)")):
            rows = [v for v in lists[name] if not v["skip"]]
            rows = sorted(rows, key=lambda v: v["views_per_hour"], reverse=True)[:20]
            lines += [f"## {region}: {label}", "", "| # | Title | Channel | Category | Views | Views/h | Length |",
                      "|---|---|---|---|---|---|---|"]
            for i, v in enumerate(rows, 1):
                t = v["title"].replace("|", "/")[:80]
                lines.append(f"| {i} | [{t}]({v['url']}) | {v['channel'][:30]} | {v['category']} | "
                             f"{v['views']:,} | {v['views_per_hour']:,} | {v['duration_s']}s |")
            lines.append("")
    return "\n".join(lines)


def main(out_dir):
    if not os.environ.get("YOUTUBE_API_KEY"):
        raise SystemExit("YOUTUBE_API_KEY is not set")
    now = datetime.datetime.now(datetime.timezone.utc)
    data = {"date": now.strftime("%Y-%m-%d"), "fetched_at": now.isoformat(timespec="seconds"), "regions": {}}
    for region, (lang, query) in REGIONS.items():
        data["regions"][region] = {"popular": popular(region, now),
                                   "popular_by_category": popular_by_category(region, now),
                                   "rising_shorts": rising_shorts(region, lang, query, now)}
        print(region + ": " + ", ".join(f"{len(v)} {k}" for k, v in data["regions"][region].items()))
    os.makedirs(out_dir, exist_ok=True)
    for name in (data["date"] + ".json", "latest.json"):
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "latest.md"), "w", encoding="utf-8") as f:
        f.write(markdown(data))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "trends-out")
