"""
engine.py  -  VOID.ASCII core engine  (by moneygen | void.exe)

Photo / video  ->  high quality ASCII art (PNG / MP4)

Features
  * glyph-accurate shading (every character is measured, not guessed)
  * CLAHE contrast + unsharp edges (eyes / face stay crisp)
  * temporal smoothing (no flicker)
  * styles: mono, color, matrix, amber, cyber, ice, fire, paper, sketch
  * effects: bloom glow, scanlines, vignette
  * "reveal" intro (characters decode from noise into the picture)
  * ffmpeg pipe -> H.264 + original audio
"""
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ------------------------------------------------------------------ ramps
RAMPS = {
    "dense": " .'`^\",:;Il!i><~+_-?][}{1)(|/\\tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$",
    "classic": " .:-=+*#%@",
    "blocks": " ░▒▓█",
    "binary": " 01",
    "code": " .,:;i1tfLCG08@",
}

# ------------------------------------------------------------------ styles
# colour kinds: "source" (video colours), "tint" (one colour), "gradient" (by brightness)
# all colours are BGR (OpenCV order)
STYLES = {
    "mono":   dict(kind="tint", tint=(255, 255, 255), desc="White on black (neutron.py style)"),
    "color":  dict(kind="source", desc="Original colours (aarzoo style)"),
    "matrix": dict(kind="tint", tint=(70, 255, 90), desc="Green hacker / Matrix"),
    "amber":  dict(kind="tint", tint=(40, 170, 255), desc="Retro amber terminal"),
    "cyber":  dict(kind="gradient", stops=[(0.0, (140, 30, 60)), (0.5, (220, 50, 255)), (1.0, (255, 255, 80))],
                   desc="Neon purple -> pink -> cyan"),
    "ice":    dict(kind="gradient", stops=[(0.0, (80, 40, 10)), (0.55, (255, 190, 90)), (1.0, (255, 255, 255))],
                   desc="Cold blue / ice"),
    "fire":   dict(kind="gradient", stops=[(0.0, (0, 0, 70)), (0.5, (0, 120, 255)), (1.0, (160, 255, 255))],
                   desc="Red -> orange -> yellow fire"),
    "paper":  dict(kind="tint", tint=(25, 25, 25), bg=(240, 242, 245), invert=True,
                   desc="Black ink on white paper"),
    "sketch": dict(kind="tint", tint=(255, 255, 255), sketch=True,
                   desc="Only outlines (pencil sketch)"),
}


@dataclass
class Options:
    style: str = "mono"
    ramp: str = "dense"
    size: tuple = (1080, 1920)      # output W, H
    cols: int = 120                 # characters across
    fps: float = 30.0
    start: float = 0.0
    dur: float = 0.0                # 0 = whole video
    gamma: float = 0.85             # <1 brighter
    sharp: float = 0.8              # edge sharpening
    ema: float = 0.65               # 1 = raw, lower = smoother
    glow: float = 0.06              # faint colour behind glyphs
    sat: float = 1.4
    vivid: float = 0.6
    yshift: float = 0.0             # -1 (up) .. +1 (down)
    bloom: float = 0.35             # soft light glow around bright chars
    scan: bool = False              # CRT scanlines
    vignette: float = 0.25          # dark corners
    reveal: float = 0.0             # seconds of decode-intro (0 = off)
    autocrop: bool = True           # remove black borders
    font: str = None
    seed: int = 7
    watermark: str = ""             # e.g. "void.exe" (small tag at the bottom)


# ------------------------------------------------------------------ fonts / atlas
def _font_candidates(path):
    c = [path] if path else []
    c += [
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/lucon.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
        "DejaVuSansMono.ttf",
    ]
    return c


def load_font(path, size):
    for p in _font_candidates(path):
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    raise RuntimeError("Monospace font nahi mila (Consolas / DejaVu Sans Mono chahiye).")


def build_atlas(ramp, width, cols_target, font_path):
    target_cw = max(3, width // max(cols_target, 1))
    font = load_font(font_path, max(6, int(target_cw / 0.6)))
    cw = int(round(font.getlength("M")))
    asc, desc = font.getmetrics()
    ch = asc + desc
    chars = list(dict.fromkeys(ramp))
    atlas, dens = [], []
    for c in chars:
        im = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(im).text((0, 0), c, font=font, fill=255)
        a = np.array(im, dtype=np.uint8)
        atlas.append(a)
        dens.append(a.mean())
    atlas = np.stack(atlas)
    dens = np.array(dens, np.float32)
    dens = (dens - dens.min()) / max(float(dens.max() - dens.min()), 1e-6)
    lut = np.array([np.argmin(np.abs(dens - v / 255.0)) for v in range(256)], np.int32)
    return cw, ch, atlas, lut


# ------------------------------------------------------------------ helpers
def find_box(cap, thresh=12, samples=30):
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    y0, x0, y1, x1 = h, w, 0, 0
    for i in np.linspace(0, max(n - 1, 0), samples).astype(int):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i))
        ok, f = cap.read()
        if not ok:
            continue
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        ys, xs = np.where(g > thresh)
        if len(ys):
            y0, y1 = min(y0, ys.min()), max(y1, ys.max())
            x0, x1 = min(x0, xs.min()), max(x1, xs.max())
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    # ignore tiny crops (avoid cutting real content)
    if y1 <= y0 or x1 <= x0 or (y1 - y0) < 0.3 * h or (x1 - x0) < 0.3 * w:
        return None
    if (y1 - y0) > 0.97 * h and (x1 - x0) > 0.97 * w:
        return None
    return int(y0), int(y1) + 1, int(x0), int(x1) + 1


def cover_crop(f, aspect, yshift):
    h, w = f.shape[:2]
    if w / h > aspect:
        nw = int(h * aspect)
        x = (w - nw) // 2
        return f[:, x:x + nw]
    nh = int(w / aspect)
    y = int((h - nh) / 2 * (1 + yshift))
    y = max(0, min(h - nh, y))
    return f[y:y + nh]


def gradient_lut(stops):
    xs = np.array([s[0] for s in stops], np.float32)
    cols = np.array([s[1] for s in stops], np.float32)
    t = np.linspace(0, 1, 256, dtype=np.float32)
    return np.stack([np.interp(t, xs, cols[:, k]) for k in range(3)], axis=1)  # 256x3


def get_ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


# ------------------------------------------------------------------ converter
class Converter:
    def __init__(self, o: Options):
        self.o = o
        self.W, self.H = o.size
        self.W -= self.W % 2
        self.H -= self.H % 2
        st = STYLES[o.style]
        self.st = st
        ramp = RAMPS.get(o.ramp, o.ramp)
        self.cw, self.ch, self.atlas, self.lut = build_atlas(ramp, self.W, o.cols, o.font)
        self.cols = self.W // self.cw
        self.rows = self.H // self.ch
        self.cw_px = self.cols * self.cw
        self.ch_px = self.rows * self.ch
        self.aspect = self.cw_px / self.ch_px
        self.clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        self.rng = np.random.default_rng(o.seed)
        self.rand = self.rng.random((self.rows, self.cols)).astype(np.float32)
        self.grad = gradient_lut(st["stops"]) if st["kind"] == "gradient" else None
        self.tint = np.array(st.get("tint", (255, 255, 255)), np.float32)
        self.bg = np.array(st["bg"], np.float32) if "bg" in st else None
        self.lo, self.hi = 0.0, 255.0
        self.reset()

        # watermark overlay (computed once)
        self.wm = None
        if o.watermark:
            fs = max(14, int(self.H * 0.02))
            wf = load_font(o.font, fs)
            im = Image.new("L", (self.W, self.H), 0)
            d = ImageDraw.Draw(im)
            tw = d.textlength(o.watermark, font=wf)
            d.text(((self.W - tw) / 2, int(self.H * 0.955)), o.watermark, font=wf, fill=255)
            self.wm = (np.array(im, np.float32) / 255.0)[..., None]
            self.wm_col = np.array((30, 30, 30) if self.bg is not None else (235, 235, 235), np.float32)

        # vignette map (computed once)
        self.vig = None
        if o.vignette > 0 and self.bg is None:
            yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
            d = np.sqrt(((xx - self.W / 2) / (self.W / 2)) ** 2 + ((yy - self.H / 2) / (self.H / 2)) ** 2)
            self.vig = (1 - o.vignette * np.clip(d - 0.55, 0, 1) ** 1.5)[..., None].astype(np.float32)

    def reset(self):
        self.prev_g = self.prev_c = None
        self.n = 0
        self.lo, self.hi = 0.0, 255.0
        self._first = True

    # ---------------------------------------------------------- one frame
    def frame(self, bgr):
        o, st = self.o, self.st
        cols, rows = self.cols, self.rows
        f = cover_crop(bgr, self.aspect, o.yshift)

        big = cv2.resize(f, (cols * 3, rows * 3), interpolation=cv2.INTER_AREA)
        lab = cv2.cvtColor(big, cv2.COLOR_BGR2LAB)
        l = self.clahe.apply(lab[..., 0]).astype(np.float32)

        if st.get("sketch"):
            d = np.abs(cv2.GaussianBlur(l, (0, 0), 1.0) - cv2.GaussianBlur(l, (0, 0), 2.6))
            d = cv2.resize(d, (cols, rows), interpolation=cv2.INTER_AREA)
            g = np.clip(d / max(np.percentile(d, 99), 1.0), 0, 1) ** 0.7
        else:
            if o.sharp > 0:
                l = l + o.sharp * (l - cv2.GaussianBlur(l, (0, 0), 2.0))
            g = cv2.resize(l, (cols, rows), interpolation=cv2.INTER_AREA)
            lo, hi = np.percentile(g, 2), np.percentile(g, 99.5)
            if self._first:
                self.lo, self.hi = lo, hi
                self._first = False
            else:
                self.lo = 0.9 * self.lo + 0.1 * lo
                self.hi = 0.9 * self.hi + 0.1 * hi
            g = np.clip((g - self.lo) / max(self.hi - self.lo, 1.0), 0, 1) ** o.gamma
            if st.get("invert"):
                g = 1.0 - g

        # colour per cell
        if st["kind"] == "source":
            c = cv2.resize(f, (cols, rows), interpolation=cv2.INTER_AREA)
            hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV).astype(np.float32)
            hsv[..., 1] = np.clip(hsv[..., 1] * o.sat, 0, 255)
            c = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
            mx = np.maximum(c.max(axis=2, keepdims=True), 1.0)
            c = c * (1 - o.vivid) + (c / mx * 255.0) * o.vivid
        elif st["kind"] == "gradient":
            c = None  # filled after smoothing (depends on g)
        else:
            c = np.broadcast_to(self.tint, (rows, cols, 3)).astype(np.float32)

        # temporal smoothing
        if self.prev_g is not None and o.ema < 1.0:
            g = o.ema * g + (1 - o.ema) * self.prev_g
            if c is not None:
                c = o.ema * c + (1 - o.ema) * self.prev_c
        self.prev_g, self.prev_c = g, c

        if c is None:
            c = self.grad[(np.clip(g, 0, 1) * 255).astype(np.uint8)]

        idx = self.lut[(np.clip(g, 0, 1) * 255).astype(np.uint8)]

        # decode-intro
        if o.reveal > 0:
            total = max(int(o.reveal * o.fps), 1)
            p = min(1.0, self.n / total)
            if p < 1.0:
                state = p * 1.3 - self.rand
                head = (state >= 0) & (state < 0.3)
                noise = self.rng.integers(1, len(self.atlas), size=idx.shape)
                idx = np.where(state >= 0.3, idx, np.where(head, noise, self.lut[0]))
                c = np.where(head[..., None], np.maximum(c, 200), c)
        self.n += 1

        # glyph pixels
        tiles = self.atlas[idx]
        mask = tiles.transpose(0, 2, 1, 3).reshape(self.ch_px, self.cw_px)
        m = (mask.astype(np.float32) / 255.0)[..., None]
        colbig = cv2.resize(c.astype(np.uint8), (self.cw_px, self.ch_px),
                            interpolation=cv2.INTER_NEAREST).astype(np.float32)
        if self.bg is not None:
            bg = self.bg
        else:
            bg = colbig * o.glow
        out = bg + (colbig - bg) * m
        out = np.clip(out, 0, 255)

        # effects
        if o.bloom > 0 and self.bg is None:
            small = cv2.resize(out, (self.cw_px // 4, self.ch_px // 4), interpolation=cv2.INTER_AREA)
            small = cv2.GaussianBlur(small, (0, 0), 3)
            glow = cv2.resize(small, (self.cw_px, self.ch_px), interpolation=cv2.INTER_LINEAR)
            out = np.clip(out + glow * o.bloom, 0, 255)
        if o.scan:
            out[1::3] *= 0.78

        canvas = np.zeros((self.H, self.W, 3), np.float32)
        oy, ox = (self.H - self.ch_px) // 2, (self.W - self.cw_px) // 2
        canvas[oy:oy + self.ch_px, ox:ox + self.cw_px] = out
        if self.bg is not None and (oy or ox):
            canvas[:oy] = self.bg
            canvas[oy + self.ch_px:] = self.bg
            canvas[:, :ox] = self.bg
            canvas[:, ox + self.cw_px:] = self.bg
        if self.vig is not None:
            canvas *= self.vig
        if self.wm is not None:
            a = self.wm * 0.55
            canvas = canvas * (1 - a) + self.wm_col * a
        return canvas.astype(np.uint8)


# ------------------------------------------------------------------ output sink
class Sink:
    def __init__(self, out, W, H, fps, audio_src=None, start=0.0, dur=0.0):
        self.proc = self.writer = None
        ff = get_ffmpeg()
        if ff:
            cmd = [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                   "-s", f"{W}x{H}", "-r", str(fps), "-i", "-"]
            if audio_src:
                if start > 0:
                    cmd += ["-ss", str(start)]
                if dur > 0:
                    cmd += ["-t", str(dur)]
                cmd += ["-i", audio_src, "-map", "0:v", "-map", "1:a:0?",
                        "-c:a", "aac", "-b:a", "192k", "-shortest"]
            cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
            self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        else:
            print("! ffmpeg nahi mila -> audio nahi aayega. `python -m pip install imageio-ffmpeg` chalao.")
            self.writer = cv2.VideoWriter(out, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))

    def write(self, frame):
        if self.proc:
            self.proc.stdin.write(frame.tobytes())
        else:
            self.writer.write(frame)

    def close(self):
        if self.proc:
            self.proc.stdin.close()
            self.proc.wait()
        else:
            self.writer.release()


def _bar(done, total, t0, label=""):
    frac = min(1.0, done / max(total, 1))
    el = time.time() - t0
    eta = el / frac - el if frac > 0.01 else 0
    fill = int(frac * 28)
    sys.stdout.write(f"\r  [{'#' * fill}{'-' * (28 - fill)}] {frac * 100:5.1f}%  "
                     f"{done / max(el, 1e-6):4.1f} fps  ETA {int(eta // 60)}m{int(eta % 60):02d}s {label}   ")
    sys.stdout.flush()


# ------------------------------------------------------------------ public API
def render_image(src, out_png, o: Options):
    img = cv2.imread(src)
    if img is None:
        raise RuntimeError(f"Image nahi khuli: {src}")
    o2 = Options(**{**o.__dict__, "reveal": 0.0})
    conv = Converter(o2)
    cv2.imwrite(out_png, conv.frame(img))
    return out_png


def render_image_anim(src, out_mp4, o: Options, seconds=6.0, reveal=3.0):
    """Photo -> MP4 where ASCII characters decode out of noise into the photo."""
    img = cv2.imread(src)
    if img is None:
        raise RuntimeError(f"Image nahi khuli: {src}")
    o2 = Options(**{**o.__dict__, "reveal": reveal})
    conv = Converter(o2)
    sink = Sink(out_mp4, conv.W, conv.H, o.fps)
    total = int(seconds * o.fps)
    t0 = time.time()
    for i in range(total):
        sink.write(conv.frame(img))
        if i % 5 == 0:
            _bar(i + 1, total, t0)
    sink.close()
    _bar(total, total, t0)
    print()
    return out_mp4


def render_preview(src, out_png, o: Options):
    """One frame (middle of the video, or the photo itself)."""
    o2 = Options(**{**o.__dict__, "reveal": 0.0})
    conv = Converter(o2)
    if src.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".bmp")):
        f = cv2.imread(src)
    else:
        cap = cv2.VideoCapture(src)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
        box = find_box(cap) if o.autocrop else None
        cap.set(cv2.CAP_PROP_POS_FRAMES, n // 3)
        ok, f = cap.read()
        cap.release()
        if not ok:
            raise RuntimeError("Video open nahi hua / frame nahi mila.")
        if box:
            f = f[box[0]:box[1], box[2]:box[3]]
    if f is None:
        raise RuntimeError("Input padh nahi paya.")
    cv2.imwrite(out_png, conv.frame(f))
    return out_png


def render_video(src, out_mp4, o: Options):
    cap = cv2.VideoCapture(src)
    if not cap.isOpened():
        raise RuntimeError(f"Video open nahi hua: {src}\n(codec issue ho sakta hai - README ka 'Troubleshooting' dekho)")
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    box = find_box(cap) if o.autocrop else None
    out_fps = min(o.fps, src_fps)
    o2 = Options(**{**o.__dict__, "fps": out_fps})
    conv = Converter(o2)
    if o.start > 0:
        cap.set(cv2.CAP_PROP_POS_MSEC, o.start * 1000)
    max_frames = int(o.dur * src_fps) if o.dur > 0 else total
    sink = Sink(out_mp4, conv.W, conv.H, out_fps, audio_src=src, start=o.start, dur=o.dur)

    t0 = time.time()
    read_i = written = 0
    next_t, step = 0.0, src_fps / out_fps
    while read_i < max_frames:
        ok, f = cap.read()
        if not ok:
            break
        read_i += 1
        if read_i - 1 < next_t:
            continue
        next_t += step
        if box:
            f = f[box[0]:box[1], box[2]:box[3]]
        sink.write(conv.frame(f))
        written += 1
        if written % 10 == 0:
            _bar(read_i, max_frames, t0)
    cap.release()
    sink.close()
    _bar(max_frames, max_frames, t0)
    print()
    return out_mp4
