"""Make a 1080x1920 thumbnail (JPG) for a hobby-channel Short rendered with make_countdown.py.

Usage:  python3 make_hobby_thumb.py spec.json picture.png out.jpg
  picture.png: one of the scene pictures (usually the hook picture, i00.png, kept with "keep_images_to")
Spec field (optional; sensible defaults come from the first scene):
  "thumbnail": {"title": "Why is there a hole?", "accent": ["hole?"], "badge": "WHY?",
                "color": "sky", "pose": "shock"}
The big title sits in the upper part, Juni stands big at the bottom, all inside the Shorts safe area.
"""
import os, sys, json
from PIL import Image, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_countdown import W, H, COLORS, text_img, wrap, badge_img  # noqa: E402


def main(spec_path, pic_path, out_path):
    spec = json.load(open(spec_path))
    s0 = spec["scenes"][0]
    th = spec.get("thumbnail", {})
    title = th.get("title", s0.get("title", ""))
    accent = [a.lower() for a in th.get("accent", [])]
    badge = th.get("badge", s0.get("badge", ""))
    color = COLORS.get(th.get("color", s0.get("color", "yellow")), COLORS["yellow"])
    pose = th.get("pose", "shock")

    # background: the scene picture, cover-cropped, a little darker for contrast
    pic = Image.open(pic_path).convert("RGB")
    s = max(W / pic.width, H / pic.height)
    pic = pic.resize((round(pic.width * s), round(pic.height * s)), Image.LANCZOS)
    x, y = (pic.width - W) // 2, (pic.height - H) // 2
    bg = pic.crop((x, y, x + W, y + H))
    bg = ImageEnhance.Brightness(bg).enhance(0.8).convert("RGBA")
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for yy in range(0, 900):  # darker band behind the title
        a = int(150 * (1 - yy / 900))
        shade.paste((0, 0, 0, a), (0, yy, W, yy + 1))
    bg.alpha_composite(shade)

    cx = 500  # keep left of the Shorts buttons
    yy = 180
    if badge:
        b = badge_img(badge, color)
        b = b.resize((int(b.width * 1.3), int(b.height * 1.3)), Image.LANCZOS)
        bg.alpha_composite(b, (cx - b.width // 2, yy)); yy += b.height + 30
    words = title.upper().split()
    size = 150
    lines = wrap(words, size, 860)
    while len(lines) > 3 and size > 100:
        size -= 10; lines = wrap(words, size, 860)
    cols = [[color + (255,) if w.lower().strip("?!.,") in [a.strip("?!.,") for a in accent] else (255, 255, 255, 255)
             for w in ln] for ln in lines]
    t = text_img(lines, size, (255, 255, 255), stroke=16, colors=cols)
    bg.alpha_composite(t, (cx - t.width // 2, yy))

    # Juni, big, standing at the bottom
    layer = os.path.join(HERE, "mascot", f"{pose}_mouth.png")
    if not os.path.exists(layer): layer = os.path.join(HERE, "mascot", f"{pose}_base.png")
    m = Image.open(layer).convert("RGBA")
    mh, feet = 760, 1800
    m = m.resize((int(m.width * mh / m.height), mh), Image.LANCZOS)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow = Image.new("RGBA", m.size, (0, 0, 0, 110)); shadow.putalpha(m.getchannel("A").point(lambda v: v * 110 // 255))
    sh.alpha_composite(shadow, (cx - m.width // 2 + 14, feet - mh + 14))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    bg.alpha_composite(m, (cx - m.width // 2, feet - mh))
    bg.convert("RGB").save(out_path, quality=90)
    print(json.dumps({"thumb": out_path}))


if __name__ == "__main__":
    main(*sys.argv[1:4])
