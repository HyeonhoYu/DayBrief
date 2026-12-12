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
- Take only the topic and the format (hook, structure, length) from a popular video.
  Write a new script, new visuals and new facts checked against real sources.
  Never copy another video's script, footage, thumbnail or title.
- Korean trends: explain the context for an English-speaking viewer; skip Korean TV shows and
  celebrity gossip that do not translate.
