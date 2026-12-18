"""The editor. One JSON edit decision list (EDL) in, one 720x1280 30 fps H.264 mp4 out.

    scripts/taketwo run compose <edl.json> -o out/final.mp4 [--preview] [--overwrite]   # --preview renders 360x640 fast; an existing output gets a -2, -3 suffix unless --overwrite
    scripts/taketwo run compose validate <edl.json>                         # files, times, caption overlaps, safe zone
    scripts/taketwo run compose styles                                      # the caption and super styles with their numbers

Media paths in the EDL are relative to the EDL's directory. Fonts are installed filenames or absolute paths; an explicit missing font is an error. Times are seconds on the OUTPUT timeline.
`size` is the export size, at most 720x1280 in 9:16. `canvas` is an optional logical coordinate
system for old EDLs; the default is 1080x1920 so existing positions and font sizes keep their look.
The canvas is scaled to the export size. It does not request higher-resolution provider output.

Picture, raw PCM mix, dialogue evidence, measured two-pass master and final export
are cached by content in the project's
.cache/compose (or beside the EDL when outside a project). Re-run the same command
after a local failure: completed stages are hash-verified and reused. Caption-only
variants share the mix; audio-setting changes share built-in picture when source
files are unchanged. Custom drawers can depend on the whole EDL. JSON results include the
stage execution/reuse log and hash-bound audio evidence. Clip/layer dialogue may
retain camera ambience or source music. The encoded export is measured separately.
Digital silence passes through unchanged; failed loudness measurements stop delivery.
Set audio.loudnorm to null to disable normalization. Existing delivery naming and --overwrite are unchanged.
Custom drawers and raw grade filters must list all extra files they read in
`cache_dependencies`, relative to the EDL, including imported code, images, fonts
and LUTs. An explicit [] means no extra files. Without that inventory, picture is
rendered again while audio remains reusable. This cache never retries paid jobs.

{
  "size": [720, 1280], "canvas": [1080, 1920], "fps": 30, "duration": null,      # duration: optional override of the output length in seconds; unset = the spine's length
  "segments": [                       # the picture spine, played in order (a cut between each unless "transition")
    {"src": "clips/p0.mp4", "in": 0, "out": 5.2, "speed": 1.0, "fit": "cover|contain|blur-fill", "audio": "clip|mute|bed",
     "grade": "auto|subtle|neutral_punch|warm_cinematic|<raw ffmpeg filter>",   # HDR (HLG/PQ) sources are tone-mapped to SDR automatically
     "blur": [[1.0, 1.6]], "punch": [{"at": 1.2, "scale": 1.14, "width": 0.9}],
     "zoom": [{"from": 0, "to": 2.667, "scale": 1.5, "anchor": [0.85, 0], "ramp": 0}],   # a sustained reframe between two segment-local times: anchor 0..1 is where the crop window sits (x, y); ramp 0 = hard edges, so a window that starts and ends on cuts reads as its own camera setup (used to keep an empty tub out of a host shot, 2026-09-21)
     "transition": {"kind": "mix|fade|wipeleft|slideup|...", "seconds": 0.5}}      # xfade INTO this segment
  ],
  "layers": [                         # video on top of the spine: b-roll panes, keyed cutouts, picture in picture
    {"src": "broll/walk.mp4", "at": 6.0, "until": 13.0, "in": 0, "speed": 1.0, "fit": "cover", "audio": "mute",
     "layout": "full" | {"kind": "pane", "x": 0, "y": 0, "w": 1080, "h": 960} | {"kind": "pip", "x": 560, "y": 1180, "w": 480, "h": 640},
     "chroma": {"color": "0x00FF00", "similarity": 0.18, "blend": 0.08},
     "round": 40}                     # corner radius in canvas px for a pane or pip (an alpha mask on the layer; 0 = square, the default)
  ],
  "images": [                         # stills: inserts, screenshots, cards
    {"src": "shots/news.png", "at": 3.1, "until": 5.0, "layout": "full" | {"kind": "pane", ...} | {"kind": "card", "w": 900, "y": 820},
     "motion": "push-in|handheld|none", "fit": "contain|cover", "round": 28}
  ],
  "overlays": [                       # drawn elements; every kind takes at, until, position (top|head|low|centre|chest|topleft|lowerright|topright or [x, y])
    {"kind": "super", "lines": ["COMPANIES OWE YOU", "CLAIM UP TO $19,500"], "at": 0, "until": 5.4, "style": "red-card|white-card|black-bar", "position": "top"},
    {"kind": "caption", "text": "my chart is being sued", "highlight": ["sued"], "at": 0, "until": 1.4, "position": "low"},
    {"kind": "sticker", "emoji": "😤", "at": 2.2, "until": 4.5, "position": "centre", "size": 300},
    {"kind": "stamp", "text": "VERIFIED", "colour": "red|green|#hex", "at": 9.2, "until": 10},
    {"kind": "banner", "lines": ["NO SCREENSHOTS ALLOWED"], "icon": "logo.png", "at": 17, "until": 18.4},
    {"kind": "kinetic", "text": "IN A MINUTE", "colour": "red", "at": 9.3, "until": 10.5, "position": "lowerright"},
    {"kind": "tint", "colour": "red", "alpha": 56, "at": 16.6, "until": 18.2},
    {"kind": "xmark", "emoji": "⚖️", "at": 14, "until": 16, "position": "centre"},
    {"kind": "image", "file": "logo.png", "at": 8.5, "until": 9.4, "position": "chest", "width": 0.5},
    {"kind": "flash", "at": 4.5, "alpha": 235, "frames": 3},
    {"kind": "custom", "draw": "my_lower_third", "at": 3, "until": 6, "anything": "you like"}   # calls my_lower_third(frame, t, overlay, draw) from project-local draw.py (or EDL custom_module)
  ],
  # every overlay also takes "size", "colour", "radius", "rotate", "width", "font" where they apply; positions are names or [x, y] and are honoured as given
  "captions": {"words": "edit/words.json", "style": "pill-karaoke|box|stroke", "font": "TikTokSans-900.ttf", "size": 78, "accent": "#FFD60A",
               "brand_word": "", "brand_colour": "#B3EE97", "position": "low" | [x, y], "chunk": 3, "case": "lower|as-is|upper", "exclude": [[20.4, 26.2]],
               "gap": 0.6, "hold": 0.45,                          # words may carry break_before: true for agent-chosen phrase groups
               "position_windows": [{"from": 10.77, "to": 14.13, "position": [430, 1060]}],   # chunks that START inside a window take its position: a shot whose face sits under the default rail gets its own rail (2026-09-24)
                                         # chunk breaks at a silence >= gap; a chunk stays up to hold s after its last word
               "pill_alpha": 160, "inactive_alpha": 120, "tracking": 2.2, "box_alpha": 235, "pad": [26, 16], "radius": 18, "stroke": 0},   # every style number is a default you may change
  "audio": {"voice": [{"src": "voice/vo.mp3", "at": 0, "in": 0, "out": null, "speed": 1, "gain_db": 0, "fade_in": 0.03, "fade_out": 0.03}],
            "music": {"src": "music/bgm.mp3", "start": 18, "duck": true, "gain_db": -14, "fade_in": 1.2, "fade_out": 1.7, "highpass": 130, "until": 38.0,
                      "flatten": true, "duck_params": {"threshold": 0.03, "ratio": 4, "attack": 20, "release": 260}},
            "sfx": [{"src": "sfx/whoosh.mp3", "at": 4.5, "gain_db": -3}], "loudnorm": {"I": -14, "TP": -1, "LRA": 11}},
  "endcard": {"start": 38.0, "icon": "icon.png", "logo": "logo_dark.png", "button": "GET THE APP", "accent": "#1C7359", "bg": "#F0F3F9", "rings_y": 840, "logo_y": 1180, "button_y": 1420},
  "watermark": {"file": "logo_white.png", "dark_file": "logo_dark.png", "dark_from": 38.0, "position": "topright", "width": 330}
}

Order of operations (hard rules from video-use, kept): segments are cut and fitted per clip to exactly round(seconds x fps) frames
(a video stream shorter than its `out` holds its last frame; validate warns past 1.5 frames), so segment starts, layer, overlay and
caption times all live on one timeline that matches the picture; joined once; layers go
on next; every drawn element (images, overlays, captions, end card, watermark) is one PIL alpha pass burned LAST,
so captions are never hidden. Audio: 30 ms default fades at segment edges (voice fades are configurable), music ducked under the voice with a sidechain,
measured two-pass loudnorm at the end. Captions come from word timings on the output timeline (transcribe.py merge/shift), never
from estimates, and consecutive caption events at the same position never overlap. `validate` reports ERRORS (a missing file, an
overlay that ends before it starts, overlapping captions at the same position) which stop a render, and WARNINGS (text outside the
Reels safe zone y 270..1450 on the 1080x1920 logical canvas, a layer running past the spine) which do not: the numbers in this file are defaults
the agent may override, and a warning says where it did.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
from artifacts import ArtifactCache, file_hash
from audio_finish import DEFAULT_TARGET, measure_loudnorm, master_filter, target_values, delivery_check, soundtrack_residual
from _common import SAFE_BOTTOM, SAFE_TOP, TaketwoError, ffprobe  # noqa: E402

FONT_DIRS = [os.path.expanduser("~/.fonts"), os.path.expanduser("~/.local/share/fonts"), "/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype"]
EMOJI_DIRS = [os.environ.get("EMOJI_DIR", "")]  # optional PNG assets; otherwise stickers use the documented fallback
WHITE = (255, 255, 255, 255)
STYLES = {
    "captions": {
        "box": "black rounded box alpha 235, white heavy type 78 px, active word in accent, 1 to 4 words per chunk; the TikTok clone grammar",
        "pill-karaoke": "translucent black pill alpha 160, radius h/2, all lowercase, 3-word rolling window, active word white, the others white alpha 120, 56 px, 2 px tracking; the operator-approved UGC style",
        "stroke": "white heavy type with a black stroke and soft shadow, no box, active word in accent; the clean 'launch video' style",
    },
    "supers": {
        "red-card": "stepped red rounded cards, white heavy type, one card per line, top of the safe zone; the hook super that ran on the walk ads",
        "white-card": "white rounded card, near-black type, optional icon; the 'banner' look",
        "black-bar": "full-width black bar, red heavy capitals; the alarm bar",
    },
}


# ---------- fonts, emoji, colours ----------
def _font_path(name: str) -> str | None:
    path = Path(name).expanduser()
    candidates = [path] if path.is_absolute() else [Path(d) / path for d in FONT_DIRS]
    return next((str(p) for p in candidates if p.is_file()), None)


def find_font(name: str | None) -> str:
    if name is not None:
        path = _font_path(name) if isinstance(name, str) and name else None
        if path:
            return path
        raise TaketwoError(f"requested font not found: {name!r}; supply an installed filename or absolute font path")
    for directory in FONT_DIRS:
        for candidate in ("TikTokSans-900.ttf", "Inter-ExtraBold.ttf", "DejaVuSans-Bold.ttf"):
            path = Path(directory) / candidate
            if path.is_file():
                return str(path)
    raise FileNotFoundError("no bold font found; copy TikTokSans-900.ttf or Inter-ExtraBold.ttf to ~/.fonts")


_fonts: dict = {}


def font(size: int, name: str | None = None) -> ImageFont.FreeTypeFont:
    path = find_font(name)
    stat = Path(path).stat()
    key = (path, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_size, int(size))
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, int(size))
    return _fonts[key]


def hexrgb(h: str, a: int = 255) -> tuple:
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


COLOURS = {"red": (232, 30, 30, 255), "green": (20, 170, 60, 255), "yellow": (255, 214, 10, 255), "white": WHITE, "black": (0, 0, 0, 255), "blue": (30, 110, 235, 255)}


def colour(c: str | None, default=(232, 30, 30, 255)) -> tuple:
    if not c:
        return default
    return hexrgb(c) if c.startswith("#") else COLOURS.get(c.lower(), default)


ease_out = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
clamp01 = lambda x: min(1, max(0, x))
_emoji: dict = {}


def emoji(ch: str, size: int) -> Image.Image:
    key = (ch, size)
    if key in _emoji:
        return _emoji[key]
    cps = [f"{ord(c):04x}" for c in ch]; im = None
    for d in EMOJI_DIRS:
        if not d:
            continue
        for name in ("-".join(cps), "-".join(c for c in cps if c != "fe0f")):
            p = f"{d}/{name}.png"
            if os.path.exists(p):
                im = Image.open(p).convert("RGBA"); break
        if im:
            break
    if im is None:
        for p in ("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", os.path.expanduser("~/.fonts/NotoColorEmoji.ttf")):
            if os.path.exists(p):
                f = ImageFont.truetype(p, 109); im = Image.new("RGBA", (136, 136), (0, 0, 0, 0)); ImageDraw.Draw(im).text((4, 4), ch, font=f, embedded_color=True); im = im.crop(im.getbbox() or (0, 0, 136, 136)); break
    if im is None:
        im = Image.new("RGBA", (64, 64), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse([4, 4, 60, 60], fill=(255, 200, 0, 255))
    im = ImageOps.contain(im, (size, size)).filter(ImageFilter.UnsharpMask(radius=2, percent=50)); _emoji[key] = im; return im


def shadow(im: Image.Image, blur: int = 12, off=(0, 8), alpha: int = 140) -> Image.Image:
    sh = Image.new("RGBA", (im.width + blur * 4, im.height + blur * 4), (0, 0, 0, 0))
    a = im.getchannel("A").point(lambda v: v * alpha // 255); sh.paste((0, 0, 0, 255), (blur * 2 + off[0], blur * 2 + off[1]), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(im, (blur * 2, blur * 2)); return sh


# ---------- drawn elements ----------
class Draw:
    def __init__(self, edl: dict, base: Path, W: int, H: int):
        self.edl, self.base, self.W, self.H = edl, base, W, H
        cap = edl.get("captions") or {}
        self.cap = cap; self.cap_font = cap.get("font"); self.accent = cap.get("accent", "#FFD60A"); self.brand = (cap.get("brand_word") or "").lower(); self.brand_col = cap.get("brand_colour", "#B3EE97")
        self.pill_alpha = int(cap.get("pill_alpha", 160)); self.inactive_alpha = int(cap.get("inactive_alpha", 120)); self.tracking = float(cap.get("tracking", 2.2)); self.box_alpha = int(cap.get("box_alpha", 235))
        self.pad = cap.get("pad") or [26, 16]; self.radius = int(cap.get("radius", 18)); self.stroke = int(cap.get("stroke", 0))
        self.cache: dict = {}
        positions = {"top": (540, 730), "head": (540, 250), "low": (540, 1330), "centre": (540, 1000), "center": (540, 1000), "chest": (540, 1130), "topleft": (250, 620), "lowerright": (660, 1400), "topright": (820, 300), "safe-top": (540, 420)}
        self.POS = {name: (round(x * W / 1080), round(y * H / 1920)) for name, (x, y) in positions.items()}

    def pos(self, p, default="centre") -> tuple:
        if isinstance(p, (list, tuple)) and len(p) == 2:
            return (int(p[0]), int(p[1]))
        return self.POS.get(str(p or default).lower(), self.POS[default])

    def caption(self, text: str, hl: tuple, active: int, style: str, size: int) -> Image.Image:
        key = ("cap", text, hl, active, style, size)
        if key in self.cache:
            return self.cache[key]
        W = self.W; toks = text.split(" ")
        if style == "pill-karaoke":
            sz = size or 56; probe = ImageDraw.Draw(Image.new("RGBA", (1, 1))); track = self.tracking; pad_x, pad_y = int(self.pad[0]) + 4, int(self.pad[1]) + 2
            while True:  # the pill never runs off the frame: shrink until it fits inside W - 120, as the box style does (a 15 s claymation ad shipped clipped chunks on 2026-09-16)
                fnt = font(sz, self.cap_font if self.cap_font is not None else _font_path("Inter-ExtraBold.ttf"))
                widths = [sum(probe.textlength(c, font=fnt) + track for c in t) for t in toks]; sp = probe.textlength(" ", font=fnt) + track
                bw = int(sum(widths) + sp * (len(toks) - 1) + 2 * pad_x)
                if bw <= W - 120 or sz <= 40:
                    break
                sz -= 2
            bh = int(sz * 1.25 + 2 * pad_y)
            im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, bw - 1, bh - 1], bh // 2, fill=(0, 0, 0, self.pill_alpha))
            x = pad_x
            for i, (t, wd) in enumerate(zip(toks, widths)):
                col = (255, 255, 255, 255) if i == active else (255, 255, 255, self.inactive_alpha)
                for c in t:
                    d.text((x, pad_y), c, font=fnt, fill=col); x += probe.textlength(c, font=fnt) + track
                x += sp
            self.cache[key] = im; return im
        fnt = font(size or 78, self.cap_font); probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        sz = size or 78
        while sz > 40 and sum(probe.textlength(t, font=fnt) for t in toks) + probe.textlength(" ", font=fnt) * (len(toks) - 1) > W - 120:
            sz -= 4; fnt = font(sz, self.cap_font)
        widths = [probe.textlength(t, font=fnt) for t in toks]; sp = probe.textlength(" ", font=fnt); pad_x, pad_y, r = int(self.pad[0]), int(self.pad[1]), self.radius
        bw = int(sum(widths) + sp * (len(toks) - 1) + 2 * pad_x); bh = int(sz * 1.15 + 2 * pad_y)
        im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if style == "box":
            d.rounded_rectangle([0, 0, bw - 1, bh - 1], r, fill=(0, 0, 0, self.box_alpha))
        hls = [h.lower().strip(".,!?'") for h in hl]; x = pad_x
        for i, (t, wd) in enumerate(zip(toks, widths)):
            k = t.strip(".,!?'").lower(); col = WHITE
            if self.brand and k == self.brand:
                col = hexrgb(self.brand_col)
            elif k in hls or i == active:
                col = hexrgb(self.accent)
            if style == "box":
                d.text((x, pad_y - sz * 0.08), t, font=fnt, fill=col)
            else:
                d.text((x, pad_y - sz * 0.08), t, font=fnt, fill=col, stroke_width=self.stroke or max(3, sz // 14), stroke_fill=(0, 0, 0, 255))
            x += wd + sp
        im = im if style == "box" else shadow(im, 10, (0, 4), 150); self.cache[key] = im; return im

    def super_card(self, lines: list[str], style: str, o: dict | None = None) -> Image.Image:
        o = o or {}; size0 = int(o.get("size", 58 if style == "black-bar" else 64)); fname = o.get("font"); radius = int(o.get("radius", 18))
        col = colour(o.get("colour"), (214, 24, 24, 255)) if o.get("colour") else None
        key = ("super", tuple(lines), style, size0, fname, radius, col)
        if key in self.cache:
            return self.cache[key]
        W = self.W
        if style == "black-bar":
            fnt = font(size0, fname); probe = ImageDraw.Draw(Image.new("RGBA", (1, 1))); lh = int(size0 * 1.2); h = 24 + lh * len(lines)
            im = Image.new("RGBA", (W, h), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
            for i, ln in enumerate(lines):
                d.text(((W - probe.textlength(ln, font=fnt)) / 2, 12 + i * lh), ln, font=fnt, fill=col or (220, 20, 20, 255))
            self.cache[key] = im; return im
        probe = ImageDraw.Draw(Image.new("RGBA", (1, 1))); pad = 26; gap = 10
        cards = []
        for ln in lines:
            sz = size0; f = font(sz, fname)
            while probe.textlength(ln, font=f) > W - 140 and sz > 34:
                sz -= 4; f = font(sz, fname)
            cw = int(probe.textlength(ln, font=f) + 2 * pad); ch = int(sz * 1.2 + pad)
            c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
            if style == "white-card":
                d.rounded_rectangle([0, 0, cw - 1, ch - 1], radius, fill=col or WHITE); d.text((pad, pad // 2 - sz * 0.06), ln, font=f, fill=(15, 15, 15, 255))
            else:
                d.rounded_rectangle([0, 0, cw - 1, ch - 1], radius, fill=col or (214, 24, 24, 255)); d.text((pad, pad // 2 - sz * 0.06), ln, font=f, fill=WHITE)
            cards.append(c)
        tw = max(c.width for c in cards); th = sum(c.height for c in cards) + gap * (len(cards) - 1)
        im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); y = 0
        for c in cards:
            im.alpha_composite(c, ((tw - c.width) // 2, y)); y += c.height + gap
        im = shadow(im, 14, (0, 8), 120); self.cache[key] = im; return im

    def stamp(self, text: str, col: tuple, rotate: int, seed: int, size: tuple = (560, 240)) -> Image.Image:
        key = ("stamp", text, col, rotate, size)
        if key in self.cache:
            return self.cache[key]
        sw, sh = size; im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([6, 6, sw - 7, sh - 7], 18, outline=col, width=14); d.rounded_rectangle([28, 28, sw - 29, sh - 29], 10, outline=col, width=5)
        fs = 96
        while d.textlength(text, font=font(fs)) > sw - 90 and fs > 30:
            fs -= 4
        fnt = font(fs); d.text(((sw - d.textlength(text, font=fnt)) / 2, (sh - fs * 1.15) / 2), text, font=fnt, fill=col)
        rnd = random.Random(seed); noise = Image.new("L", (sw, sh), 255); nd = ImageDraw.Draw(noise)
        for _ in range(sw * sh // 60):
            x, y = rnd.randrange(sw), rnd.randrange(sh); nd.ellipse([x, y, x + rnd.randint(1, 4), y + rnd.randint(1, 3)], fill=rnd.randint(40, 200))
        im.putalpha(ImageChops.darker(im.getchannel("A"), noise.filter(ImageFilter.GaussianBlur(0.6))))
        im = im.rotate(rotate, expand=True, resample=Image.BICUBIC); self.cache[key] = im; return im

    def kinetic(self, text: str, col: tuple, size: int = 112, rotate: float = -7) -> Image.Image:
        key = ("kin", text, col, size, rotate)
        if key in self.cache:
            return self.cache[key]
        depth = max(4, size // 14); fnt = font(size); probe = ImageDraw.Draw(Image.new("RGBA", (1, 1))); tw = int(probe.textlength(text, font=fnt)) + depth + 20
        im = Image.new("RGBA", (tw, int(size * 1.3) + depth), (0, 0, 0, 0)); d = ImageDraw.Draw(im); dark = tuple(max(0, c // 2) for c in col[:3]) + (255,)
        for i in range(depth, 0, -1):
            d.text((10 + i, i), text, font=fnt, fill=dark)
        d.text((10, 0), text, font=fnt, fill=col); im = im.rotate(rotate, expand=True, resample=Image.BICUBIC); self.cache[key] = im; return im

    def banner(self, lines: list[str], icon: str | None, width: int = 980, size: int = 64) -> Image.Image:
        key = ("ban", tuple(lines), icon, width, size)
        if key in self.cache:
            return self.cache[key]
        fnt = font(size); pad = 28; lh = int(size * 1.22); h = pad * 2 + lh * len(lines)
        im = Image.new("RGBA", (width, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, width - 1, h - 1], 20, fill=WHITE); x0 = pad
        if icon and os.path.exists(icon):
            ic = Image.open(icon).convert("RGBA"); ic = ic.crop(ic.getbbox()); ic = ImageOps.contain(ic, (h - 2 * pad, h - 2 * pad)); im.alpha_composite(ic, (pad, pad)); x0 = pad + ic.width + 26
        for i, ln in enumerate(lines):
            d.text((x0, pad + i * lh), ln, font=fnt, fill=(15, 15, 15, 255))
        self.cache[key] = im; return im

    def red_x(self, progress: float) -> Image.Image:
        size, width = 520, 54; im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = 40; RED = (232, 30, 30, 255)
        def seg(a, b, p):
            if p <= 0:
                return
            x = a[0] + (b[0] - a[0]) * p; y = a[1] + (b[1] - a[1]) * p; d.line([a, (x, y)], fill=RED, width=width)
            for (cx, cy) in (a, (x, y)):
                d.ellipse([cx - width / 2, cy - width / 2, cx + width / 2, cy + width / 2], fill=RED)
        seg((m, m), (size - m, size - m), clamp01(progress * 2)); seg((size - m, m), (m, size - m), clamp01(progress * 2 - 1)); return im

    def logo_disc(self, icon: str, size: int = 300) -> Image.Image:
        key = ("disc", icon, size)
        if key in self.cache:
            return self.cache[key]
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse([0, 0, size - 1, size - 1], fill=WHITE)
        ic = Image.open(icon).convert("RGBA"); ic = ic.crop(ic.getbbox()); ic = ImageOps.contain(ic, (int(size * 0.62), int(size * 0.62)))
        im.alpha_composite(ic, ((size - ic.width) // 2, (size - ic.height) // 2)); im = shadow(im, 16, (0, 10), 120); self.cache[key] = im; return im

    def image_file(self, path: str, max_w: int, max_h: int, rnd: int = 0) -> Image.Image:
        key = ("img", path, max_w, max_h, rnd)
        if key in self.cache:
            return self.cache[key]
        im = Image.open(path).convert("RGBA"); bb = im.getbbox(); im = im.crop(bb) if bb and rnd == 0 else im
        im = ImageOps.contain(im, (max_w, max_h))
        if rnd:
            mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], rnd, fill=255); im.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
        im = shadow(im, 14, (0, 8), 120); self.cache[key] = im; return im


# ---------- captions from words ----------
def chunk_words(words: list[dict], n: int, case: str, exclude: list, gap: float = 0.6, hold: float = 0.45) -> list[dict]:
    words = sorted(words, key=lambda w: w["start"]); out = []; cur: list[dict] = []
    def flush():
        if cur:
            out.append({"words": list(cur), "start": cur[0]["start"], "end": cur[-1]["end"]})
    for w in words:
        if w.get("type", "word") != "word":
            continue
        if any(a <= w["start"] < b for a, b in exclude):
            flush(); cur = []; continue
        if cur and (w.get("break_before") or len(cur) >= n or w["start"] - cur[-1]["end"] >= gap or cur[-1]["text"].rstrip()[-1:] in ".!?"):
            flush(); cur = []
        cur.append(w)
    flush()
    for i, c in enumerate(out):
        nxt = out[i + 1]["start"] if i + 1 < len(out) else c["end"] + hold
        # never past the next chunk's start, even when the ASR's word timings themselves overlap (consecutive events must not overlap)
        until = min(nxt, c["end"] + hold)
        # an exclude window means no caption on screen there: the hold must not carry a take's last chunk across the window's start (a pill rode 0.35 s onto the end card on 2026-09-21)
        for a, _b in exclude:
            if c["start"] < a < until:
                until = a
        c["until"] = round(until if until > c["start"] else c["start"] + 0.01, 3)
        c["text"] = " ".join((w["text"].lower() if case == "lower" else w["text"].upper() if case == "upper" else w["text"]) for w in c["words"])
    return out


def load_custom_drawers(ovs: list[dict], module: Path | None = None) -> dict:
    """Custom overlays call name(frame, t, overlay, draw) from the project's drawing module."""
    names = {o.get("draw") for o in ovs if o.get("kind") == "custom" and o.get("draw")}
    if not names:
        return {}
    import types
    ex = module
    if ex is None or not ex.is_file():
        raise TaketwoError(f"custom overlay needs {ex}")
    # Compile the current bytes: timestamp-based pyc reuse can miss rapid edits.
    mod = types.ModuleType("taketwo_project_draw")
    mod.__file__ = str(ex)
    sys.modules[mod.__name__] = mod
    exec(compile(ex.read_bytes(), str(ex), "exec"), mod.__dict__)
    missing = [n for n in names if not callable(getattr(mod, n, None))]
    if missing:
        raise TaketwoError(f"custom overlay function(s) not found in {ex}: {', '.join(missing)}")
    return {n: getattr(mod, n) for n in names}


# ---------- the overlay pass ----------
def build_overlay(edl: dict, base: Path, duration: float, W: int, H: int, FPS: int, out_dir: Path, scale: float = 1.0) -> int:
    out_dir.mkdir(exist_ok=True)
    D = Draw(edl, base, W, H)
    cap = edl.get("captions") or {}; style = cap.get("style", "box"); csize = int(cap.get("size") or (56 if style == "pill-karaoke" else 78)); cpos = cap.get("position", "low")
    chunks = []
    if cap.get("words"):
        j = json.load(open(base / cap["words"])); ws = j["words"] if isinstance(j, dict) else j
        chunks = chunk_words(ws, int(cap.get("chunk") or 3), cap.get("case", "lower" if style == "pill-karaoke" else "as-is"), cap.get("exclude") or [], float(cap.get("gap", 0.6)), float(cap.get("hold", 0.45)))
    ovs = edl.get("overlays") or []; images = edl.get("images") or []
    flashes = [(float(o["at"]), int(o.get("alpha", 235)), int(o.get("frames", 3))) for o in ovs if o.get("kind") == "flash"]
    custom = load_custom_drawers(ovs, base / edl.get("custom_module", "draw.py"))
    ec = edl.get("endcard"); wm = edl.get("watermark") or {}
    logo_w = logo_d = None; wm_w = int(wm.get("width", 330)); wm_pos = wm.get("position", "topright")
    if wm.get("file") and (base / wm["file"]).exists():
        logo_w = Image.open(base / wm["file"]).convert("RGBA"); logo_w = shadow(ImageOps.contain(logo_w.crop(logo_w.getbbox()), (wm_w, int(wm_w * 0.27))), 8, (0, 4), 170)
    if wm.get("dark_file") and (base / wm["dark_file"]).exists():
        logo_d = Image.open(base / wm["dark_file"]).convert("RGBA"); logo_d = ImageOps.contain(logo_d.crop(logo_d.getbbox()), (wm_w, int(wm_w * 0.27)))
    def wm_xy(im):
        if isinstance(wm_pos, (list, tuple)):
            return (int(wm_pos[0]), int(wm_pos[1]))
        return {"topright": (W - im.width - 60, 60), "topleft": (60, 60), "bottomright": (W - im.width - 60, H - im.height - 60), "bottomleft": (60, H - im.height - 60)}.get(str(wm_pos), (W - im.width - 60, 60))
    btn = None
    if ec and ec.get("button"):
        fnt = font(66); bw, bh = 720, 130; btn = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); bd = ImageDraw.Draw(btn); bd.rounded_rectangle([0, 0, bw - 1, bh - 1], 65, fill=hexrgb(ec.get("accent", "#1C7359")))
        bd.text(((bw - bd.textlength(ec["button"], font=fnt)) / 2, (bh - 66 * 1.15) / 2), ec["button"], font=fnt, fill=WHITE); btn = shadow(btn, 14, (0, 10), 110)
    n = math.ceil(duration * FPS - 1e-9); prev = None; prev_key = None
    for i in range(n):
        t = i / FPS
        # cheap frame de-duplication: the signature of everything visible this frame
        active_ovs = [k for k, o in enumerate(ovs) if o.get("kind") != "flash" and float(o.get("at", 0)) <= t < float(o.get("until", 0))]
        active_imgs = [k for k, o in enumerate(images) if float(o["at"]) <= t < float(o["until"])]
        ch = next((c for c in chunks if c["start"] <= t < c["until"]), None)
        act = None
        if ch:
            act = max([k for k, w in enumerate(ch["words"]) if w["start"] <= t] or [0])
        dyn = any(ovs[k].get("kind") in ("sticker", "stamp", "kinetic", "xmark", "banner", "image", "logo", "super") and t - float(ovs[k]["at"]) < 0.5 for k in active_ovs)   # "super" added 2026-09-26: its 0.22 s ease-in was de-duplicated into a pop or any(images[k].get("motion", "none") != "none" for k in active_imgs) or (ec and t >= float(ec["start"]))
        flash_now = next(((al, fr) for f, al, fr in flashes if 0 <= t - f < fr / FPS), None)
        dyn = dyn or any(ovs[k].get("kind") == "custom" for k in active_ovs)
        sig = (tuple(active_ovs), tuple(active_imgs), id(ch), act, flash_now, bool(ec and t >= float(ec["start"])))
        if not dyn and sig == prev_key and prev is not None:
            shutil.copy(prev, out_dir / f"f{i:05d}.png"); continue
        fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        def put(im, cx, cy, sc=1.0, alpha=1.0):
            if sc != 1.0:
                im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
            if alpha < 1:
                im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
            fr.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
        if flash_now:
            fr.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, flash_now[0])))
            p = out_dir / f"f{i:05d}.png"
            (fr.resize((int(W * scale), int(H * scale)), Image.BILINEAR) if scale != 1.0 else fr).save(p)
            prev = p; prev_key = None; continue
        for k in active_imgs:
            o = images[k]; a, b = float(o["at"]), float(o["until"]); u = (t - a) / max(0.01, b - a)
            lay = o.get("layout", "full"); rnd = int(o.get("round", 0))
            if lay == "full":
                x, y, w, h = 0, 0, W, H
            elif isinstance(lay, dict) and lay.get("kind") == "card":
                w = int(lay.get("w", 900)); h = int(lay.get("h", H)); x = int(lay.get("x", (W - w) // 2)); y = int(lay.get("y", 820)); rnd = rnd or 28
            else:
                x, y, w, h = int(lay.get("x", 0)), int(lay.get("y", 0)), int(lay.get("w", W)), int(lay.get("h", H // 2))
            src = Image.open(base / o["src"]).convert("RGBA")
            is_card = isinstance(lay, dict) and lay.get("kind") == "card"
            fit = o.get("fit", "contain" if is_card else "cover")
            im = ImageOps.fit(src, (w, h), Image.LANCZOS) if fit == "cover" else ImageOps.contain(src, (w, h), Image.LANCZOS)
            if is_card:
                h = im.height  # a card sits with its top edge at y, never centred in the rest of the frame
            motion = o.get("motion", "none"); z = 1.0; dx = dy = 0.0
            if motion == "push-in":
                z = 1.0 + 0.06 * u
            elif motion == "handheld":
                dx = 5 * math.sin(t * 1.7) + 3 * math.sin(t * 2.9); dy = 4 * math.sin(t * 2.3) + 3 * math.sin(t * 3.7); z = 1.03
            if z != 1.0:
                cw_, ch_ = im.width / z, im.height / z; l = (im.width - cw_) / 2 + dx; tp = (im.height - ch_) / 2 + dy
                im = im.resize((im.width, im.height), Image.BICUBIC, box=(l, tp, l + cw_, tp + ch_))
            if rnd:
                mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, im.width - 1, im.height - 1], rnd, fill=255); im.putalpha(ImageChops.multiply(im.getchannel("A"), mask)); im = shadow(im, 14, (0, 8), 120)
            fr.alpha_composite(im, (x + (w - im.width) // 2, y + (h - im.height) // 2))
        for k in active_ovs:
            o = ovs[k]; kind = o.get("kind"); a = float(o.get("at", 0)); u = t - a; p = ease_out(u / 0.22); pos = D.pos(o.get("position"), "centre")
            if kind == "tint":
                fr.alpha_composite(Image.new("RGBA", (W, H), colour(o.get("colour"), (150, 20, 20, 255))[:3] + (int(o.get("alpha", 60)),)))
            elif kind == "super":
                im = D.super_card(o.get("lines") or [o.get("text", "")], o.get("style", "red-card"), o); pp = D.pos(o.get("position"), "safe-top")
                if o.get("style") == "black-bar":
                    fr.alpha_composite(im, (0, pp[1] - im.height // 2))
                else:
                    put(im, pp[0], pp[1], sc=0.9 + 0.1 * p)
            elif kind == "custom":
                fn = custom.get(o.get("draw", ""))
                if fn:
                    fn(fr, t, o, D)
            elif kind == "caption":
                im = D.caption(o.get("text", ""), tuple(o.get("highlight") or []), -1, o.get("style", style), int(o.get("size") or csize)); put(im, *D.pos(o.get("position"), "low"))
            elif kind == "sticker" and o.get("emoji"):
                put(emoji(o["emoji"], int(o.get("size", 300))), *pos, sc=0.5 + 0.5 * p)
            elif kind == "stamp":
                im = D.stamp(o.get("text", ""), colour(o.get("colour")), int(o.get("rotate", -14 if k % 2 == 0 else 18)), k + 1, tuple(o.get("size", (560, 240)))); q = ease_out(u / 0.16); put(im, *pos, sc=1.8 - 0.8 * q, alpha=min(1, q + 0.2))
            elif kind == "banner":
                im = D.banner(o.get("lines") or [o.get("text", "")], str(base / o["icon"]) if o.get("icon") else None, int(o.get("width", 980)), int(o.get("size", 64))); q = ease_out(u / 0.28); put(im, int(W / 2 - (1 - q) * W), pos[1] if o.get("position") else 900)
            elif kind == "kinetic":
                kin = D.kinetic(o.get("text", ""), colour(o.get("colour"), (255, 40, 40, 255)), int(o.get("size", 112)), float(o.get("rotate", -7))); q = clamp01(u / 0.3); vis = kin.crop((0, 0, max(1, int(kin.width * q)), kin.height)) if q < 1 else kin
                fr.alpha_composite(vis, (int(pos[0] - kin.width / 2), int(pos[1] - kin.height / 2)))
            elif kind == "xmark":
                circ = Image.new("RGBA", (560, 560), (0, 0, 0, 0)); ImageDraw.Draw(circ).ellipse([0, 0, 559, 559], fill=(205, 205, 205, 255)); put(circ, *pos)
                if o.get("emoji"):
                    put(emoji(o["emoji"], 260), *pos)
                put(D.red_x(clamp01((u - 0.1) / 0.35)), *pos)
            elif kind == "logo" and o.get("icon") and (base / o["icon"]).exists():
                put(D.logo_disc(str(base / o["icon"])), *pos, sc=0.4 + 0.6 * p)
            elif kind == "image" and o.get("file") and (base / o["file"]).exists():
                im = D.image_file(str(base / o["file"]), int(W * float(o.get("width", 0.62))), int(H * float(o.get("height", 0.28))), int(o.get("round", 0))); put(im, *pos, sc=0.6 + 0.4 * p)
        if ch:
            pos_here = cpos
            for pw in cap.get("position_windows") or []:   # a shot where the default rail would cross a face gets its own rail (2026-09-24)
                if float(pw["from"]) <= ch["start"] < float(pw["to"]):
                    pos_here = pw["position"]; break
            put(D.caption(ch["text"], (), act, style, csize), *D.pos(pos_here, "low"))
        if ec and t >= float(ec["start"]):
            u = t - float(ec["start"]); icon = str(base / ec["icon"]) if ec.get("icon") and (base / ec["icon"]).exists() else None
            ry, ly, by = int(ec.get("rings_y", 840)), int(ec.get("logo_y", 1180)), int(ec.get("button_y", 1420))
            if ec.get("bg"):
                fr.alpha_composite(Image.new("RGBA", (W, H), hexrgb(ec["bg"], int(255 * ease_out(u / 0.3)))))
            for k in range(int(ec.get("rings", 3))):
                ph = ((u * 0.9 + k / 3) % 1.0); r = 150 + ph * 330; a = int(140 * (1 - ph))
                ring = Image.new("RGBA", (int(2 * r) + 8, int(2 * r) + 8), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse([4, 4, 2 * r + 3, 2 * r + 3], outline=(180, 190, 200, a), width=4); put(ring, W // 2, ry)
            if icon:
                put(D.logo_disc(icon), W // 2, ry)
            if btn is not None and u > 0.2:
                q = ease_out((u - 0.2) / 0.4); pulse = 1 + 0.03 * math.sin(u * 5.5) if u > 0.6 else 1.0; put(btn, W // 2, by + (1 - q) * 500, sc=pulse)
            if ec.get("logo") and (base / ec["logo"]).exists():
                lg = D.image_file(str(base / ec["logo"]), 520, 160); put(lg, W // 2, ly)
            if logo_d is not None:
                fr.alpha_composite(logo_d, wm_xy(logo_d))
        elif logo_w is not None and (not wm.get("dark_from") or t < float(wm["dark_from"])):
            fr.alpha_composite(logo_w, wm_xy(logo_w))
        elif logo_d is not None:
            fr.alpha_composite(logo_d, wm_xy(logo_d))
        p = out_dir / f"f{i:05d}.png"
        (fr.resize((int(W * scale), int(H * scale)), Image.BILINEAR) if scale != 1.0 else fr).save(p); prev, prev_key = p, sig
    return n


# ---------- ffmpeg graph ----------
HDR_TRANSFERS = {"smpte2084", "arib-std-b67"}
# iPhones default to HLG; downconverting bit depth without tone mapping leaves 8-bit values in an HDR container, and uploads look blown out (video-use's finding)
TONEMAP = "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
GRADES = {"subtle": "eq=contrast=1.03:saturation=0.98", "neutral_punch": "eq=contrast=1.06:saturation=1.0,curves=master='0/0 0.25/0.23 0.75/0.77 1/1'",
          "warm_cinematic": "eq=contrast=1.12:brightness=-0.02:saturation=0.88,colorbalance=rs=0.02:bs=-0.03:rm=0.04:gm=0.01:bm=-0.02:rh=0.08:gh=0.02:bh=-0.05,curves=master='0/0 0.25/0.22 0.75/0.78 1/1'"}


def is_hdr(path: Path) -> bool:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "default=noprint_wrappers=1:nokey=1", str(path)], capture_output=True, text=True).stdout.strip()
    return out in HDR_TRANSFERS


_zscale = None


def have_zscale() -> bool:
    global _zscale
    if _zscale is None:
        _zscale = "zscale" in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout
    return _zscale


def grade_observations(path: Path, start: float, dur: float) -> dict:
    """Sample the first six seconds at 2 Hz, plus the first frame, in 8-bit full-range SDR.

    Luma and chroma radius are divided by 255, not signalstats.YBITDEPTH
    (which counts populated bits). These observations do not judge skin or style.
    """
    import re
    if not all(math.isfinite(v) for v in (start, dur)) or start < 0 or dur <= 0:
        raise TaketwoError("grade analysis needs finite start >= 0 and duration > 0")
    source_duration = ffprobe(path)["duration"]
    if start + dur > source_duration + 0.001:
        raise TaketwoError(f"grade analysis interval exceeds source duration {source_duration:g}")
    hdr = is_hdr(path)
    if hdr and not have_zscale():
        raise TaketwoError("HDR grade analysis requires ffmpeg zscale for the render's tone mapping")
    filters = ([TONEMAP] if hdr else []) + [
        f"trim=duration={min(dur, 6)}",
        "select='isnan(prev_selected_t)+gte(t-prev_selected_t,0.5)'",
        "scale=96:-2:out_range=full", "format=yuv444p", "signalstats",
        "metadata=mode=print:file=-",
    ]
    result = subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-ss", str(start), "-i", str(path),
        "-t", str(min(dur, 6)), "-an", "-vf", ",".join(filters), "-fps_mode", "vfr",
        "-f", "null", "-"], capture_output=True, text=True)
    if result.returncode:
        raise TaketwoError(f"grade analysis failed for {path}: {result.stderr[-1000:]}")
    values = {key: [float(v) for v in re.findall(rf"lavfi.signalstats.{key}=([^\s]+)", result.stdout)]
              for key in ("YAVG", "SATAVG", "YLOW", "YHIGH")}
    count = len(values["YAVG"])
    if not count or any(len(v) != count or any(not math.isfinite(x) or not 0 <= x <= 255 for x in v) for v in values.values()):
        raise TaketwoError(f"grade analysis returned incomplete or invalid measurements for {path}")
    return {"frames": count, "start": start, "sample_seconds": min(dur, 6), "tone_mapped": hdr,
            "luma_mean": sum(values["YAVG"]) / count / 255,
            "saturation_mean": sum(values["SATAVG"]) / count / 255,
            "luma_spread": sum(hi - lo for hi, lo in zip(values["YHIGH"], values["YLOW"])) / count / 255}


def auto_grade(path: Path, start: float, dur: float) -> str:
    """Bounded optional heuristic, not a substitute for inspecting neighboring shots."""
    observed = grade_observations(path, start, dur)
    gamma = 1.0 + min(0.08, max(0.0, (0.40 - observed["luma_mean"]) * 0.4))
    contrast = 1.03 + (0.05 if observed["luma_spread"] < 0.15 else 0.0)
    s_gain = 1.0 + (0.08 if observed["saturation_mean"] < 0.12 else 0.0)
    return f"eq=gamma={gamma:.3f}:contrast={contrast:.3f}:saturation={s_gain:.3f}"


def grade_filter(spec, path: Path, start: float, dur: float) -> str:
    if not spec:
        return ""
    if spec == "auto":
        return auto_grade(path, start, dur)
    return GRADES.get(spec, spec)


def fit_filter(fit: str, W: int, H: int) -> str:
    if fit == "contain":
        return f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black"
    if fit == "blur-fill":
        return f"split[fg][bg];[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.15[bgb];[fg]scale={W}:{H}:force_original_aspect_ratio=decrease[fgs];[bgb][fgs]overlay=(W-w)/2:(H-h)/2"
    return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"


def seg_duration(s: dict, base: Path) -> float:
    src_dur = ffprobe(base / s["src"])["duration"]
    a = float(s.get("in", 0)); b = float(s["out"]) if s.get("out") is not None else src_dur
    speed = float(s.get("speed", 1.0))
    if not all(math.isfinite(x) for x in (a, b, speed)) or speed <= 0 or a < 0 or b <= a or b > src_dur + 0.001:
        raise TaketwoError(f"invalid segment {s['src']}: need 0 <= in < out <= {src_dur:g} and finite speed > 0")
    return (b - a) / speed


def tempo_filter(speed: float) -> str:
    """Preserve pitch at the requested speed, including outside atempo's 0.5..2 range."""
    if not math.isfinite(speed) or speed <= 0:
        raise TaketwoError("audio speed must be finite and greater than zero")
    if speed == 1:
        return "anull"
    parts = []
    while speed > 2:
        parts.append("atempo=2"); speed /= 2
    while speed < 0.5:
        parts.append("atempo=0.5"); speed *= 2
    parts.append(f"atempo={speed:.8f}")
    return ",".join(parts)


def audio_fades(duration: float, fade_in: float, fade_out: float) -> list[str]:
    """Omit disabled fades: ffmpeg d=0 falls back to its sample-count duration."""
    if not all(math.isfinite(f) and f >= 0 for f in (fade_in, fade_out)):
        raise TaketwoError("audio fades must be finite and non-negative")
    filters = []
    if fade_in:
        filters.append(f"afade=t=in:st=0:d={fade_in:.6f}")
    if fade_out:
        filters.append(f"afade=t=out:st={max(0, duration-fade_out):.6f}:d={fade_out:.6f}")
    return filters


def _execute_stage(cmd, work, timeout=None):
    (work / "ffmpeg.json").write_text(json.dumps(cmd, indent=2) + "\n")
    try:   # stdin closed so ffmpeg never waits on a terminal; a timeout turns a stalled graph into an error instead of a hang
        r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"ffmpeg stage stalled: no result after {timeout:.0f} s (see {work / 'ffmpeg.json'}); rerun the render")
    (work / "ffmpeg.stderr.txt").write_text(r.stderr)
    if r.returncode:
        raise RuntimeError("ffmpeg failed: " + r.stderr[-1500:])


def _render_picture(edl, base, work, durs, trans, duration, W, H, RW, RH, FPS, preview):
    sc = RW / W
    segs = edl["segments"]
    inputs: list[str] = []; fc: list[str] = []; idx = 0
    vlabels = []
    for i, s in enumerate(segs):
        src = base / s["src"]; inputs += ["-i", str(src)]; d = durs[i]; a = float(s.get("in", 0)); speed = float(s.get("speed", 1.0))
        chain = [f"trim=start={a:.3f}:duration={d * speed:.3f}", "setpts=(PTS-STARTPTS)/%.5f" % speed]
        if is_hdr(src):
            if have_zscale():
                chain.append(TONEMAP)
            else:
                print(f"warning: {src.name} is HDR but this ffmpeg has no zscale; colours may look blown out (install ffmpeg with libzimg)", file=sys.stderr)
        g = grade_filter(s.get("grade"), src, a, d * speed)
        if g:
            chain.append(g)
        chain.append(fit_filter(s.get("fit", "cover"), RW, RH))
        for pz in s.get("punch") or []:
            A, T, S = float(pz.get("scale", 1.14)) - 1, float(pz["at"]), float(pz.get("width", 0.9)) / 2.5
            g = f"(1+{A}*exp(-pow((t-{T})/{S},2)))"
            # crop's iw/ih are fixed when the filter is configured, so after a per-frame scale the default centred crop is only centred
            # when the first frame was already scaled: a mid-segment punch zoomed into the top-left corner until 2026-09-21. Explicit sizes.
            chain.append(f"scale=w='{RW}*{g}':h='{RH}*{g}':eval=frame,crop={RW}:{RH}:x='({RW}*{g}-{RW})/2':y='({RH}*{g}-{RH})/2'")
        for bw in s.get("blur") or []:
            rad = int(s.get("blur_radius", 22)); chain.append(f"boxblur=luma_radius={rad}:luma_power=2:chroma_radius={rad // 2}:enable='between(t,{float(bw[0]):.2f},{float(bw[1]):.2f})'")
        # exactly round(d * FPS) frames per segment: a video stream a frame shorter than its audio (the EDL's out came from the container
        # duration) or a 23.976 fps clip made the picture cut drift a frame per segment while audio, layers, overlays and captions stayed on the
        # arithmetic timeline; the end card landed 3 frames early and a caption pill rode onto it on 2026-09-21. Pad by holding the last frame, then trim.
        frames_wanted = max(1, round(d * FPS))
        chain += [f"fps={FPS}", f"tpad=stop_mode=clone:stop_duration={d:.3f}", f"trim=end_frame={frames_wanted}", "setpts=PTS-STARTPTS"]
        for zw in s.get("zoom") or []:
            # after the exact-frame trim, so n is the segment's output frame index: from/to snap to frames and a window that ends on a cut
            # excludes the cut frame (2.66667 s at 30 fps is frame 80, and frame 80 is the first frame of the next shot). Anchor and size are
            # written out explicitly for the same crop reason as the punch above.
            Z, r = float(zw.get("scale", 1.5)), float(zw.get("ramp", 0)); F0, F1 = round(float(zw["from"]) * FPS), round(float(zw["to"]) * FPS); R = round(r * FPS)
            ax, ay = [float(v) for v in (zw.get("anchor") or [0.5, 0.5])]
            env = f"clip((n-{F0})/{R},0,1)*clip(({F1}-n)/{R},0,1)" if R > 0 else f"gte(n,{F0})*lt(n,{F1})"
            g = f"(1+{Z - 1:.4f}*({env}))"
            chain.append(f"scale=w='{RW}*{g}':h='{RH}*{g}':eval=frame:flags=lanczos,crop={RW}:{RH}:x='({RW}*{g}-{RW})*{ax:.4f}':y='({RH}*{g}-{RH})*{ay:.4f}'")
        chain += ["format=yuv420p", "setsar=1"]
        fc.append(f"[{idx}:v]" + ",".join(chain) + f"[v{i}]"); vlabels.append(f"[v{i}]")
        idx += 1
    if any(trans[1:]):
        cur = vlabels[0]; off = durs[0]
        for i in range(1, len(segs)):
            tr = trans[i]; kind = (segs[i].get("transition") or {}).get("kind", "fade"); kind = "fade" if kind == "mix" else kind
            if tr > 0:
                # xfade needs a declared constant frame rate; ffmpeg 7's setpts leaves it unset (1/0), so restate it on both inputs
                fc.append(f"{cur}fps={FPS}[xa{i}];{vlabels[i]}fps={FPS}[xb{i}];"
                          f"[xa{i}][xb{i}]xfade=transition={kind}:duration={tr:.3f}:offset={max(0, off - tr):.3f}[x{i}]"); cur = f"[x{i}]"; off = off - tr + durs[i]
            else:
                fc.append(f"{cur}{vlabels[i]}concat=n=2:v=1:a=0[x{i}]"); cur = f"[x{i}]"; off += durs[i]
        fc.append(f"{cur}null[spine]")
    else:
        fc.append("".join(vlabels) + f"concat=n={len(segs)}:v=1:a=0[spine]")
    cur = "[spine]"
    for k, L in enumerate(edl.get("layers") or []):
        src = base / L["src"]; inputs += ["-i", str(src)]; at, until = float(L["at"]), float(L["until"]); a = float(L.get("in", 0)); speed = float(L.get("speed", 1.0))
        lay = L.get("layout", "full")
        if lay == "full":
            x, y, w, h = 0, 0, RW, RH
        else:
            x, y, w, h = int(lay.get("x", 0) * sc), int(lay.get("y", 0) * sc), int(lay.get("w", W) * sc), int(lay.get("h", H // 2) * sc)
        chain = [f"trim=start={a:.3f}:duration={(until - at) * speed:.3f}", "setpts=(PTS-STARTPTS)/%.5f" % speed]
        hdr = is_hdr(src)
        if hdr and not have_zscale():
            print(f"warning: layer {Path(src).name} is HDR but this ffmpeg has no zscale; colours may look blown out", file=sys.stderr)
        if hdr and have_zscale():
            chain.append(TONEMAP)
        grade_duration = (until - at) * speed
        if L.get("grade") == "auto":
            # Overlay EOF holds the last frame. Measure only its decoded source
            # portion; the requested layer duration and held tail stay unchanged.
            grade_duration = min(grade_duration, ffprobe(src)["video_duration"] - a)
        g = grade_filter(L.get("grade"), src, a, grade_duration)
        if g:
            chain.append(g)
        if L.get("chroma"):
            c = L["chroma"]; ds = c.get("despill", "green" if "00FF00" in str(c.get("color", "0x00FF00")).upper() or "green" in str(c.get("color", "")).lower() else "blue" if "0000FF" in str(c.get("color", "")).upper() or "blue" in str(c.get("color", "")).lower() else "none")
            chain.append(f"format=rgba,chromakey={c.get('color', '0x00FF00')}:{c.get('similarity', 0.18)}:{c.get('blend', 0.08)}" + (f",despill=type={ds}" if ds != "none" else ""))
        chain.append(fit_filter(L.get("fit", "cover"), w, h).replace(":black", ":black@0") if not L.get("chroma") else f"scale={w}:{h}:force_original_aspect_ratio=decrease")
        rr = int(round(float(L.get("round", 0)) * sc))
        if rr > 0:
            # rounded corners: an anti-aliased alpha mask built per pixel from the distance to the nearest corner circle (ffmpeg has no rounded-rectangle primitive;
            # geq is slow per pixel but a pip is small and short). The operator asked for curved pip corners on 2026-09-21.
            d2 = f"pow(max(abs(X-{w / 2:.1f})-{w / 2 - rr:.1f},0),2)+pow(max(abs(Y-{h / 2:.1f})-{h / 2 - rr:.1f},0),2)"
            chain.append(f"format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='alpha(X,Y)*clip({rr}+0.5-sqrt({d2}),0,1)'")
        # The layer's window is its stream's extent, not an `enable` expression: ffmpeg evaluates a framesync filter's `enable`
        # on whichever input frame it consumed last, main or layer, so the window edges came out a frame early or late depending
        # on read-ahead (a pip ending at 11.22 s vanished at 11.167; the Ledger window rode onto the end card's first frame;
        # measured 2026-09-25, cases in a local boundary-check project). So the stream holds
        # exactly one frame per output frame in [at, until), each at that output frame's own timestamp: fps, clone the last
        # picture if the clip is short, cut to the count, shift to `at` snapped to the frame grid (under one frame, at most 33 ms;
        # ffmpeg applies a stream's final frame only to a main frame with the identical timestamp, so an unsnapped start lost the
        # last frame). eof_action=pass draws nothing after the last frame and nothing before the first.
        first_frame = math.ceil(at * FPS - 1e-4); n_frames = max(1, math.ceil(until * FPS - 1e-4) - first_frame)
        chain += [f"fps={FPS}", f"tpad=stop_mode=clone:stop_duration={(until - at):.3f}", f"trim=end_frame={n_frames}", "settb=AVTB", f"setpts=PTS+{first_frame / FPS:.6f}/TB"]
        fc.append(f"[{idx}:v]" + ",".join(chain) + f"[L{k}]")
        fc.append(f"{cur}[L{k}]overlay={x}:{y}:eof_action=pass[b{k}]"); cur = f"[b{k}]"
        idx += 1
    _fonts.clear(); _emoji.clear()
    ov_dir = work / "ov"; build_overlay(edl, base, duration, W, H, FPS, ov_dir, sc)
    ov = work / "overlay.mov"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(ov_dir / "f%05d.png"), "-c:v", "png", str(ov)], stdin=subprocess.DEVNULL, check=True); shutil.rmtree(ov_dir)
    # Both streams on one exact frame clock before the drawn-element pass: with their own timestamps the overlay picked the
    # previous drawn frame at some cuts and not others (a graphic rode one frame past its cut at 24.7-81.9 s but not at
    # 7.97 s in a news-style ad, 2026-10-14). Frame N of each stream is output frame N.
    inputs += ["-i", str(ov)]
    fc.append(f"{cur}settb=1/{FPS},setpts=N[mainq];[{idx}:v]settb=1/{FPS},setpts=N[ovq];[mainq][ovq]overlay=0:0:eof_action=pass[outv]"); idx += 1

    cmd = ["ffmpeg", "-y", "-v", "error", "-threads", "4", *inputs,
           "-filter_complex", ";".join(fc), "-map", "[outv]", "-an", "-r", str(FPS),
           "-t", f"{duration:.3f}", "-c:v", "libx264", "-preset", "veryfast" if preview else "medium",
           "-crf", "24" if preview else "19", "-pix_fmt", "yuv420p", str(work / "picture.mp4")]
    _execute_stage(cmd, work)
    ov.unlink()


def _render_mix(edl, base, work, durs, starts, duration, dialogue_only=False):
    inputs = []; fc = []; a_in = []; idx = 0
    for i, s in enumerate(edl["segments"]):
        src = base / s["src"]; d = durs[i]; a = float(s.get("in", 0)); speed = float(s.get("speed", 1.0))
        has_audio = ffprobe(src)["has_audio"]; mode = s.get("audio", "clip")
        if has_audio and mode in (("clip",) if dialogue_only else ("clip", "bed")):
            inputs += ["-i", str(src)]
            vol = (10 ** (float(s.get("bed_gain_db", -9)) / 20)) if mode == "bed" else 10 ** (float(s.get("gain_db", 0)) / 20); ms = int(starts[i] * 1000)
            fc.append(f"[{idx}:a]atrim=start={a:.3f}:duration={d * speed:.3f},asetpts=PTS-STARTPTS,{tempo_filter(speed)},afade=t=in:st=0:d=0.03,afade=t=out:st={max(0, d - 0.03):.3f}:d=0.03,volume={vol},aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},asetpts=N/SR/TB[a{idx}]"); a_in.append(f"[a{idx}]"); idx += 1
    for L in edl.get("layers") or []:
        src = base / L["src"]
        if ffprobe(src)["has_audio"] and L.get("audio") == "clip":
            inputs += ["-i", str(src)]
            at, until = float(L["at"]), float(L["until"]); a = float(L.get("in", 0)); speed = float(L.get("speed", 1.0)); ms = int(at * 1000)
            fc.append(f"[{idx}:a]atrim=start={a:.3f}:duration={(until - at) * speed:.3f},asetpts=PTS-STARTPTS,{tempo_filter(speed)},afade=t=in:st=0:d=0.03,afade=t=out:st={max(0, until-at-0.03):.3f}:d=0.03,aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms},asetpts=N/SR/TB[a{idx}]"); a_in.append(f"[a{idx}]"); idx += 1
    au = edl.get("audio") or {}
    if dialogue_only:
        au = {"voice": au.get("voice")}
    voice_labels = list(a_in)
    for v in au.get("voice") or []:
        inputs += ["-i", str(base / v["src"])]; ms = int(float(v.get("at", 0)) * 1000)
        vd = seg_duration(v, base); speed = float(v.get("speed", 1)); vi = float(v.get("in", 0))
        fade_in, fade_out = float(v.get("fade_in", .03)), float(v.get("fade_out", .03))
        if not (0 <= fade_in <= vd and 0 <= fade_out <= vd):
            raise TaketwoError("voice fades must be between zero and the trimmed track duration")
        fades = "".join("," + f for f in audio_fades(vd, fade_in, fade_out))
        fc.append(f"[{idx}:a]atrim=start={vi:.6f}:duration={vd * speed:.6f},asetpts=PTS-STARTPTS,{tempo_filter(speed)}{fades},aformat=sample_rates=48000:channel_layouts=stereo,volume={10 ** (float(v.get('gain_db', 0)) / 20):.4f},adelay={ms}|{ms},asetpts=N/SR/TB[a{idx}]"); voice_labels.append(f"[a{idx}]"); idx += 1
    sfx_labels = []
    for s in au.get("sfx") or []:
        if not (base / s["src"]).exists():
            continue
        inputs += ["-i", str(base / s["src"])]; ms = int(float(s["at"]) * 1000)
        sd = seg_duration(s, base); speed = float(s.get("speed", 1)); si = float(s.get("in", 0))
        trim_silence = ",silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02" if s.get("trim_silence", True) else ""
        fc.append(f"[{idx}:a]atrim=start={si:.6f}:duration={sd * speed:.6f},asetpts=PTS-STARTPTS,{tempo_filter(speed)},aformat=sample_rates=48000:channel_layouts=stereo{trim_silence},volume={10 ** (float(s.get('gain_db', -3)) / 20):.4f},adelay={ms}|{ms},asetpts=N/SR/TB[a{idx}]"); sfx_labels.append(f"[a{idx}]"); idx += 1
    mix_labels = []
    def music_chain(m: dict) -> list[str]:
        ch = [f"atrim=start={float(m.get('start', 0)):.3f}", "asetpts=PTS-STARTPTS", "aformat=sample_rates=48000:channel_layouts=stereo"]
        if m.get("highpass", 130):
            ch.append(f"highpass=f={int(m.get('highpass', 130))}")
        if m.get("flatten", True):
            ch.append("loudnorm=I=-20:LRA=6:TP=-6")
            # Keep the voice bus at its native mix rate when amix combines it with music.
            ch.append("aresample=48000")
        # "until": the music has finished its fade-out by then (an end card or stinger start) and stays silent after, instead of
        # letting its tail decay under the CTA (video-use's music rule, adopted 2026-10-15). Padded so graph lengths still match.
        end = min(duration, float(m['until'])) if m.get('until') is not None else duration
        ch += [f"atrim=0:{end:.3f}"]
        ch += audio_fades(end, float(m.get('fade_in', 1.2)), float(m.get('fade_out', 1.7)))
        ch += [f"volume={10 ** (float(m.get('gain_db', -14)) / 20):.4f}"]
        if end < duration:
            ch += [f"apad=whole_dur={duration:.6f}"]
        return ch
    m = au.get("music")
    has_music = bool(m and (base / m["src"]).exists())
    if voice_labels:
        fc.append("".join(voice_labels) + f"amix=inputs={len(voice_labels)}:normalize=0:dropout_transition=0[voice]")
        if has_music:
            inputs += ["-i", str(base / m["src"])]; fc.append(f"[{idx}:a]" + ",".join(music_chain(m)) + "[music]"); idx += 1
            if m.get("duck", True):
                dp = m.get("duck_params") or {}
                # The detector must outlive the final spoken word so music
                # can release naturally through a longer end card.
                fc.append(f"[voice]apad=whole_dur={duration:.6f},atrim=0:{duration:.6f},asplit[vmix][vsc];[music][vsc]sidechaincompress=threshold={dp.get('threshold', 0.03)}:ratio={dp.get('ratio', 4)}:attack={dp.get('attack', 20)}:release={dp.get('release', 260)}[ducked]"); mix_labels += ["[vmix]", "[ducked]"]
            else:
                mix_labels += ["[voice]", "[music]"]
        else:
            mix_labels.append("[voice]")
    elif has_music:
        inputs += ["-i", str(base / m["src"])]; fc.append(f"[{idx}:a]" + ",".join(music_chain(m)) + "[music]"); idx += 1; mix_labels.append("[music]")
    mix_labels += sfx_labels
    if mix_labels:
        fc.append("".join(mix_labels) + f"amix=inputs={len(mix_labels)}:normalize=0:dropout_transition=0,apad,atrim=0:{duration:.3f}[outa]")
    else:
        inputs += ["-f", "lavfi", "-t", f"{duration:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]; fc.append(f"[{idx}:a]anull[outa]"); idx += 1

    # One filter thread: twice (2026-10-15) ffmpeg 7.0's threaded scheduler livelocked on this graph (asplit feeding
    # sidechaincompress and amix, about 40 inputs) at 100% CPU for 14-19 min; the same job finished on retry. Audio graphs are cheap.
    _execute_stage(["ffmpeg", "-y", "-v", "error", "-threads", "4", *inputs, "-filter_complex_threads", "1",
                    "-filter_complex", ";".join(fc), "-map", "[outa]", "-vn", "-t", f"{duration:.3f}",
                    "-c:a", "pcm_f32le", "-ar", "48000", "-ac", "2", str(work / "mix.wav")], work, timeout=max(120.0, 4 * duration))


def _stage_specs(edl, base, durs, starts, duration, RW, RH, FPS, preview):
    """Only consumed content/settings enter a key; delivery and variant names do not."""
    def font_state(name):
        try:
            return {'sha256': file_hash(Path(find_font(name)))}
        except FileNotFoundError:
            # A pure video edit did not need installed fonts before caching.
            # Text drawing still reports its normal missing-font error if used.
            return {'missing_font': name}

    def snapshot(value):
        if isinstance(value, list):
            return [snapshot(v) for v in value]
        if not isinstance(value, dict):
            return value
        result = {}
        for k, v in value.items():
            if k in ('src', 'file', 'dark_file', 'icon', 'logo', 'words', 'font') and isinstance(v, str):
                path = base / v
                result[k] = font_state(v) if k == 'font' else {'sha256': file_hash(path)} if path.is_file() else {'missing': str(path)}
            else:
                result[k] = snapshot(v)
        return result

    custom = any(o.get('kind') == 'custom' for o in edl.get('overlays') or [])
    raw_grade = any(s.get('grade') and s['grade'] not in GRADES and s['grade'] != 'auto'
                    for collection in ('segments', 'layers') for s in edl.get(collection) or [])
    visual = {k: edl[k] for k in ('canvas', 'captions', 'overlays', 'images', 'watermark', 'endcard') if k in edl}
    for collection in ('segments', 'layers'):
        visual[collection] = [{k: v for k, v in s.items() if k not in ('audio', 'gain_db', 'bed_gain_db')}
                              for s in edl.get(collection) or []]
    if custom:
        # Custom code can read any EDL field, not just standard drawing options.
        visual = dict(edl)
        visual['custom_base'] = str(base)
    fonts = [font_state(None), font_state((edl.get('captions') or {}).get('font')), font_state(_font_path('Inter-ExtraBold.ttf'))]
    # Include emoji inputs/fallbacks, including their absence; a newly installed
    # sticker should replace the fallback on the next build.
    emoji_files = []
    for o in edl.get('overlays') or []:
        if not o.get('emoji'):
            continue
        cps = [f'{ord(c):04x}' for c in o['emoji']]
        for folder in EMOJI_DIRS:
            if folder:
                emoji_files += [Path(folder) / (n + '.png') for n in ('-'.join(cps), '-'.join(c for c in cps if c != 'fe0f'))]
        emoji_files += [Path('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'), Path.home() / '.fonts/NotoColorEmoji.ttf']
    dependencies = edl.get('cache_dependencies', [])
    if not isinstance(dependencies, list) or any(not isinstance(p, str) for p in dependencies):
        raise TaketwoError('cache_dependencies must list local files read by custom drawing code or raw grade filters')
    extra = []
    for path in dependencies:
        p = base / path
        if not p.is_file():
            raise TaketwoError(f'cache dependency missing: {p}')
        extra.append(file_hash(p))
    picture = {'edl': snapshot(visual), 'duration': duration, 'size': [RW, RH], 'fps': FPS,
               'preview': preview, 'fonts': fonts,
               'emoji': [file_hash(p) if p.is_file() else None for p in emoji_files],
               'custom_code': file_hash(base / edl.get('custom_module', 'draw.py')) if custom else None,
               'declared_files': extra}
    audible = []
    for i, s in enumerate(edl['segments']):
        if s.get('audio', 'clip') not in ('clip', 'bed') or not ffprobe(base / s['src'])['has_audio']:
            continue
        audible.append({'clip': {k: s[k] for k in ('src', 'in', 'speed', 'audio', 'gain_db', 'bed_gain_db') if k in s},
                        'duration': durs[i], 'at': starts[i]})
    layers = [{k: s[k] for k in ('src', 'in', 'speed', 'at', 'until') if k in s}
              for s in edl.get('layers') or [] if s.get('audio') == 'clip' and ffprobe(base / s['src'])['has_audio']]
    mix = snapshot({'segments': audible, 'layers': layers,
                    'audio': {k: v for k, v in (edl.get('audio') or {}).items() if k != 'loudnorm'}, 'duration': duration})
    return picture, mix, not (custom or raw_grade) or 'cache_dependencies' in edl


def _finish(picture, mix, duration, work):
    _execute_stage(['ffmpeg', '-y', '-v', 'error', '-i', str(picture), '-i', str(mix),
                    '-map', '0:v:0', '-map', '1:a:0', '-t', f'{duration:.3f}', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart',
                    str(work / 'final.mp4')], work)


def _compose_stages(edl, base, out, preview, overwrite, durs, trans, starts, duration, W, H, RW, RH, FPS):
    project = next((p for p in (base, *base.parents) if (p / 'brief.md').is_file() and (p / 'project.md').is_file()), base)
    cache = ArtifactCache(project / '.cache' / 'compose')
    import PIL
    runtime = {'ffmpeg': subprocess.check_output(['ffmpeg', '-version'], text=True), 'pillow': PIL.__version__,
               'code': {name: file_hash(Path(__file__).with_name(name)) for name in ('compose.py', 'artifacts.py', '_common.py')}}
    audio_runtime = {**runtime, 'audio_finish': file_hash(Path(__file__).with_name('audio_finish.py'))}
    mastering = (edl.get('audio') or {}).get('loudnorm', DEFAULT_TARGET)
    target = target_values(mastering) if mastering else None
    def specs():
        return _stage_specs(edl, base, durs, starts, duration, RW, RH, FPS, preview)
    picture_spec, mix_spec, picture_reuse = specs()
    if not picture_reuse:
        cache.record(stage='picture', status='reuse_disabled', reason='custom drawer or raw grade has no cache_dependencies inventory')
    def build_picture(work):
        _render_picture(edl, base, work, durs, trans, duration, W, H, RW, RH, FPS, preview)
        if specs()[0] != picture_spec:
            raise TaketwoError('picture inputs changed during rendering; retry with stable assets')
    def build_mix(work):
        _render_mix(edl, base, work, durs, starts, duration)
        if specs()[1] != mix_spec:
            raise TaketwoError('audio inputs changed during mixing; retry with stable assets')
    dialogue_spec = {**mix_spec, 'segments': [s for s in mix_spec['segments'] if s['clip'].get('audio', 'clip') == 'clip'],
                     'audio': {'voice': mix_spec['audio'].get('voice')}}
    def build_dialogue(work):
        _render_mix(edl, base, work, durs, starts, duration, dialogue_only=True)
        if specs()[1] != mix_spec:
            raise TaketwoError('audio inputs changed during dialogue evidence rendering')
    def write_measurement(work, src, encoded=False):
        measured = measure_loudnorm(src, target)
        measured['source_sha256'] = file_hash(src)
        measured['mastering_enabled'] = bool(mastering)
        if encoded:
            measured['delivery'] = delivery_check(measured, bool(mastering))
        (work / 'measurement.json').write_text(json.dumps(measured, indent=2, allow_nan=False) + '\n')
    def build_master(work, src, measured):
        filt = master_filter(measured) if mastering else 'anull'
        _execute_stage(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', str(src), '-af', filt,
                        '-c:a', 'pcm_f32le', '-ar', '48000', '-ac', '2', str(work / 'master.wav')], work)
    def evidence(path, **extra):
        return {'file': str(path), 'sha256': file_hash(path), **extra}
    try:
        picture = cache.stage('picture', {'runtime': runtime, 'content': picture_spec}, 'picture.mp4', build_picture, reuse=picture_reuse)
        mix = cache.stage('mix', {'runtime': runtime, 'content': mix_spec}, 'mix.wav', build_mix)
        dialogue = cache.stage('dialogue', {'runtime': runtime, 'content': dialogue_spec}, 'mix.wav', build_dialogue)
        soundtrack = cache.stage('soundtrack', {'runtime': audio_runtime, 'mix': file_hash(mix), 'dialogue': file_hash(dialogue)},
                                 'soundtrack.wav', lambda work: soundtrack_residual(mix, dialogue, work / 'soundtrack.wav'))
        measurement = cache.stage('mix-measurement', {'runtime': audio_runtime, 'mix': file_hash(mix), 'target': target},
                                  'measurement.json', lambda work: write_measurement(work, mix))
        measured = json.loads(measurement.read_text())
        master = cache.stage('master', {'runtime': audio_runtime, 'mix': file_hash(mix), 'measurement': file_hash(measurement),
                                      'enabled': bool(mastering)}, 'master.wav', lambda work: build_master(work, mix, measured))
        final = cache.stage('finish', {'runtime': runtime, 'picture': file_hash(picture), 'mix': file_hash(master), 'duration': duration},
                            'final.mp4', lambda work: _finish(picture, master, duration, work))
        final_measurement = cache.stage('final-measurement', {'runtime': audio_runtime, 'final': file_hash(final), 'target': target},
                                        'measurement.json', lambda work: write_measurement(work, final, encoded=True))
        if specs()[:2] != (picture_spec, mix_spec):
            raise TaketwoError('inputs changed before delivery; retry with stable assets')
        # Publish only a completed output. A failed copy/mux cannot replace an
        # accepted cut, and concurrent writers cannot clobber a new destination.
        out.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix='.taketwo-delivery-', suffix=out.suffix, dir=out.parent)
        os.close(fd)
        try:
            shutil.copyfile(final, tmp)
            if overwrite:
                os.replace(tmp, out)
            else:
                original = out; i = 2
                while True:
                    try:
                        os.link(tmp, out); break
                    except FileExistsError:
                        out = original.with_name(f'{original.stem}-{i}{original.suffix}'); i += 1
            (out.parent / (out.stem + '.ffmpeg.txt')).write_text(' '.join(json.loads((final.parent / 'ffmpeg.json').read_text())))
        finally:
            Path(tmp).unlink(missing_ok=True)
        cache.record(status='delivered', file=str(out), sha256=file_hash(out))
        return {'file': str(out), 'video_sha256': file_hash(out), 'duration': round(duration, 2), 'segments': len(edl['segments']),
                'audio': {'raw_mix': evidence(mix, provenance='Unmastered aligned PCM mix'),
                          'dialogue': evidence(dialogue, provenance='Aligned clip/layer/voice audio, camera ambience or source music may remain; explicit beds and soundtrack excluded'),
                          'soundtrack': evidence(soundtrack, provenance='Explicit added soundtrack residual, pre-master: raw mix minus aligned dialogue; includes authored bed/music/SFX and float roundoff, not source separation'),
                          'measurement': evidence(measurement), 'master': evidence(master),
                          'final_measurement': evidence(final_measurement),
                          'delivery': json.loads(final_measurement.read_text())['delivery'],
                          'mastering': 'two-pass' if mastering and measured['status'] != 'silent' else 'silent_passthrough' if measured['status'] == 'silent' else 'disabled'},
                'starts': [round(s, 2) for s in starts], 'size': [RW, RH],
                'cache': {'root': str(cache.root), 'log': str(cache.log), 'stages': cache.events}}
    except BaseException as e:
        cache.record(status='failed', error=f'{type(e).__name__}: {e}')
        print(f'completed local stages kept; retry the same EDL. Run log: {cache.log}', file=sys.stderr)
        raise


def compose(edl_path: Path, out: Path, preview: bool = False, overwrite: bool = False) -> dict:
    edl = json.load(open(edl_path)); base = edl_path.resolve().parent
    W, H = (edl.get("canvas") or [1080, 1920]); FPS = int(edl.get("fps") or 30)
    target_w, target_h = edl.get("size") or [720, 1280]
    preview_scale = 0.5 if preview else 1.0
    RW, RH = int(target_w * preview_scale), int(target_h * preview_scale)
    sc = RW / W
    segs = edl.get("segments") or []
    if not segs:
        raise TaketwoError("EDL needs at least one segment")
    v = validate(edl_path)
    if v["errors"]:
        raise TaketwoError("EDL errors: " + "; ".join(v["errors"]))
    for wmsg in v["warnings"]:
        print("warning: " + wmsg, file=sys.stderr)
    if out.exists() and not overwrite:
        stem, i = out.stem, 2
        while (out.parent / f"{stem}-{i}{out.suffix}").exists():
            i += 1
        out = out.parent / f"{stem}-{i}{out.suffix}"; print(f"output existed; writing {out.name} instead (pass overwrite to replace)", file=sys.stderr)
    durs = [seg_duration(s, base) for s in segs]
    trans = [float((s.get("transition") or {}).get("seconds", 0)) if i > 0 else 0.0 for i, s in enumerate(segs)]
    starts = []; t0 = 0.0
    for i, d in enumerate(durs):
        t0 -= trans[i]; starts.append(max(0.0, t0)); t0 += d
    duration = float(edl.get("duration") or t0)
    return _compose_stages(edl, base, out, preview, overwrite, durs, trans, starts, duration, W, H, RW, RH, FPS)


BAND_KINDS = {"super": "safe-top", "banner": "centre", "kinetic": "centre", "caption": "low", "stamp": "centre", "sticker": "centre", "image": "centre", "logo": "centre", "xmark": "centre"}
FULL_WIDTH_KINDS = {"super", "banner", "kinetic", "caption", "captions"}


def overlay_band_collisions(edl: dict, base: Path, W: int, H: int) -> list[str]:
    """Two drawn elements on screen at the same time, anchored in the same horizontal band, probably sit on top of each other.
    Anchors are centres, so this is a heuristic (a warning), not a measured box: a Google logo pop at [930, 760] covered the last word
    of a two-line super at 'top' (540, 730) for 0.9 s on 2026-09-21 and only a frame review caught it. The word-timed captions block
    counts as one element that is up for the whole output."""
    ovs = [(f"overlays[{i}] {o.get('kind')}", o.get("kind"), o) for i, o in enumerate(edl.get("overlays") or []) if o.get("kind") in BAND_KINDS]
    cap = edl.get("captions") or {}
    if cap.get("words"):
        ovs.append(("captions", "captions", {"at": 0, "until": float("inf"), "position": cap.get("position", "low")}))
    if len(ovs) < 2:
        return []
    D = Draw(edl, base, W, H); out: list[str] = []
    def anchor(kind, o):
        if kind == "banner" and not o.get("position"):
            return (W // 2, round(900 * H / 1920))
        return D.pos(o.get("position"), BAND_KINDS.get(kind, "low"))
    for n, (na, ka, a) in enumerate(ovs):
        for nb, kb, b in ovs[n + 1:]:
            t0, t1 = max(float(a.get("at", 0)), float(b.get("at", 0))), min(float(a.get("until", 0)), float(b.get("until", 0)))
            if t1 - t0 < 0.05:
                continue
            (xa, ya), (xb, yb) = anchor(ka, a), anchor(kb, b)
            if abs(ya - yb) < 0.11 * H and (ka in FULL_WIDTH_KINDS or kb in FULL_WIDTH_KINDS or abs(xa - xb) < 0.3 * W):
                out.append(f"{na} and {nb} share the band y={ya}/{yb} during {t0:.2f}..{'end' if t1 == float('inf') else f'{t1:.2f}'}: likely collision, look at a frame there")
    return out


def insert_overlaps(edl: dict, W: int, H: int) -> list[str]:
    """Two inserts (layers or images) on screen at the same time whose boxes intersect hide each other: a Google card ran 0.7 s
    into the form demo on 2026-09-21 and only the operator saw it. Boxes are exact for pane and pip layouts; "full" is the frame."""
    items = []
    for name in ("layers", "images"):
        for i, L in enumerate(edl.get(name) or []):
            lay = L.get("layout", "full")
            if lay == "full":
                x, y, w, h = 0, 0, W, H
            else:
                x, y, w, h = float(lay.get("x", 0)), float(lay.get("y", 0)), float(lay.get("w", W)), float(lay.get("h", H // 2))
            items.append((f"{name}[{i}] {L.get('src', '')}", float(L.get("at", 0)), float(L.get("until", 0)), x, y, x + w, y + h))
    out = []
    for a in range(len(items)):
        for b in range(a + 1, len(items)):
            na, a0, a1, ax0, ay0, ax1, ay1 = items[a]; nb, b0, b1, bx0, by0, bx1, by1 = items[b]
            t0, t1 = max(a0, b0), min(a1, b1)
            if t1 - t0 > 0.05 and ax0 < bx1 and bx0 < ax1 and ay0 < by1 and by0 < ay1:
                out.append(f"{na} and {nb} overlap on screen during {t0:.2f}..{t1:.2f}: end one before the other starts, or move it")
    return out


def sound_cut_errors(edl: dict, base: Path) -> list[str]:
    """Audio edit points that land inside sound (a word, usually) instead of a pause.

    ASR word ends are early: faster-whisper ended "$2,500." 0.6 s before "dollars" finished and a presenter cut chopped the
    word (a news-style ad, 2026-10-14; the same defect recurred in another session). cutpoints.py already
    measured Scribe ends clipping decays (2026-09-18) but nothing enforced it. A cut is flagged when the source is above the
    speech threshold (cutpoints' peak - 18 dB) for 30 ms on both sides of it. Joins that continue the same source are fine
    unless their fades dip inside sound. An intended cut is kept by recording why on the item: "cut_through_sound": "<reason>".
    """
    import numpy as np
    from cutpoints import envelope_db, pcm
    au = edl.get("audio") or {}; items = []
    for i, v in enumerate(au.get("voice") or []):
        sp = float(v.get("speed", 1) or 1)
        items.append({"label": f"audio.voice[{i}]", "src": v["src"], "a": float(v.get("in", 0) or 0),
                      "b": None if v.get("out") is None else float(v["out"]), "at": float(v.get("at", 0)), "speed": sp,
                      "fi": float(v.get("fade_in", 0.03)), "fo": float(v.get("fade_out", 0.03)), "ok": v.get("cut_through_sound")})
    t = 0.0
    for i, s in enumerate(edl.get("segments") or []):
        d = seg_duration(s, base) if (base / s["src"]).exists() else 0.0
        t -= float((s.get("transition") or {}).get("seconds", 0)) if i else 0.0
        if s.get("audio", "clip") == "clip" and (base / s["src"]).exists():
            sp = float(s.get("speed", 1) or 1); a = float(s.get("in", 0) or 0)
            items.append({"label": f"segments[{i}]", "src": s["src"], "a": a, "b": a + d * sp, "at": t, "speed": sp,
                          "fi": 0.03, "fo": 0.03, "ok": s.get("cut_through_sound")})
        t += d
    for i, L in enumerate(edl.get("layers") or []):
        if L.get("audio") == "clip" and (base / L["src"]).exists():
            sp = float(L.get("speed", 1) or 1); a = float(L.get("in", 0) or 0)
            items.append({"label": f"layers[{i}]", "src": L["src"], "a": a, "b": a + (float(L["until"]) - float(L["at"])) * sp,
                          "at": float(L["at"]), "speed": sp, "fi": 0.03, "fo": 0.03, "ok": L.get("cut_through_sound")})
    env: dict = {}
    def level(src):
        if src not in env:
            x = pcm(str(base / src)); db = envelope_db(x)
            if len(db) < 10:
                env[src] = None
            else:
                env[src] = (db, max(float(np.percentile(db, 10)) + 12.0, float(np.percentile(db, 97)) - 18.0), len(x) / 16000)
        return env[src]
    def loud(db, thr, t0, t1):
        i0, i1 = max(0, int(round(t0 * 100))), min(len(db), int(round(t1 * 100)))
        return i1 - i0 >= 3 and sum(1 for v in db[i0:i1] if v > thr) >= 3
    out = []
    for it in items:
        if it["ok"]:
            continue
        e = level(it["src"])
        if e is None:
            continue
        db, thr, total = e
        b = total if it["b"] is None else it["b"]
        end_at = it["at"] + (b - it["a"]) / it["speed"]
        nxt = next((o for o in items if o is not it and o["src"] == it["src"] and abs(o["a"] - b) < 0.04 and abs(o["at"] - end_at) < 0.04), None)
        prv = next((o for o in items if o is not it and o["src"] == it["src"] and o["b"] is not None and abs(o["b"] - it["a"]) < 0.04
                    and abs(o["at"] + (o["b"] - o["a"]) / o["speed"] - it["at"]) < 0.04), None)
        if nxt is not None and (it["fo"] > 0.005 or nxt["fi"] > 0.005) and (loud(db, thr, b - 0.03, b) or loud(db, thr, b, b + 0.08)):
            out.append(f"{it['label']} and {nxt['label']} split {it['src']} at {b:.2f} s next to sound with fades that dip the join "
                       f"(a fade-in on a word onset clips it): merge them into one entry or set fade_out/fade_in to 0 at the join")
        elif b < total - 0.06 and loud(db, thr, b - 0.03, b) and loud(db, thr, b, b + 0.08):
            if nxt is None:
                out.append(f"{it['label']} {it['src']} is cut at {b:.2f} s while sound continues (above {thr:.0f} dBFS on both sides): "
                           f"probably inside a word. Move the cut into a pause (cutpoints.py release/quiet_point measure where the word ends), "
                           f"or record why with \"cut_through_sound\": \"<reason>\"")
        if it["a"] > 0.06 and prv is None and loud(db, thr, it["a"], it["a"] + 0.03) and loud(db, thr, it["a"] - 0.08, it["a"]):
            out.append(f"{it['label']} {it['src']} starts at {it['a']:.2f} s inside sound (above {thr:.0f} dBFS on both sides): "
                       f"probably mid-word. Start in the pause before it (cutpoints.py onset), or record why with \"cut_through_sound\": \"<reason>\"")
    return out


def validate(edl_path: Path) -> dict:
    """Errors stop a render (missing files, impossible times, overlapping captions at the same position). Warnings do not (safe zone, layers past the spine)."""
    edl = json.load(open(edl_path)); base = edl_path.resolve().parent; errors: list[str] = []; warnings: list[str] = []; W, H = edl.get("canvas") or [1080, 1920]
    font_requests = [("captions", edl.get("captions") or {})]
    font_requests += [(f"overlays[{i}]", o) for i, o in enumerate(edl.get("overlays") or [])]
    for label, options in font_requests:
        if options.get("font") is not None:
            try:
                find_font(options["font"])
            except TaketwoError as exc:
                errors.append(f"{label}: {exc}")
    safe_top, safe_bottom = SAFE_TOP * H / 1920, SAFE_BOTTOM * H / 1920
    ow, oh = edl.get("size") or [720, 1280]
    if min(ow, oh) <= 0 or ow > 720 or oh > 1280 or ow * 16 != oh * 9 or ow % 2 or oh % 2:
        errors.append("output must be 9:16, even dimensions, at most 720x1280; use canvas for logical coordinates")
    if min(W, H) <= 0 or W * oh != H * ow:
        errors.append("canvas must have the same aspect ratio as output size")
    segs = edl.get("segments") or []
    if not segs:
        errors.append("no segments")
    for coll, key in (("segments", "src"), ("layers", "src"), ("images", "src")):
        for i, s in enumerate(edl.get(coll) or []):
            if not (base / s[key]).exists():
                errors.append(f"{coll}[{i}] missing file {s[key]}")
    D = None
    for i, o in enumerate(edl.get("overlays") or []):
        if o.get("kind") in ("image", "logo") and o.get("file") and not (base / o["file"]).exists():
            errors.append(f"overlays[{i}] missing file {o['file']}")
        if o.get("kind") != "flash" and float(o.get("until", 0)) <= float(o.get("at", 0)):
            errors.append(f"overlays[{i}] {o.get('kind')} until <= at")
        if o.get("kind") in ("super", "caption", "banner", "kinetic"):
            D = D or Draw(edl, base, W, H); y = D.pos(o.get("position"), "safe-top" if o.get("kind") == "super" else "low")[1]
            if not (safe_top <= y <= safe_bottom):
                warnings.append(f"overlays[{i}] {o.get('kind')} at y={y} is outside the Reels safe zone {safe_top:g}..{safe_bottom:g}")
    warnings += overlay_band_collisions(edl, base, W, H)
    warnings += insert_overlaps(edl, W, H)
    caps = sorted([o for o in edl.get("overlays") or [] if o.get("kind") == "caption"], key=lambda o: o["at"])
    for i, a in enumerate(caps):
        for b in caps[i + 1:]:
            if b["at"] >= a["until"] - 0.01:
                break
            D = D or Draw(edl, base, W, H)
            if D.pos(a.get("position"), "low") == D.pos(b.get("position"), "low"):
                errors.append(f"caption events overlap at {a['until']} > {b['at']} ('{a.get('text')}' / '{b.get('text')}') at the same position")
    cap = edl.get("captions") or {}
    if cap.get("words") and not (base / cap["words"]).exists():
        errors.append(f"captions.words missing {cap['words']}")
    elif cap.get("words"):
        try:
            jw = json.load(open(base / cap["words"])); jw = jw["words"] if isinstance(jw, dict) else jw
            # only the words a chunk would actually put on screen count (an excluded window shows nothing), the same chunking the render uses
            cstyle = cap.get("style", "box")
            shown = [w for c in chunk_words(jw, int(cap.get("chunk") or 3), cap.get("case", "lower" if cstyle == "pill-karaoke" else "as-is"), cap.get("exclude") or [], float(cap.get("gap", 0.6)), float(cap.get("hold", 0.45))) for w in c["words"]]
            unresolved = [w for w in shown if w.get("inferred") and not w.get("reviewed")]
            reviewed = [w for w in shown if w.get("inferred") and w.get("reviewed")]
            if unresolved:
                errors.append(f"captions would show {len(unresolved)} word(s) the recognizer did not return, with borrowed times and no listening on record: "
                              + ", ".join(f"{w['text']!r} at {w['start']:.2f} s (heard {w.get('heard', '') or 'nothing'!r})" for w in unresolved[:12])
                              + "; listen and record the correction with transcribe.py fix --reviewed, carry the fact with a graphic, or drop the words")
            if reviewed:
                warnings.append(f"captions show {len(reviewed)} reviewed correction(s): " + ", ".join(f"{w['text']!r} at {w['start']:.2f} s ({w['reviewed']})" for w in reviewed[:12]))
        except (ValueError, KeyError, TypeError) as exc:
            errors.append(f"captions.words {cap['words']} is not a words file: {exc}")
    if cap:
        D = D or Draw(edl, base, W, H); y = D.pos(cap.get("position"), "low")[1]
        if not (safe_top <= y <= safe_bottom):
            warnings.append(f"captions at y={y} outside the Reels safe zone {safe_top:g}..{safe_bottom:g}")
        for i, pw in enumerate(cap.get("position_windows") or []):
            if not all(k in pw for k in ("from", "to", "position")) or float(pw["to"]) <= float(pw["from"]):
                errors.append(f"captions.position_windows[{i}] needs from < to and a position")
                continue
            yw = D.pos(pw["position"], "low")[1]
            if not (safe_top <= yw <= safe_bottom):
                warnings.append(f"captions.position_windows[{i}] at y={yw} outside the Reels safe zone {safe_top:g}..{safe_bottom:g}")
    durs = []
    for i, s in enumerate(segs):
        if not (base / s["src"]).exists():
            durs.append(0.0)
            continue
        try:
            durs.append(seg_duration(s, base))
        except TaketwoError as exc:
            errors.append(str(exc)); durs.append(0.0)
            continue
        info = ffprobe(base / s["src"]); out_t = float(s["out"]) if s.get("out") is not None else info["duration"]
        if info["video_duration"] and out_t > info["video_duration"] + 1.5 / float(edl.get("fps") or 30):
            warnings.append(f"segments[{i}] video ends at {info['video_duration']:.3f} but out is {out_t:.3f}: the last frame is held for {out_t - info['video_duration']:.2f} s (the container is longer than the picture)")
    for i, s in enumerate(segs):
        for zw in s.get("zoom") or []:
            t0, t1, z, r = float(zw.get("from", -1)), float(zw.get("to", -1)), float(zw.get("scale", 1.5)), float(zw.get("ramp", 0)); anc = zw.get("anchor") or [0.5, 0.5]
            if not all(math.isfinite(v) for v in (t0, t1, z, r)) or t0 < 0 or t1 <= t0 or z < 1 or r < 0 or len(anc) != 2 or not all(0 <= float(v) <= 1 for v in anc):
                errors.append(f"segments[{i}] zoom needs 0 <= from < to, scale >= 1, ramp >= 0 and an anchor inside 0..1")
    for i, s in enumerate(segs):
        tr = float((s.get("transition") or {}).get("seconds", 0))
        if not math.isfinite(tr) or tr < 0 or (tr and (i == 0 or tr >= min(durs[i - 1], durs[i]))):
            errors.append(f"segments[{i}] transition must be shorter than both neighbouring segments")
    total = sum(durs) - sum(float((s.get("transition") or {}).get("seconds", 0)) for s in segs[1:])
    end = float(edl.get("duration") or total)  # a set duration overrides the spine length
    for name in ("layers", "images"):
        for i, L in enumerate(edl.get(name) or []):
            if float(L["until"]) > end + 0.05:
                warnings.append(f"{name}[{i}] ends at {L['until']} after the output ends at {end:.2f}")
    au = edl.get("audio") or {}
    for v in (au.get("voice") or []) + (au.get("sfx") or []):
        if not (base / v["src"]).exists():
            errors.append(f"audio file missing {v['src']}")
    if au.get("music") and not (base / au["music"]["src"]).exists():
        errors.append(f"music missing {au['music']['src']}")
    if (au.get("music") or {}).get("until") is not None:
        u = float(au["music"]["until"]); fades = float(au["music"].get("fade_in", 1.2)) + float(au["music"].get("fade_out", 1.7))
        if not math.isfinite(u) or u <= 0:
            errors.append(f"music until must be a positive time, got {au['music']['until']}")
        elif u < fades:
            warnings.append(f"music until {u:.2f} s is shorter than its fades ({fades:.2f} s)")
    elif au.get("music") and ((edl.get("endcard") or {}).get("start") is not None
                             or any(o.get("draw") == "endcard" for o in edl.get("overlays") or [])):
        warnings.append("music runs under the end card; set audio.music.until to the end card start to ramp it out before the CTA")
    if not errors:
        errors += sound_cut_errors(edl, base)
    for o in edl.get("overlays") or []:
        if o.get("kind") == "custom":
            try:
                load_custom_drawers([o], base / edl.get("custom_module", "draw.py"))
            except TaketwoError as e:
                errors.append(str(e))
    return {"ok": not errors, "errors": errors, "warnings": warnings, "problems": errors + warnings, "spine_seconds": round(total, 2), "segments": [{"src": s["src"], "seconds": round(d, 2)} for s, d in zip(segs, durs)]}


def main() -> None:
    argv = sys.argv[1:]
    if argv and argv[0] == "validate":
        print(json.dumps(validate(Path(argv[1])), indent=1)); return
    if argv and argv[0] == "styles":
        print(json.dumps(STYLES, indent=1)); return
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edl"); ap.add_argument("-o", "--out", required=True); ap.add_argument("--preview", action="store_true"); ap.add_argument("--overwrite", action="store_true", help="replace an existing output (default: write name-2.mp4 so no earlier cut is lost)")
    a = ap.parse_args(argv)
    try:
        print(json.dumps(compose(Path(a.edl), Path(a.out), a.preview, a.overwrite), indent=1))
    except TaketwoError as e:
        sys.exit(f"refused: {e}")


if __name__ == "__main__":
    main()
