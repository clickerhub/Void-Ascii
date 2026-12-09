"""
studio.py  -  VOID.ASCII  (by moneygen | void.exe)

Double-click run.bat  ->  yeh menu khulta hai.
Direct command bhi chal sakti hai:

    python src/studio.py input/videos/eyes.mp4 --style cyber --format reel --detail high
"""
import argparse
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

IN_VID = os.path.join(ROOT, "input", "videos")
IN_IMG = os.path.join(ROOT, "input", "images")
OUT_VID = os.path.join(ROOT, "output", "videos")
OUT_IMG = os.path.join(ROOT, "output", "images")
OUT_PRE = os.path.join(ROOT, "output", "previews")
for d in (IN_VID, IN_IMG, OUT_VID, OUT_IMG, OUT_PRE):
    os.makedirs(d, exist_ok=True)

# ---------------- BRAND (yahan badal sakte ho) ----------------
BRAND_NAME = "VOID.ASCII"
BRAND_BY = "by moneygen  |  void.exe"
WATERMARK = "void.exe"      # video ke neeche chhota tag. Khali "" = band
FILE_PREFIX = "void"        # output file ke naam ka shuruaat
LOGO = r"""
##   ## #####  ###### #####            ##    #####   ####  #####   #####
 #  ##  ##  ##   ##   ##  ##          ####  ###     ##       ##     ##
 ## ## ##   ##   ##   ##   ##         # ##   ####   ##       ##     ##
 ####   ##  ##   ##   ##  ##         ######     ##  ##       ##     ##
  ###   #####  ###### #####     ##   #   ## ######   ####  #####   #####
"""
if os.name == "nt":
    os.system(f"title {BRAND_NAME} - {BRAND_BY}")

VID_EXT = (".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v")
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".bmp")

try:
    import engine
    from engine import Options, STYLES
except ModuleNotFoundError as e:
    print(f"\n! Library missing: {e.name}\n  Pehle setup.bat chalao (ya: python -m pip install -r requirements.txt)\n")
    input("Enter dabao...")
    sys.exit(1)

FORMATS = {  # name: (size, base cols, label)
    "reel":   ((1080, 1920), 120, "Reel / Shorts  9:16  (1080x1920)"),
    "wide":   ((1920, 1080), 200, "YouTube / PC   16:9  (1920x1080)"),
    "square": ((1080, 1080), 130, "Instagram post 1:1  (1080x1080)"),
}
DETAIL = {"low": 0.7, "medium": 1.0, "high": 1.4}
STYLE_ORDER = ["mono", "color", "matrix", "amber", "cyber", "ice", "fire", "paper", "sketch"]


# ------------------------------------------------------------------ ui helpers
def hr():
    print("-" * 62)


def pick(title, options, default=1):
    """options: list of (key, label). returns key."""
    print(f"\n{title}")
    for i, (_, label) in enumerate(options, 1):
        print(f"  {i}. {label}")
    while True:
        s = input(f"Number chuno [{default}]: ").strip()
        if s == "":
            return options[default - 1][0]
        if s.isdigit() and 1 <= int(s) <= len(options):
            return options[int(s) - 1][0]
        print("  galat number, dobara try karo.")


def yesno(q, default=True):
    d = "Y/n" if default else "y/N"
    s = input(f"{q} [{d}]: ").strip().lower()
    return default if s == "" else s.startswith("y") or s.startswith("h")


def open_path(p):
    try:
        if sys.platform.startswith("win"):
            os.startfile(p)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", p])
        else:
            subprocess.Popen(["xdg-open", p])
    except Exception:
        print(f"  (khud kholo: {p})")


def list_files(folder, exts):
    fs = [f for f in sorted(os.listdir(folder)) if f.lower().endswith(exts)]
    return [os.path.join(folder, f) for f in fs]


def safe_name(s):
    keep = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in s)
    return keep.strip("_") or "file"


def build_options(style, fmt, detail, extra=None):
    size, base_cols, _ = FORMATS[fmt]
    o = Options(style=style, size=size, cols=int(base_cols * DETAIL[detail]), watermark=WATERMARK)
    if style == "sketch":
        o.gamma = 1.0
        o.bloom = 0.2
    if style == "paper":
        o.glow = 0.0
    if extra:
        for k, v in extra.items():
            setattr(o, k, v)
    return o


# ------------------------------------------------------------------ download
def download_link():
    url = input("\nVideo ka link paste karo (YouTube etc.): ").strip().strip('"')
    if not url:
        return None
    before = set(os.listdir(IN_VID))
    ff = engine.get_ffmpeg()
    base = [sys.executable, "-m", "yt_dlp", "--no-playlist", "--restrict-filenames",
            "--merge-output-format", "mp4",
            "-o", os.path.join(IN_VID, "%(title).45s_%(id)s.%(ext)s")]
    if ff:
        base += ["--ffmpeg-location", ff]
    attempts = [
        "bv*[ext=mp4][height<=1080]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
        "bv*+ba/b",
        "best",
    ]
    ok = False
    for fmt in attempts:
        print(f"\n  download try: -f {fmt}")
        r = subprocess.run(base + ["-f", fmt, url])
        if r.returncode == 0:
            ok = True
            break
    if not ok:
        print("\n! Download nahi hua. Ye try karo:")
        print("  - `python -m pip install -U yt-dlp`")
        print("  - Instagram ho to screen-record karke video input/videos mein daal do")
        return None
    after = [f for f in os.listdir(IN_VID) if f not in before and f.lower().endswith(VID_EXT)]
    if not after:
        print("! Download hui par file nahi mili, input/videos folder dekho.")
        return None
    newest = max((os.path.join(IN_VID, f) for f in after), key=os.path.getmtime)
    print(f"\n  Download ho gaya: {os.path.basename(newest)}")
    return newest


# ------------------------------------------------------------------ rendering
def out_path_for(src, style, fmt, ext, folder):
    stem = safe_name(os.path.splitext(os.path.basename(src))[0])
    return os.path.join(folder, f"{FILE_PREFIX}_{stem}_{style}_{fmt}{ext}")


def process(src, opts, style, fmt, mode):
    """mode: 'video' | 'image' | 'image_anim'"""
    t0 = time.time()
    if mode == "video":
        out = out_path_for(src, style, fmt, ".mp4", OUT_VID)
        engine.render_video(src, out, opts)
    elif mode == "image":
        out = out_path_for(src, style, fmt, ".png", OUT_IMG)
        engine.render_image(src, out, opts)
    else:
        out = out_path_for(src, style, fmt, "_anim.mp4", OUT_VID)
        engine.render_image_anim(src, out, opts)
    print(f"  Done in {time.time() - t0:.0f}s -> {os.path.relpath(out, ROOT)}")
    return out


def do_preview(src, opts, style, fmt):
    out = os.path.join(OUT_PRE, f"preview_{safe_name(os.path.splitext(os.path.basename(src))[0])}_{style}.png")
    engine.render_preview(src, out, opts)
    print(f"  Preview: {os.path.relpath(out, ROOT)}")
    open_path(out)


def choose_style_format_detail():
    style = pick("STYLE chuno:", [(k, f"{k:<7} - {STYLES[k]['desc']}") for k in STYLE_ORDER], 1)
    fmt = pick("FORMAT chuno:", [(k, v[2]) for k, v in FORMATS.items()], 1)
    detail = pick("DETAIL chuno:", [("low", "Low    - bade characters, fast"),
                                    ("medium", "Medium - balanced (recommended)"),
                                    ("high", "High   - bahut detail, slow")], 2)
    return style, fmt, detail


def choose_file(folder, exts, label):
    files = list_files(folder, exts)
    if not files:
        print(f"\n! {os.path.relpath(folder, ROOT)} folder khali hai. Apni {label} wahan copy karo, phir dobara aao.")
        open_path(folder)
        return None
    opts = [(f, os.path.basename(f)) for f in files]
    return pick(f"Kaunsi {label}?", opts, 1)


def flow_single(kind):
    if kind == "link":
        src = download_link()
        if not src:
            return
        mode = "video"
    elif kind == "video":
        src = choose_file(IN_VID, VID_EXT, "video")
        mode = "video"
    else:
        src = choose_file(IN_IMG, IMG_EXT, "photo")
        if not src:
            return
        mode = pick("Photo ka output?", [("image_anim", "Animated MP4 (characters noise se ban ke aate hain)  <- cool"),
                                         ("image", "Sirf PNG image")], 1)
    if not src:
        return

    style, fmt, detail = choose_style_format_detail()
    extra = {}
    if mode == "video":
        extra["reveal"] = 1.2 if yesno("\nIntro animation chahiye (characters decode hote hue)?", True) else 0.0
        if yesno("Sirf ek hissa render karna hai (test ke liye)?", False):
            try:
                extra["start"] = float(input("  Kitne second se shuru? [0]: ") or 0)
                extra["dur"] = float(input("  Kitne second tak? [10]: ") or 10)
            except ValueError:
                pass
    if yesno("CRT scanlines chahiye (retro look)?", False):
        extra["scan"] = True
    if WATERMARK and not yesno(f'Neeche "{WATERMARK}" tag lagana hai?', True):
        extra["watermark"] = ""
    opts = build_options(style, fmt, detail, extra)

    while True:
        if yesno("\nPehle preview dekhna hai?", True):
            do_preview(src, opts, style, fmt)
            if not yesno("Theek laga? Full render shuru karein?", True):
                style, fmt, detail = choose_style_format_detail()
                opts = build_options(style, fmt, detail, extra)
                continue
        break

    print("\nRendering... (window band mat karna)")
    out = process(src, opts, style, fmt, mode)
    if yesno("\nAb output kholein?", True):
        open_path(out)


def flow_batch():
    vids, imgs = list_files(IN_VID, VID_EXT), list_files(IN_IMG, IMG_EXT)
    if not vids and not imgs:
        print("\n! input folders khali hain.")
        return
    print(f"\nMilee: {len(vids)} video, {len(imgs)} photo")
    style, fmt, detail = choose_style_format_detail()
    opts = build_options(style, fmt, detail, {"reveal": 1.2})
    for i, v in enumerate(vids, 1):
        print(f"\n[{i}/{len(vids)}] {os.path.basename(v)}")
        try:
            process(v, opts, style, fmt, "video")
        except Exception as e:
            print(f"  ! skip: {e}")
    for i, p in enumerate(imgs, 1):
        print(f"\n[{i}/{len(imgs)}] {os.path.basename(p)}")
        try:
            process(p, opts, style, fmt, "image_anim")
        except Exception as e:
            print(f"  ! skip: {e}")
    print("\nSab ho gaya.")
    open_path(OUT_VID)


def flow_gallery():
    """Ek video ko saare styles mein ek-ek preview frame se compare karo."""
    src = choose_file(IN_VID, VID_EXT, "video") if yesno("Video se compare karna hai? (n = photo)", True) \
        else choose_file(IN_IMG, IMG_EXT, "photo")
    if not src:
        return
    fmt = pick("FORMAT:", [(k, v[2]) for k, v in FORMATS.items()], 1)
    print("\nSaare styles ke preview ban rahe hain...")
    for s in STYLE_ORDER:
        o = build_options(s, fmt, "medium")
        out = os.path.join(OUT_PRE, f"gallery_{safe_name(os.path.splitext(os.path.basename(src))[0])}_{s}.png")
        engine.render_preview(src, out, o)
        print(f"  {s} done")
    print("\nFolder khul raha hai - dekh ke best style chuno.")
    open_path(OUT_PRE)


# ------------------------------------------------------------------ main
def menu():
    while True:
        hr()
        print(LOGO)
        print(f"        {BRAND_NAME}   -   {BRAND_BY}")
        hr()
        ch = pick("Kya karna hai?", [
            ("link", "YouTube link se video download + ASCII banao"),
            ("video", "input/videos ki video se ASCII banao"),
            ("image", "input/images ki photo se ASCII banao"),
            ("batch", "SAB files ek saath render (batch)"),
            ("gallery", "Saare styles ka preview dekho (style chunne ke liye)"),
            ("open", "Output folder kholo"),
            ("quit", "Band karo"),
        ], 1)
        if ch in ("link", "video", "image"):
            flow_single(ch)
        elif ch == "batch":
            flow_batch()
        elif ch == "gallery":
            flow_gallery()
        elif ch == "open":
            open_path(os.path.join(ROOT, "output"))
        else:
            break


def cli(args):
    src = args.files[0]
    is_img = src.lower().endswith(IMG_EXT)
    extra = {"reveal": args.reveal, "scan": args.scan, "start": args.start, "dur": args.dur}
    if args.no_tag:
        extra["watermark"] = ""
    opts = build_options(args.style, args.format, args.detail, extra)
    if args.preview:
        do_preview(src, opts, args.style, args.format)
        return
    mode = ("image_anim" if args.anim else "image") if is_img else "video"
    process(src, opts, args.style, args.format, mode)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=f"{BRAND_NAME} {BRAND_BY}")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--style", choices=STYLE_ORDER, default="mono")
    ap.add_argument("--format", choices=list(FORMATS), default="reel")
    ap.add_argument("--detail", choices=list(DETAIL), default="medium")
    ap.add_argument("--reveal", type=float, default=1.2)
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--no-tag", action="store_true", help="watermark mat lagao")
    ap.add_argument("--anim", action="store_true", help="photo -> animated mp4")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--dur", type=float, default=0)
    a = ap.parse_args()
    try:
        if a.files:
            cli(a)
        else:
            menu()
    except KeyboardInterrupt:
        print("\nBand.")
    except Exception as e:
        print(f"\n! Error: {e}")
        input("Enter dabao...")
