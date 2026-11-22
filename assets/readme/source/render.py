#!/usr/bin/env python3
"""Render README visuals to 2x RGBA WebP.  Usage: python -B render.py [--quality 92]"""
import argparse, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

SRC = Path(__file__).resolve().parent
OUT = SRC.parent
# html, CSS width, CSS height, output, corner radius (CSS px), max size (KB)
JOBS = [
    ("hero.html", 1200, 420, "hero.webp", 16, 120),
    ("hero.html", 390, 390, "hero-mobile.webp", 14, 70),
    ("ui-board.html", 1200, 560, "ui-board.webp", 16, 180),
]


def find_browser():
    cands = [os.environ.get("README_BROWSER_BIN")]
    cands += [shutil.which(n) for n in ("chrome", "google-chrome", "chromium", "msedge")]
    for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
        if os.environ.get(k):
            cands += [Path(os.environ[k], "Google/Chrome/Application/chrome.exe"),
                      Path(os.environ[k], "Microsoft/Edge/Application/msedge.exe")]
    for c in cands:
        if c and Path(c).exists():
            return str(c)
    sys.exit("Chrome/Edge not found; set README_BROWSER_BIN")


def shoot(browser, name, w, h):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        png = Path(tmp, "shot.png")
        base = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                "--force-device-scale-factor=2", f"--window-size={w},{h + 160}",
                "--default-background-color=00000000",
                f"--user-data-dir={Path(tmp, 'profile')}", f"--screenshot={png}", (SRC / name).as_uri()]
        log = ""
        for extra in (["--virtual-time-budget=2000"], []):  # retry without it if no screenshot appears
            r = subprocess.run(base[:1] + extra + base[1:], timeout=60,
                               capture_output=True, text=True, errors="replace")
            log += f"[exit {r.returncode}] {' '.join(extra) or '(no extra flags)'}\n{r.stdout}{r.stderr}\n"
            for _ in range(50):  # the file can land shortly after the process exits
                if png.exists() and png.stat().st_size > 0:
                    break
                time.sleep(0.1)
            if png.exists() and png.stat().st_size > 0:
                break
        else:
            sys.exit(f"{name}: no screenshot produced\nbrowser: {browser}\n{log}")
        img = Image.open(png).convert("RGBA")
    if img.width != 2 * w or img.height < 2 * h:
        sys.exit(f"{name}: unexpected screenshot size {img.size}")
    return img.crop((0, 0, 2 * w, 2 * h))


def round_corners(img, radius):
    s = 4  # supersample for a smooth alpha edge
    mask = Image.new("L", (img.width * s, img.height * s), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1),
                                           radius=radius * 2 * s, fill=255)
    mask = mask.resize(img.size, Image.LANCZOS)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), mask))
    return img


def save(img, dest, quality, max_kb):
    for q in [quality] + [x for x in (88, 84) if x < quality]:
        img.save(dest, "WEBP", quality=q, method=6)
        if dest.stat().st_size <= max_kb * 1024:
            return q
    sys.exit(f"{dest.name}: {dest.stat().st_size // 1024} KB exceeds {max_kb} KB limit")


def verify(dest, w, h):
    img = Image.open(dest)
    if img.size != (2 * w, 2 * h):
        sys.exit(f"{dest.name}: size {img.size}, expected {(2 * w, 2 * h)}")
    for xy in [(0, 0), (img.width - 1, 0), (0, img.height - 1), (img.width - 1, img.height - 1)]:
        if img.convert("RGBA").getpixel(xy)[3] != 0:
            sys.exit(f"{dest.name}: corner {xy} is not transparent")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quality", type=int, default=92)
    args = ap.parse_args()
    browser = find_browser()
    for name, w, h, out, radius, max_kb in JOBS:
        dest = OUT / out
        img = round_corners(shoot(browser, name, w, h), radius)
        q = save(img, dest, args.quality, max_kb)
        verify(dest, w, h)
        print(f"OK {out}: {2 * w}x{2 * h}, {dest.stat().st_size // 1024} KB, quality={q}")


if __name__ == "__main__":
    main()
