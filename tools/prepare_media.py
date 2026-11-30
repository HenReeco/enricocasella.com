#!/usr/bin/env python3
"""Make web-sized copies of a photo or video clip for the site.

Usage (run from the site folder):

    python3 tools/prepare_media.py PHOTO_OR_VIDEO FOLDER [--name NAME] [--internal]
                                   [--start SECONDS] [--length SECONDS] [--width PIXELS]

Examples:

    python3 tools/prepare_media.py ~/Desktop/barn.jpg news
        -> assets/media/news/barn.webp  (and barn-800.webp for small screens)

    python3 tools/prepare_media.py ~/Desktop/flight.mov research --start 12 --length 20
        -> assets/media/research/flight.mp4  (silent, 20 seconds) and flight.jpg (poster)

What it does: resizes, compresses, removes sound from video, and strips camera
metadata (including GPS location) so nothing private is published by accident.

Needs Pillow (pip install pillow) and, for video, ffmpeg. These are only needed on
your own computer; building the site needs neither.
"""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / "assets" / "media"
VIDEO_TYPES = {".mp4", ".mov", ".m4v", ".webm", ".avi"}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def save_image(img, dest, width, quality=80):
    """Save a resized copy. Format follows the file extension (.webp or .jpg)."""
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        flat = Image.new("RGB", img.size, (255, 255, 255))
        flat.paste(img, mask=img.split()[-1])
        img = flat
    else:
        img = img.convert("RGB")
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.suffix == ".webp":
        img.save(dest, quality=quality, method=6)
    else:
        img.save(dest, quality=quality, optimize=True, progressive=True)
    return img.size


def prepare_image(src, folder, name=None, width=1600):
    name = slug(name or Path(src).stem)
    out = MEDIA / folder / (name + ".webp")
    with Image.open(src) as img:
        size = save_image(img, out, width)
        if size[0] > 800:
            save_image(img, out.with_name(name + "-800.webp"), 800, 78)
    return out


def prepare_video(src, folder, name=None, start=0, length=None, width=1280, crf=28, poster_at=1.0):
    name = slug(name or Path(src).stem)
    out = MEDIA / folder / (name + ".mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error"]
    if start:
        cmd += ["-ss", str(start)]
    cmd += ["-i", str(src)]
    if length:
        cmd += ["-t", str(length)]
    cmd += ["-an", "-map_metadata", "-1", "-vf", "scale='min(%d,iw)':-2,fps=30" % width,
            "-c:v", "libx264", "-crf", str(crf), "-preset", "medium",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    with tempfile.TemporaryDirectory() as tmp:
        frame = Path(tmp) / "frame.png"
        subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(poster_at), "-i", str(out),
                        "-frames:v", "1", str(frame)], check=True)
        with Image.open(frame) as img:
            save_image(img, out.with_suffix(".jpg"), width, 78)
    return out


def main():
    global MEDIA
    p = argparse.ArgumentParser(description="Make web-sized copies of a photo or video for the site.")
    p.add_argument("source", help="the original photo or video")
    p.add_argument("folder", help="folder inside assets/media/, for example: news")
    p.add_argument("--name", help="file name to use (default: the original name)")
    p.add_argument("--start", type=float, default=0, help="video: start at this second")
    p.add_argument("--length", type=float, help="video: keep this many seconds")
    p.add_argument("--width", type=int, help="maximum width in pixels")
    p.add_argument("--internal", action="store_true", help="save under internal/media/ (private, not published)")
    a = p.parse_args()
    if a.internal:
        MEDIA = ROOT / "internal" / "media"
    src = Path(a.source).expanduser()
    if not src.exists():
        sys.exit("Cannot find %s" % src)
    if src.suffix.lower() in VIDEO_TYPES:
        out = prepare_video(src, a.folder, a.name, a.start, a.length, a.width or 1280)
        print("Saved %s (and poster %s)" % (out.relative_to(ROOT), out.with_suffix(".jpg").name))
    else:
        out = prepare_image(src, a.folder, a.name, a.width or 1600)
        print("Saved %s" % out.relative_to(ROOT))
    print("Use it in an entry as:  %s" % out.relative_to(MEDIA))


if __name__ == "__main__":
    main()
