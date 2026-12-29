# YouTube trends (hobby channel)

Separate from the daily "AI in the Classroom" Shorts. Every morning the workflow
`.github/workflows/youtube-trends.yml` collects popular YouTube videos in the US and South Korea
with the `YOUTUBE_API_KEY` repository secret and saves them on the `trends-data` branch:

- `trends/latest.md`: top 20 per list, ranked by views per hour, skipped videos left out
- `trends/latest.json`: every video with title, channel, category, views, views per hour,
  length, tags, a short description and a `skip` reason (music video, live stream, trailer)
- `trends/YYYY-MM-DD.json`: the same, kept per day

Read them from a session with:

    git fetch --depth 1 origin trends-data && git show origin/trends-data:trends/latest.md

Run it by hand from the Actions tab (YouTube trends > Run workflow).

## Making a hobby Short from the trends

- All Shorts are in English, voiced in Henry's own voice, rendered with `shorts/make_short.py`.
- Follow the topic of a popular video (same subject), in our own format and words.
  Never copy another video's script, footage, thumbnail or title.
- Korean trends: explain the context for an English-speaking viewer; skip Korean TV shows and
  celebrity gossip that do not translate.

## Summarizing a YouTube video from a link

The cloud session cannot open YouTube, so `.github/workflows/youtube-summary.yml` asks Gemini to watch
public videos (Gemini accepts a YouTube link directly) and sends back a Markdown summary: one-line summary,
main points, an MM:SS scene timeline, claims to fact-check, key lines (heard, may be inexact) and angles
for our own Short. Run it from a session with:

    python3 trends/yt_summary.py https://www.youtube.com/watch?v=... [--lang en] [--question "..."]

Free tier only: it uses the `GEMINI_FREE_API_KEY` repository secret, which must be a key from a Google AI
Studio project with no billing account linked, so it can never be charged. It never uses `GEMINI_API_KEY`.
When the free quota runs out it reports "free quota used up" instead of paying. Limits: public videos only,
up to 5 links per run, videos over 90 minutes are refused, and the free tier allows 8 hours of YouTube video
a day (YouTube link support is a Gemini preview feature; its limits may change).
