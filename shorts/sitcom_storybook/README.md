# Daily sitcom Shorts, storybook style (vertical)

Henry chose this look on 2026-12-26: warm children's storybook pictures (soft gouache and watercolor
texture, dark brown outlines, bright colors, paper grain) for the story, and the notebook-doodle page
for the research fact. It is the style of Episode 2 ("I never wrote this!"), saved as
`refs/style_ep2.png`.

The `henry-gradey-sitcom` skill gives the comedy formula, the script rules, voices (`rec.py`), timing
(`aud.py`), sound (`mix.py`) and filming. This folder replaces its drawing: scene pictures come from
Gemini, and the engine here is already set up for 1080x1920.

## Characters (always send these as references)

- `refs/henry.png` Henry: fluffy brown hair, big round eyes, navy sweater over a light blue collar, gray trousers.
- `refs/gradey.png` Gradey: boxy red robot, cream screen face with round gold glasses, blue bow tie, chest display.
- `refs/mia.png` Mia: student, orange hair in two buns, freckles, mustard yellow hoodie, jeans.
- `refs/style_ep2.png` the style reference.

## Steps

1. `bash <skill>/scripts/setup.sh WORK`, then copy every file of this folder over it
   (`cp shorts/sitcom_storybook/*.{js,py,sh} WORK/`). Write `episode.py` (see `example/`).
2. Record with `rec.py` and time with `aud.py` as the skill says. Under 60 s.
3. Pictures: write `scenes.json` like `example/scenes.json` (up to 16 prompts, one per shot, each with the
   right character refs plus `refs/ep2.png`; prompt ends with the framing sentence: top quarter and bottom
   fifth calm, faces between 30 and 65 percent of the height, no text anywhere). Run
   `python3 shorts/sitcom_storybook/img.py scenes.json WORK/img_raw` and copy the PNGs to `WORK/img/`.
   Look at all of them; remake (one-prompt request) any with extra characters, wrong design, broken
   hands or text.
4. Mouth and eyes (Henry chose this on 2026-12-26): for every shot where a character speaks, run
   `python3 shorts/sitcom_storybook/make_variants.py WORK/img <numbers>`. Look at a crop of each face
   (still, mouth open, eyes closed) and delete any variant that changed the character. In scenes.js list
   those numbers in `ANIM` and pass the speaker to `pic(i,t0,dx,'H'|'G'|'M')` or `card(i,fy,'M')`: the
   mouth opens when that speaker's voice is loud, and the eyes blink about every 3 seconds.
5. `scenes.js`: see `example/scenes.js`. `pic(i,t0)` draws picture i full screen with a slow zoom,
   `card(i)` puts it inside the confessional frame (`frz`), `note()` pops a paper card, `big()` words go
   at about y 1170 to 1310 (over the body, not the face). The fact scenes stay code-drawn on the notebook
   page (`page()`, `star()`), with Henry's face in a small circle. Set the count in `IMGP` to the number
   of pictures.
6. `bash mk.sh`, `python3 shot.py` (check stills), `python3 mix.py`, `python3 film.py`, `thumb.py`.

Captions: 80 px; a long caption is split into two balanced lines, never shrunk (core.js).
