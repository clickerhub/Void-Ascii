<div align="center">

```
##   ## #####  ###### #####            ##    #####   ####  #####   #####
 #  ##  ##  ##   ##   ##  ##          ####  ###     ##       ##     ##
 ## ## ##   ##   ##   ##   ##         # ##   ####   ##       ##     ##
 ####   ##  ##   ##   ##  ##         ######     ##  ##       ##     ##
  ###   #####  ###### #####     ##   #   ## ######   ####  #####   #####
```

### Turn any video or photo into stunning ASCII art. Reel-ready, audio included.

**by moneygen | void.exe**

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-powered-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-H.264%20%2B%20AAC-007808?style=for-the-badge&logo=ffmpeg&logoColor=white)
![Platform](https://img.shields.io/badge/Windows-tested-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

[Features](#-features) •
[Gallery](#-gallery) •
[Quick Start](#-quick-start) •
[Usage](#-usage) •
[Styles](#-styles) •
[How it works](#-how-it-works) •
[Customize](#-customize) •
[Troubleshooting](#-troubleshooting)

</div>

---

## 🌑 What is VOID.ASCII?

VOID.ASCII converts **any video or photo into high-quality ASCII art**, and exports it as a ready-to-post **1080×1920 Reel / Short** (or 16:9, or 1:1) with the **original audio kept intact**.

Most ASCII converters pick characters from a fixed list and call it a day. VOID.ASCII **measures every glyph of your font** and matches it to the exact brightness of each cell, then adds contrast boosting, edge sharpening and temporal smoothing. Faces, eyes and edges stay crisp, and the video doesn't flicker.

Everything runs from one simple menu: paste a YouTube link, pick a style, preview it, render it.

---

## ✨ Features

| | Feature | Details |
|---|---|---|
| 🎞️ | **Video to ASCII** | Any common format (`mp4 mov mkv avi webm m4v`), original audio re-attached |
| 🖼️ | **Photo to ASCII** | Save as a PNG, or as an **animated MP4** where characters decode out of noise |
| 🎨 | **9 styles** | `mono` `color` `matrix` `amber` `cyber` `ice` `fire` `paper` `sketch` |
| 🔬 | **Glyph-accurate shading** | Every character is rendered and measured, so tones are matched by real ink density |
| 👁️ | **Crisp faces and eyes** | CLAHE contrast + unsharp-mask edge sharpening |
| 🧊 | **Flicker-free** | Temporal smoothing and smoothed auto-levels (no brightness pumping) |
| ⚡ | **Decode intro** | Characters scramble in from noise and resolve into the picture |
| 💡 | **Cinematic effects** | Soft bloom glow, optional CRT scanlines, vignette |
| 🔗 | **Link to ASCII** | Paste a video link, it downloads (yt-dlp), merges and renders in one go |
| 📦 | **Batch mode** | Render every file in your input folders with one choice |
| 🖼️ | **Style gallery** | Preview your clip in all 9 styles at once to pick the best |
| 👀 | **Preview first** | Check a single frame in seconds before a full render |
| ✂️ | **Partial render** | Render only a slice (`--start` / `--dur`) for quick tests |
| 📐 | **3 output formats** | Reel `1080×1920`, Wide `1920×1080`, Square `1080×1080` |
| 🏷️ | **Your own branding** | Small watermark tag and file prefix, change or remove in one line |
| 🧰 | **Auto black-border crop** | Removes letterbox bars before converting |
| 📊 | **Progress bar + ETA** | Live fps and time remaining while rendering |
| 🔧 | **No manual FFmpeg** | FFmpeg comes bundled through `imageio-ffmpeg` |

---

## 🖼 Gallery

> 📌 **Add your own screenshots / GIFs here** (put them in an `assets/` folder). A short GIF at the top of a README is the single best way to get stars.

<div align="center">

| `mono` | `color` | `cyber` |
|:---:|:---:|:---:|
| ![mono](assets/mono.png) | ![color](assets/color.png) | ![cyber](assets/cyber.png) |

| `matrix` | `fire` | `sketch` |
|:---:|:---:|:---:|
| ![matrix](assets/matrix.png) | ![fire](assets/fire.png) | ![sketch](assets/sketch.png) |

</div>

> 💡 Tip: option **5 (style gallery)** in the menu generates a preview of every style in `output/previews/`. Use those images here.

---

## 🚀 Quick Start

### 1) Requirements

- **Python 3.9+** (developed and tested with Python 3.12)
- A monospace font: **Consolas** (Windows), **Menlo** (macOS) or **DejaVu Sans Mono** (Linux). These are picked up automatically.
- Nothing else. FFmpeg is installed for you via `imageio-ffmpeg`.

> On Windows, when installing Python, tick **"Add Python to PATH"**.

### 2) Get the code

```bash
git clone https://github.com/<your-username>/void-ascii.git
cd void-ascii
```

### 3) Install

```bash
python -m pip install -r requirements.txt
```

On Windows you can also just double-click **`setup.bat`**.

> Use `python -m pip` instead of plain `pip`. It works even when `pip.exe` is blocked by a system policy.

### 4) Run

```bash
python src/studio.py
```

Or on Windows, double-click **`run.bat`**. The menu opens, and you're done.

---

## 🕹 Usage

### The menu

```
Kya karna hai?
  1. YouTube link se video download + ASCII banao
  2. input/videos ki video se ASCII banao
  3. input/images ki photo se ASCII banao
  4. SAB files ek saath render (batch)
  5. Saare styles ka preview dekho (style chunne ke liye)
  6. Output folder kholo
  7. Band karo
```

| # | Option | What it does |
|---|---|---|
| 1 | **Link → ASCII** | Paste a link. It downloads into `input/videos/`, then walks you through style / format / detail |
| 2 | **Video → ASCII** | Pick a file from `input/videos/` |
| 3 | **Photo → ASCII** | Pick a file from `input/images/`, output as animated MP4 or PNG |
| 4 | **Batch** | Same style for every video and photo in the input folders |
| 5 | **Style gallery** | One preview frame per style, saved in `output/previews/` |
| 6 | **Open output** | Opens the `output/` folder |

After picking a file you are asked for **style**, **format** and **detail**, then optional extras (intro animation, partial render, scanlines, watermark). A **preview** is offered before the full render, so you never waste time on a bad setting.

### Folder layout

```
void-ascii/
├── run.bat              ← double-click to launch (Windows)
├── setup.bat            ← one-time install (Windows)
├── requirements.txt
├── README.md
├── src/
│   ├── studio.py        ← menu, downloader, batch, CLI
│   └── engine.py        ← the ASCII engine
├── input/
│   ├── videos/          ← put your videos here
│   └── images/          ← put your photos here
└── output/
    ├── videos/          ← rendered MP4s
    ├── images/          ← rendered PNGs
    └── previews/        ← preview frames
```

### Output naming

| Input | Output |
|---|---|
| Video | `output/videos/void_<name>_<style>_<format>.mp4` |
| Photo (animated) | `output/videos/void_<name>_<style>_<format>_anim.mp4` |
| Photo (still) | `output/images/void_<name>_<style>_<format>.png` |
| Preview | `output/previews/preview_<name>_<style>.png` |

### Command line (skip the menu)

```bash
# Video → cyber-style reel, high detail
python src/studio.py input/videos/clip.mp4 --style cyber --format reel --detail high

# Quick single-frame preview
python src/studio.py input/videos/clip.mp4 --style fire --preview

# Only render seconds 5 to 15
python src/studio.py input/videos/clip.mp4 --start 5 --dur 10

# Photo → animated decode-in MP4
python src/studio.py input/images/me.jpg --style color --anim

# Photo → still PNG
python src/studio.py input/images/me.jpg --style paper

# Retro CRT look, no watermark
python src/studio.py input/videos/clip.mp4 --style amber --scan --no-tag
```

| Flag | Values | Default | Meaning |
|---|---|---|---|
| `files` | path | n/a | Input video or photo. Omit it to open the menu |
| `--style` | `mono color matrix amber cyber ice fire paper sketch` | `mono` | Look of the output |
| `--format` | `reel wide square` | `reel` | Output size |
| `--detail` | `low medium high` | `medium` | Number of characters across (0.7× / 1× / 1.4×) |
| `--reveal` | seconds | `1.2` | Length of the decode intro (`0` = off). Applies to video |
| `--scan` | flag | off | CRT scanlines |
| `--no-tag` | flag | off | Hide the watermark |
| `--anim` | flag | off | Photo → animated MP4 instead of PNG |
| `--preview` | flag | off | Save one preview frame and exit |
| `--start` | seconds | `0` | Start time (video) |
| `--dur` | seconds | `0` | Duration (`0` = the whole video) |

---

## 🎭 Styles

| Style | Look | Best for |
|---|---|---|
| ⚪ `mono` | White characters on black | The classic hacker-terminal look, eyes and close-ups |
| 🌈 `color` | Every character takes the colour of its pixel | Selfies, portraits, anything colourful |
| 🟢 `matrix` | Green phosphor | Cyber / tech edits |
| 🟠 `amber` | Retro amber terminal | Old-school CRT vibes (pair with `--scan`) |
| 🟣 `cyber` | Neon purple → pink → cyan gradient by brightness | Music edits, night scenes |
| 🔵 `ice` | Deep blue → light blue → white | Calm, cold, cinematic shots |
| 🔴 `fire` | Red → orange → yellow | Intense, dramatic clips |
| 📄 `paper` | Black ink on a white page | Clean, printable, "sketchbook" look |
| ✏️ `sketch` | Outlines only | Line-art, faces, logos |

### Formats

| Format | Size | Base characters across | Use it for |
|---|---|---|---|
| `reel` | 1080 × 1920 | 120 | Instagram Reels, YouTube Shorts, TikTok |
| `wide` | 1920 × 1080 | 200 | YouTube, desktop |
| `square` | 1080 × 1080 | 130 | Instagram posts |

**Detail** multiplies the base: `low` = 0.7×, `medium` = 1×, `high` = 1.4×. More characters mean more detail but smaller text and slower rendering.

---

## 🧠 How it works

```mermaid
flowchart LR
    A[Video / Photo] --> B[Auto-crop black borders]
    B --> C[Cover-crop to grid aspect]
    C --> D[CLAHE + unsharp edges]
    D --> E[Smoothed auto-levels + gamma]
    E --> F[Glyph density lookup]
    F --> G[Colour mapping]
    G --> H[Intro, bloom, scanlines, vignette, tag]
    H --> I[FFmpeg: H.264 + original audio]
```

1. **Crop**: removes black bars (video) and centre-crops the frame to the character grid's aspect ratio. `yshift` lets you nudge the crop up or down to keep a face in frame.
2. **Enhance**: converts to LAB, applies **CLAHE** to the lightness channel, then an **unsharp mask** to make eyes, lips and edges pop.
3. **Auto-levels**: stretches contrast using the 2nd to 99.5th percentile, **smoothed across frames** so brightness doesn't pump, then applies gamma.
4. **Glyph atlas**: every character in the ramp is rendered once with your font and its **real ink density** is measured. A 256-level lookup table maps each brightness to the glyph whose density is closest.
5. **Colour**: `source` styles keep per-cell colour (with saturation and brightness lift so dark characters stay coloured). `gradient` styles map brightness through a colour ramp. `tint` styles use a single colour.
6. **Temporal smoothing**: an exponential moving average over brightness and colour removes flicker.
7. **Compose**: glyph tiles are assembled with NumPy (no per-character drawing, so it's fast), then bloom, scanlines, vignette and the watermark are applied.
8. **Encode**: frames are piped straight into FFmpeg → **H.264 (CRF 17) + AAC 192k**, `yuv420p`, `faststart`, with the original audio trimmed to match.

### Why it looks better than a basic converter

| Basic converters | VOID.ASCII |
|---|---|
| Fixed character list, brightness guessed | Brightness matched to the **measured density** of each glyph in your font |
| Flat contrast | CLAHE + unsharp + smoothed auto-levels |
| Flickers frame to frame | Temporal smoothing |
| Silent video | Original audio preserved |
| Terminal-only or low-res output | 1080p H.264 output, ready to post |

---

## 🛠 Customize

### Branding (one place)

Open `src/studio.py` and edit the **BRAND** block:

```python
BRAND_NAME  = "VOID.ASCII"
BRAND_BY    = "by moneygen  |  void.exe"
WATERMARK   = "void.exe"      # small tag at the bottom of the video, "" = off
FILE_PREFIX = "void"          # output files start with this
```

### Add your own style

In `src/engine.py`, add an entry to `STYLES` (colours are **BGR**):

```python
"blood": dict(kind="gradient",
              stops=[(0.0, (0, 0, 40)), (0.6, (0, 0, 200)), (1.0, (200, 220, 255))],
              desc="Dark red to pale"),
```

Then add `"blood"` to `STYLE_ORDER` in `studio.py` so it shows up in the menu.

Style kinds:

- `tint`: one colour (`tint=(B, G, R)`, optional `bg`, `invert`)
- `gradient`: colour by brightness (`stops=[(position 0..1, (B, G, R)), ...]`)
- `source`: colours from the video itself
- add `sketch=True` for outline-only rendering

### Character ramps

Available in `engine.py` → `RAMPS`: `dense` (default), `classic`, `blocks`, `binary`, `code`. You can also pass your own string of characters.

### Fine-tune the look (Python API)

```python
from engine import Options, render_video

o = Options(
    style="color",
    size=(1080, 1920),
    cols=140,        # characters across
    gamma=0.75,      # <1 brighter, >1 darker
    sharp=1.0,       # edge sharpening
    ema=0.5,         # 1 = raw, lower = smoother
    glow=0.05,       # faint colour behind characters
    bloom=0.4,       # soft glow
    vignette=0.25,
    yshift=-0.3,     # crop higher (keeps a face in frame)
    watermark="void.exe",
)
render_video("input/videos/clip.mp4", "output/videos/out.mp4", o)
```

| Option | Default | Effect |
|---|---|---|
| `cols` | 120 | Characters across the frame |
| `gamma` | 0.85 | Brightness curve (lower = brighter) |
| `sharp` | 0.8 | Unsharp-mask strength |
| `ema` | 0.65 | Temporal smoothing (1 = off) |
| `glow` | 0.06 | Faint tint behind empty cells (0 = pure black) |
| `sat` / `vivid` | 1.4 / 0.6 | Saturation and glyph brightness lift in `color` style |
| `bloom` | 0.35 | Soft glow around bright characters |
| `scan` | `False` | CRT scanlines |
| `vignette` | 0.25 | Darkened corners |
| `reveal` | 0.0 | Decode-intro length in seconds |
| `yshift` | 0.0 | Crop offset, -1 (up) to +1 (down) |
| `fps` | 30 | Output fps (never above the source fps) |
| `font` | auto | Path to a monospace `.ttf` |

---

## 🎯 Tips for the best results

- ✅ A **big subject** (face, eyes, close-up) with a **simple background** works best
- ✅ **Good lighting**, not too dark or blown out
- ✅ **Vertical** videos for the reel format
- ✅ Start with `--preview`, adjust, then render
- ✅ For dark footage try a lower `gamma` (e.g. `0.7`)
- ⚠️ Busy backgrounds and far-away subjects turn into noise
- ⚠️ Landscape video in `reel` format is centre-cropped: use `wide`, or shift the crop with `yshift`
- ⚠️ Rendering takes time: expect roughly **8–15 fps** depending on your CPU and output size. Test with `--dur 10` first

---

## 🩺 Troubleshooting

<details>
<summary><b>"Library missing" when starting</b></summary>

Run `setup.bat`, or:

```bash
python -m pip install -r requirements.txt
```
</details>

<details>
<summary><b><code>pip.exe</code> is blocked by Application Control (Windows)</b></summary>

Use Python's module form, which bypasses the blocked `pip.exe`:

```bash
python -m pip install -r requirements.txt
```
</details>

<details>
<summary><b><code>.bat</code> files are blocked by Smart App Control (Windows)</b></summary>

Skip the `.bat` files and run the program directly from PowerShell in the project folder:

```bash
python src\studio.py
```
</details>

<details>
<summary><b>"Video open nahi hua" / video won't open</b></summary>

Usually a codec issue (HEVC / AV1 from some phones). Convert it first:

```bash
python -c "import imageio_ffmpeg,subprocess; subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-i','input/videos/X.mp4','-c:v','libx264','-pix_fmt','yuv420p','input/videos/X_fixed.mp4'])"
```

Also check the file name with `dir` (Windows often hides extensions, so `video.mp4` may really be `video.mp4.mp4`).
</details>

<details>
<summary><b>YouTube download fails ("Requested format is not available")</b></summary>

1. Update the downloader: `python -m pip install -U yt-dlp`
2. If it still fails, download the video yourself (or screen-record it) and drop it into `input/videos/`.

The program already retries with several format fallbacks automatically.
</details>

<details>
<summary><b>Instagram / login-protected links don't work</b></summary>

Those links usually need a login. Screen-record the video on your phone, send it to your PC and put it in `input/videos/`.
</details>

<details>
<summary><b>Output is too dark / too bright</b></summary>

Lower `gamma` for brighter output (e.g. `0.7`), raise it for darker (e.g. `1.1`). Change it via `Options(gamma=...)`, or the default in `engine.py`.
</details>

<details>
<summary><b>The subject is cut off</b></summary>

Use the `wide` format, or move the crop with `yshift` (negative = higher, positive = lower) through the Python API.
</details>

<details>
<summary><b>Rendering is slow</b></summary>

That's normal for large frames. Use `--detail low`, a smaller format, or test a slice with `--start 0 --dur 10` first.
</details>

<details>
<summary><b>No audio in the output</b></summary>

Audio needs FFmpeg. Make sure `imageio-ffmpeg` is installed (`python -m pip install imageio-ffmpeg`). Without FFmpeg the program falls back to a silent video.
</details>

---

## 🗺 Ideas / Roadmap

- [ ] Live webcam mode
- [ ] Simple GUI
- [ ] More styles and character sets
- [ ] Custom font picker in the menu
- [ ] Presets saved to a config file

Contributions and ideas are welcome. Open an issue or a pull request.

---

## ⚖️ Disclaimer

The link downloader is a convenience wrapper around [yt-dlp](https://github.com/yt-dlp/yt-dlp). Only download and convert videos you own or have permission to use, and respect the terms of the platform and the creator's copyright.

---

## 🙏 Built with

- [OpenCV](https://opencv.org/): image processing
- [NumPy](https://numpy.org/): fast glyph composition
- [Pillow](https://python-pillow.org/): glyph rendering
- [FFmpeg](https://ffmpeg.org/) via [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg): encoding and audio
- [yt-dlp](https://github.com/yt-dlp/yt-dlp): link downloads

---

## 📜 License

Released under the **MIT License**. See [`LICENSE`](LICENSE).

<div align="center">

**Made with 🖤 by moneygen | void.exe**

⭐ If you like it, star the repo!

</div>
