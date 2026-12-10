#!/usr/bin/env python3
"""Boot picture of the WonderMaker screen board (F-344).

The boot partition is an Android boot image (v0): header page, kernel, then a Rockchip resource image (RSCE)
holding rk-kernel.dtb, logo.bmp (U-Boot) and logo_kernel.bmp (kernel). This tool only swaps the two pictures
in a copy of the board's OWN partition (same size, so nothing moves) and recomputes the header id, so the
kernel and the device tree stay byte-identical. Standard library only (the board has python3 3.9).

  wm_bootlogo.py check IMG LOGO.bmp[.gz]       prints: ours | other | bad (and why)
  wm_bootlogo.py build IMG LOGO.bmp[.gz] OUT   writes OUT = IMG with both pictures replaced
"""
import gzip
import hashlib
import struct
import sys

NAMES = (b"logo.bmp", b"logo_kernel.bmp")


def load_logo(path):
    data = open(path, "rb").read()
    if path.endswith(".gz"):
        data = gzip.decompress(data)
    if data[:2] != b"BM":
        raise ValueError("the picture is not a BMP")
    return data


def parse(img):
    if img[:8] != b"ANDROID!":
        raise ValueError("not an Android boot image")
    ks, _ka, rs, _ra, ss, _sa, _ta, ps = struct.unpack_from("<8I", img, 8)
    if ps not in (2048, 4096) or rs != 0 or ss == 0:
        raise ValueError("unexpected boot image layout (page %d, ramdisk %d, second %d)" % (ps, rs, ss))
    up = lambda x: (x + ps - 1) // ps * ps
    so = ps + up(ks)
    if img[so:so + 4] != b"RSCE":
        raise ValueError("no Rockchip resource image after the kernel")
    hb, _tb, teb = img[so + 8], img[so + 9], img[so + 10]
    n = struct.unpack_from("<I", img, so + 12)[0]
    entries = {}
    for i in range(n):
        e = so + (hb + i * teb) * 512
        if img[e:e + 4] != b"ENTR":
            raise ValueError("bad resource table")
        name = img[e + 4:e + 260].split(b"\0")[0]
        fo, fs = struct.unpack_from("<II", img, e + 260)
        entries[name] = (so + fo * 512, fs)
    return ks, ps, so, ss, entries


def header_id(img, ks, ps, so, ss):
    h = hashlib.sha1()
    h.update(img[ps:ps + ks]); h.update(struct.pack("<I", ks))
    h.update(struct.pack("<I", 0))                      # no ramdisk
    h.update(img[so:so + ss]); h.update(struct.pack("<I", ss))
    return h.digest()


def check(img, logo):
    ks, ps, so, ss, ent = parse(img)
    for nm in NAMES:
        if nm not in ent:
            raise ValueError("%s is missing" % nm.decode())
        off, size = ent[nm]
        if size != len(logo):
            raise ValueError("%s is %d bytes, the new picture %d (size must match)" % (nm.decode(), size, len(logo)))
    if img[576:596] != header_id(img, ks, ps, so, ss):
        raise ValueError("the header id does not match the image (not touching it)")
    ours = all(img[ent[nm][0]:ent[nm][0] + ent[nm][1]] == logo for nm in NAMES)
    return "ours" if ours else "other"


def build(img, logo):
    check(img, logo)
    out = bytearray(img)
    ks, ps, so, ss, ent = parse(img)
    for nm in NAMES:
        off, size = ent[nm]
        out[off:off + size] = logo
    out[576:596] = header_id(out, ks, ps, so, ss)
    if out[ps:ps + ks] != img[ps:ps + ks]:
        raise ValueError("kernel changed (should never happen)")
    return bytes(out)


def main(argv):
    if len(argv) < 3 or argv[0] not in ("check", "build") or (argv[0] == "build" and len(argv) < 4):
        print(__doc__.strip().splitlines()[-2:][0]); print(__doc__.strip().splitlines()[-1]); return 2
    try:
        img = open(argv[1], "rb").read(); logo = load_logo(argv[2])
        if argv[0] == "check":
            print(check(img, logo)); return 0
        out = build(img, logo)              # build first: a refused image never leaves an (empty) output file
        open(argv[3], "wb").write(out); print("built"); return 0
    except (ValueError, OSError) as e:
        print("bad: %s" % e); return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
