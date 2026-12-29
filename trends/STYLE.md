# Hobby Shorts: current style

The daily "Hobby Shorts from YouTube trends" scheduled task reads this file every run and follows it.
Change this file to change how the videos look and sound.

## Status

Paper cut-out scenes with Juni as a soft 3D baby character (3D Juni chosen 2026-12-14; paper style chosen 2026-12-12); videos follow trending TOPICS (decided 2026-12-12). Render with `shorts/make_countdown.py`
(see its docstring) and `"mascot": true`. Example spec: `trends/example_countdown.json`.

- Mascot: Juni, the channel's own girl character, now a soft 3D chibi baby (huge head, chubby cheeks,
  mustard beanie with a pompom, chestnut bob, teal fluffy hoodie, white sneakers) with a white sticker outline,
  in `shorts/mascot/` as 8 poses: wave, point, shock, laugh, think, thumbs, shrug, whisper.
  Source renders are in `shorts/mascot/src/`; rebuild the layers with `shorts/mascot/build_mascot.py`.
  The old paper-cut Juni is kept in `shorts/mascot_paper/` (use `"mascot_set": "mascot_paper"` only if Henry asks).
  Her name is Juni. Open with her name now and then ("Juni here!" or "Juni's top 5..."). Give every scene a `"pose"` that fits the line:
  hook "wave" or "point", surprising item "shock", funny item "laugh", "think" for a question,
  "whisper" right before #1, "thumbs" or "shrug" to close. Never draw her in the scene pictures;
  the renderer adds her. (Mochi, a rice-cake mascot with hats and mittens, is kept in
  `shorts/mascot_mochi/` but is not used unless Henry asks.)
- `"art_style"`: "Handmade paper cut-out collage style, layered construction paper with visible paper
  texture, torn edges and soft drop shadows, flat warm colors" plus a few words for the topic.
  Picture prompts describe a scene, never a real person or a brand.
- Voice: Gemini preset "Laomedeia" with
  `"tts_style": "Speak like a cheerful, giggly little girl about eight years old: high, bright and bouncy, excited and fast, full of wonder, a playful smile in the voice."`
  and `"fallback_voice": "af_heart"`. The Gemini voice has a daily quota; if the render says it fell
  back to Kokoro, still send the video but tell Henry that the backup voice was used and why.
  Do not use Henry's own voice or Henry's avatar for these videos.
- Format follows the topic (the topic itself always comes from the trends, see below):
  - a "why / how" question topic: an explainer, hook scene asking the question, 3 to 5 scenes that
    answer it step by step (badges like "WHY?", "FACT 1", "THE TWIST"), closing scene with a question.
  - a topic with several things in it: a countdown, hook scene ("TOP 5", a "Wait for #1" sticker),
    #5 (or #3) to #1 with the best last, closing scene (badge "?").
  - a topic that is fun to guess: "Can you guess?", the hook asks, each scene gives a clue or
    option, the answer comes last.
  About 30 to 45 seconds, 5 to 7 scenes, 80 to 120 words.
- Thumbnail: add `"keep_images_to": "<folder>"` to the spec, then run
  `python3 shorts/make_hobby_thumb.py spec.json <folder>/i00.png thumb.jpg` (1080x1920 JPG). Give the spec a
  `"thumbnail"` field: `{"title": 3 to 5 punchy words, "accent": [one word], "badge", "color", "pose"}`.
  Check that the title and Juni do not overlap.
- Check stills: captions must not cover faces; reject and re-make a picture with broken hands,
  extra limbs or stray text.

## Content rules (always)

- English only, 30 to 55 seconds.
- Follow the TOPIC of today's trends, not only the format: pick a fast-rising video
  (views per hour) from `trends/latest.md` / `trends/latest.json` on the `trends-data` branch and
  make our own video about the same subject (same question, same thing, same event type).
  Skip topics that cannot be done well or safely: music videos, gaming streams, celebrity gossip,
  real accidents, crimes or private people, anything violent or shocking, and Korean TV content
  that does not translate. Then take the next fast riser. Rising Shorts and the category charts
  are usually the best sources.
- Before writing the script, summarize the chosen source video with
  `python3 trends/yt_summary.py <link>` (Gemini free tier key only, see `trends/README.md`). Use the summary
  to (a) confirm the video really is about the topic, (b) keep our script different: do not reuse its
  structure, order of points, opening hook or its specific stories, and (c) list its claims as leads to
  check with web search (never use a claim from the summary without checking it). If the summary fails
  (for example "free quota used up"), go on with the title and description only and tell Henry it failed
  and why. Never switch to the paid GEMINI_API_KEY for this.
- Make it ours: new script in our own words, new pictures, facts checked with web search.
  Never copy the source video's script, title, footage or thumbnail.
- In the message to Henry, name the source video (title and link) whose topic was followed.
- Factual claims are checked with web search first; no invented facts.
- First line is the hook: a question or a surprising promise in under 2 seconds.
- End with a question that invites comments.
- Do not repeat a topic listed in `trends/made.md` on the trends-data branch.
