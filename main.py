"""Astral Age Sprint entrypoint (Python 3.13, standard library only).

The video was made before entry, on the entrant's own machine, by
make_video.py in this repository (original stills, original synth score,
assembled with ffmpeg). This program only hands the judge its sheet:
it copies keyframes.jpg — the 8-still sheet of video.mp4, made with the
exact commands from the bounty rules — to /output/entry.png and prints
that path.
"""
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
# Gate caps from the bounty rules: at most 1024x1024 px, at most 1 MiB.
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_size(path):
    """Read width/height out of a JPEG header (stdlib only)."""
    with open(path, "rb") as f:
        data = f.read(2)
        if data != b"\xff\xd8":
            raise ValueError("keyframes.jpg is not a JPEG")
        while True:
            marker = f.read(2)
            if len(marker) < 2 or marker[0] != 0xFF:
                raise ValueError("bad JPEG marker")
            if marker[1] in (0xC0, 0xC1, 0xC2):
                f.read(3)
                h, w = struct.unpack(">HH", f.read(4))
                return w, h
            length = struct.unpack(">H", f.read(2))[0]
            f.seek(length - 2, 1)


def main():
    src = os.path.join(HERE, "keyframes.jpg")
    w, h = jpeg_size(src)
    size = os.path.getsize(src)
    if max(w, h) > MAX_SIDE or size > MAX_BYTES:
        raise SystemExit(
            f"keyframes.jpg {w}x{h} {size} bytes exceeds the gate caps")
    out = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
                       "entry.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    shutil.copyfile(src, out)
    print(out)


if __name__ == "__main__":
    main()
