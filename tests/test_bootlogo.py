#!/usr/bin/env python3
"""F-344 boot picture: zr_tools/wm_bootlogo.py on a small made-up boot image (no real board needed).

  python3 tests/test_bootlogo.py                 run the checks, last line "N failed"
  python3 tests/test_bootlogo.py --make OUT [--kernel-byte N]   write a made-up factory boot image (used by run_tests.sh)
"""
import gzip, hashlib, os, struct, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, "zr_tools", "wm_bootlogo.py")
LOGO = os.path.join(ROOT, "zr_tools", "boot_logo_nozzles.bmp.gz")
PS = 2048


def factory_bmp(size):
    hdr = struct.pack("<2sIHHI", b"BM", size, 0, 0, 54) + struct.pack("<IiiHHIIiiII", 40, 800, -480, 1, 24, 0, 0, 0, 0, 0, 0)
    return hdr + bytes([0x20]) * (size - len(hdr))


def make(kernel_byte=0x11):
    logo = gzip.decompress(open(LOGO, "rb").read())
    n = len(logo)
    kernel = bytes([kernel_byte]) * 5000
    dtb = b"\xd0\x0d\xfe\xed" + b"\0" * 1000
    blk = lambda x: (x + 511) // 512
    files = [(b"rk-kernel.dtb", dtb), (b"logo.bmp", factory_bmp(n)), (b"logo_kernel.bmp", factory_bmp(n))]
    off = 4                                  # header block + table blocks (1 + 3)
    table = b""; body = b""
    for name, data in files:
        table += b"ENTR" + name.ljust(256, b"\0") + struct.pack("<II", off, len(data)) + b"\0" * (512 - 268)
        body += data + b"\0" * (blk(len(data)) * 512 - len(data)); off += blk(len(data))
    rsce = b"RSCE" + struct.pack("<HH", 0, 0) + bytes([1, 1, 1, 0]) + struct.pack("<I", len(files))
    rsce = rsce.ljust(512, b"\0") + table + body
    up = lambda x: (x + PS - 1) // PS * PS
    hdr = bytearray(PS)
    hdr[0:8] = b"ANDROID!"
    struct.pack_into("<8I", hdr, 8, len(kernel), 0x10008000, 0, 0, len(rsce), 0, 0, PS)
    h = hashlib.sha1(); h.update(kernel); h.update(struct.pack("<I", len(kernel))); h.update(struct.pack("<I", 0))
    h.update(rsce); h.update(struct.pack("<I", len(rsce)))
    hdr[576:596] = h.digest()
    img = bytes(hdr) + kernel.ljust(up(len(kernel)), b"\0") + rsce.ljust(up(len(rsce)), b"\0")
    return img + b"\0" * (4 * 1024 * 1024 - len(img))     # partition bigger than its content, like the real one


def run(*a):
    p = subprocess.run([sys.executable, "-I", TOOL] + list(a), capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--make":
        kb = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[3] == "--kernel-byte" else 0x11
        open(sys.argv[2], "wb").write(make(kb)); return 0
    fails = 0
    def ok(name, cond):
        nonlocal fails
        print(("  ok   " if cond else "  FAIL ") + name); fails += 0 if cond else 1
    d = tempfile.mkdtemp()
    f = os.path.join(d, "factory.img"); n = os.path.join(d, "new.img"); n2 = os.path.join(d, "new2.img")
    open(f, "wb").write(make())
    ok("a factory image is 'other'", run("check", f, LOGO) == (0, "other"))
    ok("build writes a new image", run("build", f, LOGO, n) == (0, "built"))
    ok("the built image is 'ours'", run("check", n, LOGO) == (0, "ours"))
    a, b = open(f, "rb").read(), open(n, "rb").read()
    ok("same size as the partition", len(a) == len(b))
    ok("kernel bytes unchanged", a[PS:PS + 5000] == b[PS:PS + 5000])
    ok("header id changed and matches the new content", a[576:596] != b[576:596] and run("check", n, LOGO)[0] == 0)
    ok("building again from ours gives the same bytes", run("build", n, LOGO, n2) == (0, "built") and open(n2, "rb").read() == b)
    bad = bytearray(a); bad[0:8] = b"NOTANIMG"; open(n2, "wb").write(bad)
    ok("not a boot image is refused", run("check", n2, LOGO)[0] == 1)
    bad = bytearray(a); bad[600] ^= 1; bad[PS + 10] ^= 1; open(n2, "wb").write(bad)
    ok("a kernel that does not match the header id is refused", run("build", n2, LOGO, os.path.join(d, "x.img"))[0] == 1 and not os.path.exists(os.path.join(d, "x.img")))
    small = gzip.compress(factory_bmp(1000)); sp = os.path.join(d, "small.bmp.gz"); open(sp, "wb").write(small)
    ok("a picture of another size is refused (nothing may move)", run("check", f, sp)[0] == 1)
    print("%d failed" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
