# Hobby Shorts: current style

The daily "Hobby Shorts from YouTube trends" scheduled task reads this file every run and follows it.
Change this file to change how the videos look and sound.

## Status

Countdown style (chosen 2026-12-12). Render with `shorts/make_countdown.py` (see its docstring):
full-screen AI picture per scene, badge and title at the top, word-by-word captions, sound effects.
Example spec: `trends/example_countdown.json`.

- Voice: Gemini preset "Zephyr" with
  `"tts_style": "Excited, upbeat and fast, like a fun YouTube Shorts host who can't wait to tell you something. Big energy, playful smile in the voice."`
  Do not use Henry's own voice or Henry's avatar for these videos.
- `"art_style"`: bright, colorful 3D animated movie style that fits the topic, cinematic lighting.
  Picture prompts describe a scene, never a real person or a brand.
- Structure: hook scene (badge "TOP 5" or a short label, a title, a "Wait for #1" style sticker),
  then a countdown from #5 (or #3) to #1 with the best item last, then a closing scene
  (badge "?", title as a question). About 30 to 45 seconds, 6 or 7 scenes, 90 to 120 words.
- Mix in a "Can you guess?" quiz format about twice a week: the hook asks the question,
  each scene gives one clue or option, and the answer comes last.

## Content rules (always)

- English only, 30 to 55 seconds.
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
