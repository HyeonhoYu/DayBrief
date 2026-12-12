# Hobby Shorts: current style

The daily "Hobby Shorts from YouTube trends" scheduled task reads this file every run and follows it.
Change this file to change how the videos look and sound.

## Status

Temporary style until Henry picks the new look (female voice, no Henry avatar):
render with `shorts/make_short.py`, light theme, series label "EVERYDAY TYPES" or a fitting
short label, Henry's Gemini voice (`"tts": "gemini", "voice": "voice_vmu9msbal8bs",
"fallback_voice": "am_michael"`). Report which voice was used.

## Content rules (always)

- English only, 35 to 55 seconds.
- Pick the topic from today's `trends-data` branch (`trends/latest.md`, `trends/latest.json`).
  Prefer fast risers (views per hour) that can be remade as an original explainer, list, quiz or
  "why does this happen" video. Skip music, gaming streams, celebrity gossip, news about real
  private people, anything violent or shocking, and Korean TV content that does not translate.
- Take only the topic and the format. New script, new visuals. Never copy a script, title,
  footage or thumbnail.
- Factual claims are checked with web search first; no invented facts.
- First line is the hook: a question or a surprising promise in under 2 seconds.
- End with a question that invites comments.
- Do not repeat a topic listed in `trends/made.md` on the trends-data branch.
