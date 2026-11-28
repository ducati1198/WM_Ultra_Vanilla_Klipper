"""rpi_pi.cfg: a section you added by hand (outside the "# ===== part" lines) is kept when the installer writes the file again (F-296)."""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(ROOT, "scripts", "wm_rpi_pi.py")
LIGHT = os.path.join(ROOT, "config", "rpi_light.cfg")
passed = failed = 0
BLK = """# my fan for personal use
[temperature_fan raspberry_fan]
pin: rpi:gpio14
sensor_type: temperature_host
min_temp: 0
max_temp: 85
target_temp: 42
control: watermark
max_delta: 3
max_speed: 1.0
min_speed: 0"""


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print("  ok   ", name)
    else:
        failed += 1
        print("  FAIL ", name)


def swap(cd, *a):
    r = subprocess.run([sys.executable, "-I", PY, a[0], cd] + list(a[1:]), capture_output=True, text=True)
    return r


def count(cd):
    t = open(os.path.join(cd, "rpi_pi.cfg")).read()
    return t.count("[temperature_fan raspberry_fan]"), t.count("# my fan for personal use")


with tempfile.TemporaryDirectory() as cd:
    p = os.path.join(cd, "mcu.txt")
    open(p, "w").write("[mcu rpi]\nserial: /tmp/klipper_host_mcu\n")
    check("set host-mcu works", swap(cd, "set", "host-mcu", p).returncode == 0)
    with open(os.path.join(cd, "rpi_pi.cfg"), "a") as f:
        f.write("\n" + BLK + "\n")
    check("your section at the end: set light keeps it once", swap(cd, "set", "light", LIGHT).returncode == 0 and count(cd) == (1, 1))
    swap(cd, "set", "light", LIGHT)
    check("set again: still once (no doubling)", count(cd) == (1, 1))
    swap(cd, "del", "light")
    check("del light: still there", count(cd) == (1, 1))
    t = open(os.path.join(cd, "rpi_pi.cfg")).read()
    i = t.index("# ===== part host-mcu")
    open(os.path.join(cd, "rpi_pi.cfg"), "w").write(t[:i] + "# ===== part other\n" + BLK + "\n# ===== end other\n\n" + t[i:])
    swap(cd, "set", "light", LIGHT)
    check("a section already in the part other: not doubled", count(cd) == (1, 1))
print("passed: %d   failed: %d" % (passed, failed))
sys.exit(1 if failed else 0)
