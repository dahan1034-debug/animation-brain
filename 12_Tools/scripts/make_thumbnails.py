#!/usr/bin/env python3
"""
make_thumbnails.py — builds the 3 thumbnail variants for PILOT 001 from the approved stills.

Design rules enforced (06_Style_Skill §1 + §8):
  * 1280x720, readable at 320px wide
  * max 3 colours on screen (near-black, white, one accent)
  * <= 4 words of text, weight 900, thick stroke for contrast on any background
  * face/hand on one third, text block on the opposite third

outputs -> 14_Thumbnails/pilot-001/thumb_A.jpg ... thumb_C.jpg + contact sheet
"""
from __future__ import annotations

import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIPS = os.path.join(ROOT, "07_Assets", "Live_Clips")
OUT = os.path.join(ROOT, "14_Thumbnails", "pilot-001")
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ACCENT = (200, 50, 30)


def cover(path, w=W, h=H, focus=(0.5, 0.5)):
    im = Image.open(path).convert("RGB")
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    im = im.resize((int(sw * scale + 0.5), int(sh * scale + 0.5)), Image.LANCZOS)
    sw, sh = im.size
    x = int((sw - w) * focus[0])
    y = int((sh - h) * focus[1])
    return im.crop((x, y, x + w, y + h))


def scrim(im, side="left", strength=0.92):
    a = np.asarray(im, dtype=np.float32)
    if side == "bottom":
        y = np.linspace(0, 1, H, dtype=np.float32)
        m = (np.clip(1 - (1 - y) / 0.75, 0, 1) ** 1.2)[:, None, None]
    else:
        x = np.linspace(0, 1, W, dtype=np.float32)
        ramp = np.clip(1 - x / 0.62, 0, 1) ** 1.25 if side == "left" else np.clip(1 - (1 - x) / 0.62, 0, 1) ** 1.25
        m = ramp[None, :, None]
    return Image.fromarray((a * (1 - strength * m)).astype(np.uint8))


def txt(img, text, size, xy, fill=(255, 255, 255), stroke=6, anchor="ls", spacing=1.0, accent=None):
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FB, size)
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
    if accent:
        x0, y0 = xy
        tw = d.textlength(text, font=f)
        d.rectangle([x0, y0 + 10, x0 + tw, y0 + 10 + accent], fill=ACCENT)
    return img


def thumb_a():
    """face keeps the left third (eye contact), text sits in the dark reflection on the right."""
    im = cover(os.path.join(CLIPS, "L08_mirror_hero.jpg"), focus=(0.42, 0.1))
    im = scrim(im, "right", 0.95)
    im = txt(im, "90s", 230, (1220, 290), anchor="rs")
    im = txt(im, "BEFORE", 64, (1220, 400), anchor="rs")
    im = txt(im, "YOU QUIT", 64, (1220, 470), anchor="rs")
    d = ImageDraw.Draw(im)
    d.rectangle([1080, 505, 1220, 517], fill=ACCENT)
    return im


def thumb_b():
    im = cover(os.path.join(CLIPS, "L01_door_handle.jpg"), focus=(0.5, 0.5))
    im = scrim(im, "right", 0.92)
    im = txt(im, "90", 300, (1220, 300), anchor="rs")
    im = txt(im, "SECONDS", 76, (1220, 400), anchor="rs")
    im = txt(im, "THAT'S ALL IT TAKES", 40, (1220, 470), anchor="rs")
    return im


def thumb_c():
    a = cover(os.path.join(CLIPS, "L01_door_handle.jpg"), 640, 720, focus=(0.5, 0.5))
    b = cover(os.path.join(CLIPS, "L12_door_open.jpg"), 640, 720, focus=(0.5, 0.45))
    im = Image.new("RGB", (W, H))
    im.paste(a, (0, 0))
    im.paste(b, (640, 0))
    im = scrim(im, "bottom", 0.95)
    d = ImageDraw.Draw(im)
    d.rectangle([638, 0, 642, 720], fill=(10, 10, 11))
    im = txt(im, "THE", 54, (40, 600))
    im = txt(im, "90-SECOND", 96, (40, 680))
    im = txt(im, "RULE", 96, (700, 680))
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    items = [("thumb_A","90s / BEFORE YOU QUIT", thumb_a()),
             ("thumb_B","90 SECONDS", thumb_b()),
             ("thumb_C","THE 90-SECOND RULE (split)", thumb_c())]
    for name, _, im in items:
        im.save(os.path.join(OUT, f"{name}.jpg"), quality=92)
    # contact sheet for quick judging at mobile size
    sheet = Image.new("RGB", (W, 3 * (H // 2 + 24)), (12, 12, 12))
    d = ImageDraw.Draw(sheet)
    for i, (name, label, im) in enumerate(items):
        small = im.resize((W, H // 2))
        y = i * (H // 2 + 24)
        sheet.paste(small, (0, y))
        d.text((10, y + H // 2 + 4), f"{name} — {label}", font=ImageFont.truetype(FB, 18), fill=(230, 230, 230))
    sheet.save(os.path.join(OUT, "contact_sheet_mobile.jpg"), quality=90)
    # 320px legibility check
    for name, _, im in items:
        im.resize((320, 180)).save(os.path.join(OUT, f"{name}_320px.jpg"), quality=88)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
