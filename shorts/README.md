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

## Pose catalog (`poses/poseNN.png`)

| # | Pose | Good for |
|---|------|----------|
| 1 | Worried, hand on head, crouching | the hook, a problem, a surprising or alarming fact |
| 2 | Arms crossed in an X, frowning | a ban, "no", something blocked or refused |
| 3 | Smiling with notebook and pencil | a plan, redesign, practical tips |
| 4 | Kneeling, fitting puzzle pieces | basics, how something works, a big question |
| 5 | Eyes closed, hand on head, holding books | stress, overload, burnout |
| 6 | Holding a stopwatch, palm up | time, deadlines, "here's the catch" |
| 7 | Looking through a telescope with a blueprint | research, the future, looking ahead |
| 8 | Pointing up next to a light bulb | an idea, a solution, a teacher takeaway |
| 9 | Pointing at a goal checklist | goals, steps, a checklist for students |
| 10 | Hand on heart holding a diploma | values, integrity, a sincere closing |

## Daily script structure

1. Hook: the news in one punchy sentence (pose 1 or another attention pose).
2. What happened: the key facts from the story.
3. Why it matters or the catch.
4. The question it raises for schools.
5. Takeaway for teachers (and students), ending on an action.

Write every line in your own words. No quotations from the article, no invented facts:
use only what the news item and its source page say.
