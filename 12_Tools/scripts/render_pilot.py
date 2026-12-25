#!/usr/bin/env python3
"""
render_pilot.py — renders PILOT 001 frames and pipes them to ffmpeg (1920x1080, 30fps).

Reads `renders/audio/timeline.json` (written by build_audio.py) so the picture is cut
to the actual voice-over, not to a guess.

Design system (from 06_Style_Skill §1):
  bg      #0A0A0B      text #FFFFFF
  danger  #C8321E      power #7FD4FF
  grain 0.035 · vignette 0.55 · max 3 colours on screen

usage: python3 12_Tools/scripts/render_pilot.py [--probe 3.0,45,120]
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROJ = os.path.join(ROOT, "09_Projects", "pilot-90-second-rule")
ASSETS = os.path.join(ROOT, "07_Assets", "Live_Clips")
OUT = os.path.join(PROJ, "renders")
FF = subprocess.check_output(["python3", "-c", "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"]).decode().strip()

BG = (10, 10, 11)
WHITE = (255, 255, 255)
DANGER = (200, 50, 30)
POWER = (127, 212, 255)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=True):
    return ImageFont.truetype(FB if bold else FR, size)


# --------------------------------------------------------------------------- post
def vignette_mask(strength=0.55):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H / 2
    d = np.sqrt(((x - cx) / cx) ** 2 + ((y - cy) / cy) ** 2) / math.sqrt(2)
    return (1.0 - strength * np.clip(d * 1.35, 0, 1) ** 1.6)[..., None]


VIG = vignette_mask()
RNG = np.random.default_rng(11)
# grain is generated at half resolution and upscaled: 4x cheaper and compresses far better
NH, NW = H // 2, W // 2
NOISE = [np.repeat(np.repeat(RNG.standard_normal((NH, NW, 1)).astype(np.float32), 2, axis=0), 2, axis=1)
         for _ in range(4)]


def post(img: Image.Image, frame_idx: int, grain=0.024, contrast=1.06, sat=0.92,
         tint=(1.0, 1.0, 1.02)) -> Image.Image:
    a = np.asarray(img)                                     # uint8 RGB
    a = cv2.convertScaleAbs(a, alpha=contrast, beta=(1 - contrast) * 127.5)
    if sat != 1.0:
        hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
        hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=sat)
        a = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    f = a.astype(np.float32)
    f *= VIG
    if tint != (1.0, 1.0, 1.0):
        f *= np.array(tint, dtype=np.float32)
    f += NOISE[(frame_idx // 2) % len(NOISE)] * (grain * 255)
    np.clip(f, 0, 255, out=f)
    return Image.fromarray(f.astype(np.uint8))


# --------------------------------------------------------------------------- canvas
def canvas(with_grid=True) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    if with_grid:
        d = ImageDraw.Draw(img)
        for x in range(0, W, 120):
            d.line([(x, 0), (x, H)], fill=(255, 255, 255, 4))
        for y in range(0, H, 120):
            d.line([(0, y), (W, y)], fill=(255, 255, 255, 4))
    return img


IMG_CACHE: dict[str, np.ndarray] = {}
BLUR_CACHE: dict[str, np.ndarray] = {}

# radial mask: sharp centre, soft edges — blends a blurred "background" layer under the
# sharp foreground, which reads as parallax even from a single still
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_rr = np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)
PARALLAX_MASK = np.clip(1.25 - 0.9 * _rr, 0, 1)[..., None].astype(np.float32)


def base_image(name: str, blur: bool = False) -> np.ndarray:
    cache = BLUR_CACHE if blur else IMG_CACHE
    if name not in cache:
        im = cv2.cvtColor(cv2.imread(os.path.join(ASSETS, name)), cv2.COLOR_BGR2RGB)
        bh, bw = int(H * 1.18), int(W * 1.18)
        sh, sw = im.shape[:2]
        scale = max(bw / sw, bh / sh)
        im = cv2.resize(im, (max(bw, int(sw * scale)), max(bh, int(sh * scale))),
                        interpolation=cv2.INTER_AREA)
        if blur:
            im = cv2.GaussianBlur(im, (0, 0), 14)
        cache[name] = im
    return cache[name]


def _crop(base: np.ndarray, z: float, cx_off: float, cy_off: float) -> np.ndarray:
    bh, bw = base.shape[:2]
    cw, ch = bw / z, bh / z
    cx = bw / 2 + cx_off * bw
    cy = bh / 2 + cy_off * bh
    x0 = int(min(max(0.0, cx - cw / 2), bw - cw))
    y0 = int(min(max(0.0, cy - ch / 2), bh - ch))
    return base[y0:y0 + int(ch), x0:x0 + int(cw)]


def ken_burns(name: str, p: float, z0=1.0, z1=1.06, dx=0.0, dy=0.0,
              rot=0.0, parallax=False) -> Image.Image:
    z = z0 + (z1 - z0) * p
    ox = dx * (p - 0.5)
    oy = dy * (p - 0.5)
    fg = cv2.resize(_crop(base_image(name), z, ox, oy), (W, H), interpolation=cv2.INTER_LINEAR)
    if parallax:
        bg = cv2.resize(_crop(base_image(name, blur=True), z * 0.94, -ox * 0.4, -oy * 0.4),
                        (W, H), interpolation=cv2.INTER_LINEAR)
        f = fg.astype(np.float32)
        out = bg.astype(np.float32)
        out += (f - out) * PARALLAX_MASK
        fg = out.astype(np.uint8)
    if rot:
        M = cv2.getRotationMatrix2D((W / 2, H / 2), rot * p, 1.0)
        fg = cv2.warpAffine(fg, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return Image.fromarray(fg)


# --------------------------------------------------------------------------- text
def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


_TXT_CACHE: dict = {}


def _text_layer(lines, size, color, y, alpha, spacing, x):
    key = (tuple(lines), size, color, y, alpha, spacing, x)
    hit = _TXT_CACHE.get(key)
    if hit is not None:
        return hit
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(size)
    total_h = int(size * spacing * len(lines))
    y0 = int(H * y - total_h / 2)
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        d.text((int(W * x - w / 2), y0 + i * size * spacing), ln, font=f,
               fill=color + (int(255 * alpha),))
    if len(_TXT_CACHE) > 40:          # each entry is ~8MB at 1080p — keep the cache tiny
        _TXT_CACHE.clear()
    _TXT_CACHE[key] = layer
    return layer


def put_text(img, lines, size=110, color=WHITE, y=0.5, alpha=1.0, tracking=1.0,
             align="center", spacing=1.25, char_progress=None, x=0.5):
    if char_progress is None:
        alpha = round(alpha * 20) / 20
        layer = _text_layer(tuple(lines), size, color, y, alpha, spacing, x)
        out = img.copy()
        out.paste(layer, (0, 0), layer)
        return out
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(size)
    total_h = int(size * spacing * len(lines))
    y0 = int(H * y - total_h / 2)
    for i, ln in enumerate(lines):
        txt = ln
        if char_progress is not None:
            total = sum(len(l) for l in lines)
            upto = int(char_progress * total)
            before = sum(len(l) for l in lines[:i])
            n = max(0, min(len(ln), upto - before))
            txt = ln[:n]
            if not txt:
                continue
        w = d.textlength(txt, font=f)
        xx = int(W * x - w / 2) if align == "center" else int(W * x)
        d.text((xx, y0 + i * size * spacing), txt, font=f,
               fill=color + (int(255 * alpha),))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def caption(img, text, progress, accent=POWER):
    """lower-left caption with a growing accent rule."""
    if progress <= 0:
        return img
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font(46)
    x0, y0 = int(W * 0.08), int(H * 0.80)
    a = int(255 * min(1.0, progress * 3))
    d.text((x0, y0), text, font=f, fill=WHITE + (a,))
    rule_w = int(240 * min(1.0, progress * 2.2))
    d.line([(x0, y0 + 74), (x0 + rule_w, y0 + 74)], fill=accent + (a,), width=5)
    out = img.copy()
    out.paste(layer, (0, 0), layer)
    return out


# --------------------------------------------------------------------------- motion pieces
def m_chart(p, label):
    img = canvas()
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 240, 760, W - 240, 300
    d.line([(x0, y0), (x1, y0)], fill=(255, 255, 255, 40), width=2)
    d.line([(x0, y0), (x0, y1)], fill=(255, 255, 255, 40), width=2)
    n = 120
    pts = []
    for i in range(n):
        t = i / (n - 1)
        v = math.exp(-((t - 0.42) ** 2) / 0.018)          # the predicted "wave"
        pts.append((x0 + t * (x1 - x0), y0 - v * (y0 - y1) * 0.9))
    k = max(2, int(p * n))
    d.line(pts[:k], fill=DANGER, width=6, joint="curve")
    img = put_text(img, [label], size=74, y=0.16, alpha=min(1, p * 4))
    return img


def m_halflife(p, label):
    img = canvas()
    d = ImageDraw.Draw(img)
    x0, y0, x1 = 300, 780, W - 300
    n = 140
    k = max(2, int(p * n))
    pts = [(x0 + i / (n - 1) * (x1 - x0),
            y0 - 430 * math.exp(-3.0 * (i / (n - 1)))) for i in range(k)]
    d.line(pts, fill=POWER, width=7, joint="curve")
    for i in range(k - 1):                                 # glow under the curve
        d.line([(pts[i][0], pts[i][1]), (pts[i][0], y0)], fill=(127, 212, 255, 14), width=3)
    img = put_text(img, [label], size=70, y=0.14, alpha=min(1, p * 3))
    img = put_text(img, [f"{max(0, 90 - int(p * 90))}"], size=200, y=0.62, alpha=0.9, color=POWER)
    return img


def m_ring(p, label):
    img = canvas()
    d = ImageDraw.Draw(img)
    cx, cy, r = W // 2, H // 2, 300
    d.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=(255, 255, 255, 30), width=12)
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * (1 - p), fill=DANGER, width=12)
    img = put_text(img, [label], size=132, y=0.5, alpha=1.0)
    return img


def m_table(p, label):
    img = canvas()
    d = ImageDraw.Draw(img)
    rows = 7
    x0, y0, x1 = 420, 300, W - 420
    for i in range(rows):
        y = y0 + i * 78
        d.line([(x0, y), (x1, y)], fill=(255, 255, 255, 34), width=2)
        local = min(1.0, max(0.0, p * rows - i))
        if local > 0:
            d.line([(x0, y), (x0 + (x1 - x0) * local * 0.62, y)], fill=POWER, width=6)
            d.text((x1 - 60, y - 46), "✓", font=font(46), fill=(127, 212, 255, int(255 * local)))
    img = put_text(img, ["DAY 1 — 7"], size=54, y=0.12, color=(255, 255, 255), alpha=0.75)
    img = put_text(img, [label], size=76, y=0.90, alpha=min(1, p * 3))
    return img


def m_counter(p, label):
    day = 1 + int(p * 6.999)
    img = canvas()
    col = tuple(int(a + (b - a) * p) for a, b in zip(DANGER, POWER))
    img = put_text(img, [f"{day}/7"], size=300, y=0.46, color=col)
    img = put_text(img, [label], size=64, y=0.80, alpha=0.9)
    return img


def m_shadows(p, label):
    """two silhouettes: one walks, one stays. Lit backdrop so the silhouettes read."""
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top = np.array([11, 13, 16], dtype=np.float32)
    bot = np.array([26, 31, 38], dtype=np.float32)
    grad = (top + (bot - top) * y) * np.ones((1, W, 1), dtype=np.float32)
    img = Image.fromarray(grad.astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    # light pool on the floor
    for i, r in enumerate(range(1000, 120, -60)):
        a = int(9 + i * 1.6)
        d.ellipse([W // 2 - r, 780 - r // 4, W // 2 + r, 780 + r // 4], fill=(120, 150, 190, a))
    d.line([(0, 872), (W, 872)], fill=(190, 205, 225, 70), width=3)
    walk_x = int(-200 + p * (W + 400))
    stay_x = int(W * 0.66)
    for cx in (stay_x, walk_x):
        top_y = 872 - 470
        body = [(cx - 58, 872), (cx - 66, top_y + 120), (cx - 46, top_y + 78),
                (cx - 18, top_y + 62), (cx + 18, top_y + 62), (cx + 46, top_y + 78),
                (cx + 66, top_y + 120), (cx + 58, 872)]
        d.polygon(body, fill=(4, 5, 7, 255))
        d.ellipse([cx - 46, top_y - 6, cx + 46, top_y + 86], fill=(4, 5, 7, 255))
        d.line([(cx - 44, top_y + 74), (cx + 44, top_y + 74)], fill=(120, 150, 190, 40), width=3)
    img = put_text(img, [label], size=58, y=0.13, alpha=0.8)
    return img


def m_vote(p, label):
    img = canvas()
    on = int(p * 6) % 2 == 0
    img = put_text(img, ["VOTE 1" if on else "VOTE 0"], size=190,
                   color=POWER if on else DANGER, y=0.45)
    img = put_text(img, [label], size=58, y=0.78, alpha=0.8)
    return img


def m_scale(p, label):
    img = canvas()
    d = ImageDraw.Draw(img)
    size = 420 * (1 - 0.82 * p)
    cx, cy = W // 2, int(H * 0.46)
    d.rectangle([cx - size / 2, cy - size / 2, cx + size / 2, cy + size / 2],
                outline=DANGER, width=6)
    d.text((cx - 40, cy - 40), "TASK", font=font(40), fill=(255, 255, 255, 120))
    img = put_text(img, [label], size=90, y=0.86, alpha=min(1, p * 3))
    return img


def step_card(title, sub):
    img = canvas()
    d = ImageDraw.Draw(img)
    d.rectangle([int(W * 0.08), int(H * 0.36), int(W * 0.08) + 8, int(H * 0.64)], fill=DANGER)
    img = put_text(img, [title], size=150, y=0.44, x=0.56)
    img = put_text(img, [sub], size=62, y=0.60, x=0.56, color=(255, 255, 255))
    return img


def endcard(p):
    img = canvas(with_grid=False)
    d = ImageDraw.Draw(img)
    img = put_text(img, ["START THE LOG", "TONIGHT"], size=118, y=0.40)
    pulse = 0.5 + 0.5 * math.sin(p * 2 * math.pi * 1.4)
    w, h = 520, 118
    x0, y0 = (W - w) // 2, int(H * 0.66)
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=tuple(int(c * (0.55 + 0.45 * pulse)) for c in WHITE), width=4)
    img = put_text(img, ["SUBSCRIBE"], size=56, y=0.715, color=(255, 255, 255))
    img = put_text(img, ["pilot 001 · relentx style skill v0.2"], size=30, y=0.92, alpha=0.35)
    return img


# --------------------------------------------------------------------------- shot list
def S(kind, weight, **kw):
    return {"kind": kind, "w": weight, **kw}


SHOTS = {
    "hook": [
        S("img", 0.62, img="L01_door_handle.jpg", z=(1.0, 1.07), dx=0.02,
          rot=0.4, parallax=True, countdown=True),
        S("img", 0.38, img="L02_eye_macro.jpg", z=(1.06, 1.0), dy=-0.02),
    ],
    "diagnose": [
        S("motion", 0.50, fn="chart", label="PREDICTION ≠ TRUTH"),
        S("type", 0.50, lines=["IT LIES TO", "KEEP YOU STILL"]),
    ],
    "promise": [
        S("motion", 0.32, fn="ring", label="90"),
        S("img", 0.36, img="L04_clock_941.jpg", z=(1.0, 1.09), caption="NINETY SECONDS"),
        S("type", 0.32, lines=["TAKE IT"], size=150),
    ],
    "step1": [
        S("step", 0.10, title="STEP ONE", sub="THE WINDOW"),
        S("img", 0.26, img="L04_clock_941.jpg", z=(1.09, 1.0), caption="LOOK AT THE CLOCK"),
        S("motion", 0.30, fn="halflife", label="DREAD HAS A HALF-LIFE"),
        S("type", 0.13, lines=["9:41"], size=200),
        S("type", 0.21, lines=["A FEELING CANNOT", "ARGUE WITH A NUMBER"], size=84),
    ],
    "step2": [
        S("step", 0.10, title="STEP TWO", sub="SHRINK THE TASK"),
        S("img", 0.28, img="L06_one_shoe.jpg", z=(1.0, 1.08), dx=-0.03,
          rot=0.4, parallax=True, caption="ONE SHOE"),
        S("img", 0.24, img="L10_notebook_pen.jpg", z=(1.06, 1.0), caption="ONE FILE"),
        S("motion", 0.18, fn="scale", label="SHRINK IT"),
        S("type", 0.20, lines=["THE SIZE", "WAS THE ENEMY"], size=96),
    ],
    "step3": [
        S("step", 0.11, title="STEP THREE", sub="THE MIRROR"),
        S("img", 0.33, img="L08_mirror_hero.jpg", z=(1.0, 1.05), caption="TEN SECONDS"),
        S("type", 0.22, lines=["IS THIS", "THE VERSION?"], size=120),
        S("img", 0.34, img="L01_door_handle.jpg", z=(1.10, 1.0), dx=-0.02, caption="JUST EXIT"),
    ],
    "step4": [
        S("step", 0.11, title="STEP FOUR", sub="THE LOG"),
        S("img", 0.30, img="L10_notebook_pen.jpg", z=(1.0, 1.07), caption="START TONIGHT"),
        S("motion", 0.33, fn="table", label="MEASURED, NOT FELT"),
        S("motion", 0.26, fn="counter", label="PROOF"),
    ],
    "step5": [
        S("step", 0.10, title="STEP FIVE", sub="IDENTITY"),
        S("motion", 0.32, fn="shadows", label="ONE OF THEM MOVES"),
        S("motion", 0.28, fn="vote", label="EVERY TIME YOU WAIT IT OUT"),
        S("img", 0.30, img="L11_corridor.jpg", z=(1.0, 1.08), dx=0.02,
          rot=-0.4, parallax=True, caption="NO THIRD OPTION"),
    ],
    "close": [
        S("type", 0.16, lines=["IT DIES TODAY"], size=132),
        S("img", 0.36, img="L12_door_open.jpg", z=(1.0, 1.10), dy=-0.02,
          rot=0.4, parallax=True, caption="DO THE SMALL THING"),
        S("endcard", 0.48),
    ],
}

MOTION_FN = {"chart": m_chart, "halflife": m_halflife, "ring": m_ring, "table": m_table,
             "counter": m_counter, "shadows": m_shadows, "vote": m_vote, "scale": m_scale}


def schedule(timeline):
    """expand sections into absolute shot timings."""
    plan = []
    for sec in timeline:
        shots = SHOTS[sec["key"]]
        total_w = sum(s["w"] for s in shots)
        t = sec["start"]
        for s in shots:
            d = sec["dur"] * s["w"] / total_w
            plan.append({**s, "t0": t, "t1": t + d, "dur": d})
            t += d
    return plan


def render_shot(shot, p, frame_idx, t):
    kind = shot["kind"]
    if kind == "img":
        img = ken_burns(shot["img"], p, *shot.get("z", (1.0, 1.05)),
                        dx=shot.get("dx", 0.0), dy=shot.get("dy", 0.0),
                        rot=shot.get("rot", 0.0), parallax=shot.get("parallax", False))
        if shot.get("countdown"):
            n = int(round(90 * (1 - p)))
            img = put_text(img, [f"{n:02d}"], size=200, y=0.22, x=0.885,
                           color=POWER, alpha=0.95)
        if shot.get("caption"):
            img = caption(img, shot["caption"], p)
        return img
    if kind == "type":
        fade = min(1.0, p * 3.5)
        return put_text(canvas(), shot["lines"], size=shot.get("size", 110), alpha=fade)
    if kind == "step":
        return step_card(shot["title"], shot["sub"])
    if kind == "motion":
        return MOTION_FN[shot["fn"]](p, shot["label"])
    if kind == "endcard":
        return endcard(p)
    raise ValueError(kind)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", default="", help="comma separated seconds to dump PNG stills")
    ap.add_argument("--out", default=os.path.join(OUT, "pilot001_final.mp4"))
    ap.add_argument("--probe-only", action="store_true", help="dump stills and exit")
    a = ap.parse_args()

    tl = json.load(open(os.path.join(OUT, "audio", "timeline.json")))
    plan = schedule(tl["sections"])
    total = tl["total"]
    n_frames = int(total * FPS)
    os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)

    probes = [float(x) for x in a.probe.split(",") if x.strip()]
    probe_map = {int(round(x * FPS)): x for x in probes}

    if a.probe_only:
        for t in probes:
            f = int(round(t * FPS))
            si2 = 0
            while si2 < len(plan) - 1 and t >= plan[si2]["t1"]:
                si2 += 1
            shot = plan[si2]
            p = min(1.0, max(0.0, (t - shot["t0"]) / max(1e-6, shot["dur"])))
            img = post(render_shot(shot, p, f, t), f)
            img.save(os.path.join(OUT, "stills", f"still_{t:07.2f}.png"))
            print(f"still {t:7.2f}s  kind={shot['kind']:<8} {shot.get('img', shot.get('fn',''))}")
        return

    cmd = [FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", os.path.join(OUT, "audio", "pilot001_master.wav"),
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "26",
           "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", a.out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    si = 0
    for f in range(n_frames):
        t = f / FPS
        while si < len(plan) - 1 and t >= plan[si]["t1"]:
            si += 1
        shot = plan[si]
        p = min(1.0, max(0.0, (t - shot["t0"]) / max(1e-6, shot["dur"])))
        img = render_shot(shot, p, f, t)
        img = post(img, f)
        if f in probe_map:
            img.save(os.path.join(OUT, "stills", f"still_{probe_map[f]:07.2f}.png"))
        proc.stdin.write(img.tobytes())
        if f % 300 == 0:
            print(f"  frame {f}/{n_frames} ({t:6.1f}s) shot={shot['kind']}", flush=True)
    proc.stdin.close()
    proc.wait()
    print("rendered ->", a.out)


if __name__ == "__main__":
    main()
