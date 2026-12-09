# DayBrief Shorts

Daily ~40 to 55 second YouTube Short in Henry's "AI in the Classroom" series, made from one
education story in `web/news.json`. Rendered by `make_short.py` from a JSON spec.

## Setup (fresh machine)

    pip install --break-system-packages -q kokoro-onnx soundfile numpy pillow
    # ffmpeg must be on PATH. The Kokoro voice model (~330 MB) downloads itself from GitHub
    # releases into ~/.cache/kokoro on first run.

    python3 shorts/make_short.py spec.json out.mp4

Rendering takes about 2 to 3 minutes. The script prints a JSON line with the length and size.

## Spec format

```json
{
  "series": "AI IN THE CLASSROOM",
  "voice": "am_michael",
  "credit": "Source: Associated Press",
  "scenes": [
    {
      "line": "Narration for this scene (1 to 3 short sentences).",
      "kicker": "Short label above the headline",
      "headline": "On-screen headline, under 8 words",
      "accent": ["words", "to", "color"],
      "color": "coral | yellow | mint | sky | lilac",
      "pose": 3,
      "pills": [{"text": "Short keyword chip", "cue": "word in line when it appears"}],
      "pose_changes": [{"cue": "word in line", "pose": 8}]
    }
  ]
}
```

- 4 to 6 scenes. Total narration about 100 to 125 words so the video stays under 60 seconds
  (the script speeds the voice up slightly if needed and warns past 59.5 s).
- `pills` (0 to 3 per scene) and `pose_changes` are optional. A `cue` is a word or phrase that
  appears in that scene's `line`.
- Use a different `color` for each scene, and vary the poses.
- Pronunciation fixes live in `PRON` in `make_short.py` ("pedagogy" is said peda-GO-jee).

## Look

The default is the light theme (soft off-white page, navy text, deeper accent colours), which hides
any leftover white around the avatar cut-outs. Add `"theme": "dark"` to a spec for the original
dark look.

## Henry's own voice (Gemini TTS)

Henry's cloned voice is the default narration. A spec can name it explicitly:

    "tts": "gemini", "voice": "voice_vmu9msbal8bs", "fallback_voice": "am_michael"

Use `"tts": "kokoro"` (with a Kokoro voice such as `"voice": "am_michael"`) only for the standard voice.

- The daily cloud session cannot reach the Gemini API, so the script asks GitHub Actions
  instead: it pushes the narration to a new `tts/*` branch, the workflow
  `.github/workflows/gemini-voice.yml` makes the audio with the `GEMINI_API_KEY` repository secret
  (Settings > Secrets and variables > Actions) and pushes it back, and the script waits up to
  10 minutes for it. The workflow deletes older `tts/*` branches. If the Gemini API is reachable
  directly (`GEMINI_API_KEY` set locally, or a network secret), that is used first.
- Never put the key in this repository: it is public.
- Model: `gemini-3.8-flash-tts` (override with `"tts_model"`). One request per scene.
- If the key is missing or the API fails after 3 tries, the script warns and renders with the
  Kokoro `fallback_voice`, so the video is still made. The printed JSON has `"voice_used"`.
- Speed is kept natural; the audio is sped up (no pitch change) only if a Short would pass 59 s.

## Pose catalog (`poses/poseNN.png`)

59 poses of the same avatar, all standing. Pick the pose that matches what the narration says in
that scene; avoid using the same pose twice in one video. Poses listed in `poses/eyes.json` blink.

| # | Pose | Good for |
|---|------|----------|
| 2 | Arms crossed in an X, frowning | a ban, "no", something blocked or refused |
| 3 | Smiling with notebook and pencil | a plan, redesign, practical tips |
| 4 | Kneeling, fitting puzzle pieces | basics, how something works, putting pieces together |
| 5 | Eyes closed, hand on head, holding books | stress, overload, burnout |
| 6 | Holding a stopwatch, palm up | time, deadlines, "here's the catch" |
| 7 | Looking through a telescope with a blueprint | research, the future, looking ahead |
| 8 | Pointing up next to a light bulb | an idea, a solution |
| 9 | Pointing at a goal checklist | goals, steps, a checklist |
| 10 | Hand on heart holding a diploma | values, integrity, a sincere closing |
| 11 | Explaining, palm open to the side | explaining facts, "here's what happened" |
| 12 | Index finger raised | making a key point |
| 13 | Hand on chin, looking up | thinking it through, a question to consider |
| 14 | Hands by face, mouth open | surprising or shocking news |
| 15 | Thumbs up | good news, a recommendation |
| 16 | Holding a laptop, pointing at it | software, online tools, a new app or feature |
| 17 | Looking at a phone, worried | phones, social media, screen time, a worrying update |
| 18 | Holding a big question mark | an open question, confusion, uncertainty |
| 19 | Pointing at a flip-chart whiteboard | teaching, classroom practice, a lesson idea |
| 20 | Waving | hello or goodbye |
| 21 | Clapping | praise, a success story |
| 22 | Shrugging, palms up | nobody knows yet, mixed results |
| 23 | Presenting with both hands to the side | introducing a new tool, program or report |
| 24 | Pointing down | "follow for more", the closing call to action |
| 25 | Megaphone | an announcement, a launch, new policy |
| 26 | Holding a balance scale | pros and cons, fairness, regulation, law |
| 27 | Reading a book | research, literacy, reading, study findings |
| 28 | Magnifying glass over one eye | fact-checking, investigating, looking closer |
| 29 | Holding a tablet with a robot face | an AI tool, chatbot or assistant |
| 30 | Hand raised with fingers spread | listing points, counting, "a few things" |
| 31 | Arms open wide, smiling | welcome, the opening hook, "big news" |
| 32 | Arms folded, one eyebrow raised | skepticism, a claim to doubt |
| 33 | Palm out like a stop sign | a warning, risk, "wait" |
| 34 | Pointing at the viewer | "you", teachers, a call to action |
| 35 | Hand cupped to ear | listening, feedback, student voice |
| 36 | Finger on lips, "shh" | privacy, data, secrets |
| 37 | Grading papers with a red pen | grading, assessment, homework, teacher workload |
| 38 | Holding a calendar with a date circled | dates, deadlines, when a rule takes effect |
| 39 | Fist raised, cheering | a win, celebration |
| 40 | Hands on hips, confident | confidence, leadership, "we've got this" |
| 41 | Holding a newspaper | "today's news", the opening scene |
| 42 | Pointing up toward the headline | drawing attention to the on-screen text |
| 43 | Holding a coffee mug | a relaxed or morning take, quick update |
| 44 | Hand raised like a student | students asking, questions from class |
| 45 | Holding a globe | global or international news |
| 46 | Holding a graduation cap | higher education, universities, graduates |
| 47 | Holding a padlock, cautious | security, hacks, data breaches |
| 48 | Holding out a microphone | interviews, surveys, what people say |
| 49 | Shoulders slumped, disappointed | bad news, setbacks |
| 50 | Laughing, eyes closed | something funny or lighthearted |
| 51 | Card with a green check | a fact, "true", what works |
| 52 | Card with a red X | a myth, "false", what doesn't work |
| 53 | Pointing at a rising bar chart | data, statistics, survey results, growth |
| 54 | Facepalm, eyes closed | a mistake, a fail, embarrassment |
| 55 | Tugging collar, awkward smile | awkward or uncomfortable situations |
| 56 | Offering a handshake | partnerships, deals, collaboration |
| 57 | Slight bow, hand on chest, eyes closed | thanks, gratitude |
| 58 | Fingers crossed | hope, waiting for results |
| 59 | Walking toward the viewer | moving forward, next steps, progress |
| 60 | Holding a trophy | awards, achievements, top results |

## Daily script structure

1. Hook: the news in one punchy sentence (an attention pose such as 41, 31, 14 or 25).
2. What happened: the key facts from the story.
3. Why it matters or the catch.
4. The question it raises for schools.
5. Takeaway for teachers (and students), ending on an action.

Write every line in your own words. No quotations from the article, no invented facts:
use only what the news item and its source page say.

## Weekly 16:9 video ("This Week in AI and Education")

Set `"format": "landscape"` to render a 1920x1080 video. Differences from the Short:

- 12 to 25 scenes, about 4 to 6 minutes (550 to 800 narration words). There is no length cap.
- Per-scene `"number"` (for example "STORY 2") replaces the 01, 02 counter, and per-scene
  `"credit"` (for example "Source: Associated Press") shows that story's source at the bottom left.
- Add a `"thumbnail"` object to also write `<out>_thumb.jpg` (1280x720):
  `{"title": "4 to 6 words", "accent": ["word"], "color": "yellow", "pose": 41, "label": "WEEK OF DEC 5"}`.
- Structure: a welcome scene, then 2 to 4 scenes per story (what happened, why it matters, what
  teachers can do), then a closing scene with the week's big takeaway and pose 20 (waving) or 24.
- See `weekly_example_spec.json`. Rendering takes about 1 minute per minute of video.
