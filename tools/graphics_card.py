#!/usr/bin/env python3
"""Has Godot store pictures on models, scenery and the ground the way graphics cards read them (S3TC).
They take an eighth of the memory and load some twenty times faster than pictures that are unpacked first.

python3 tools/graphics_card.py && godot --headless --import

Run it after adding or exporting a model, once Godot has written the .import files of its pictures. It changes only those that need it.
The colors of heroes and buildings stay as they are: this kind muddies fine patterns of strong colors, such as the blue and green enamel
of the Egyptian side. The finer kind (BPTC) does not, but Godot takes some ten seconds for each large picture to make it."""
import glob, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LARGE = 1536  # from this many pixels across, the colors are those of a hero or a building

def size(path):
    b = open(path, "rb").read()
    i = 2
    while True:  # the first SOF part of a JPEG says how large it is
        kind, n = b[i + 1], int.from_bytes(b[i + 2:i + 4], "big")
        if kind in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(b[i + 7:i + 9], "big")
        i += 2 + n

def main():
    changed = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "models", "*.jpg.import")) + glob.glob(os.path.join(ROOT, "scenery", "*.import"))):
        pic = f[:-len(".import")]
        name = os.path.basename(pic)
        if not name.endswith((".jpg", ".webp")):
            continue
        large = name.endswith("_0.jpg") and size(pic) >= LARGE
        was = open(f).read()
        now = re.sub(r"(?m)^compress/mode=\d", "compress/mode=1" if large else "compress/mode=2", was)
        now = re.sub(r"(?m)^mipmaps/generate=\w+", "mipmaps/generate=true", now)
        if now != was:
            open(f, "w").write(now)
            changed += 1
            print(name)
    print(changed, "changed")

if __name__ == "__main__":
    sys.exit(main())
