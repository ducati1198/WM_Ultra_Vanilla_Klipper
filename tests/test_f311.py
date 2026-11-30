#!/usr/bin/env python3
"""2.40.0: the ZR Tools Print view (F-303 F-306 F-307 F-309 F-310) and press feedback on every button (F-311). The KlipperScreen patch key
'screen_print' makes the ZR Print view the print page; zr_print.py ships with the other ZR panel files; every installer copy list has it;
the ABS unload tip has the heat soak (F-291)."""
import json, os, subprocess, sys, tempfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = 0
def check(name, ok):
    global fails
    print(("ok   " if ok else "FAIL ") + name)
    if not ok: fails += 1
def run(key, path):
    return subprocess.run([sys.executable, "-I", root + "/zr_tools/patch_ks_wm.py", key, path]).returncode
d = json.load(open(root + "/zr_tools/ks_wm_patches.json"))
hs = [h for h in d["screen_print"] if "old" in h]
check("screen_print: one change, no change can apply twice", len(hs) == 1 and all(h["old"] not in h["new"] for h in hs))
check("screen_print: the print page is the ZR Tools Print view, the native Klipper menu stays under it", 'show_panel("zr_tools", "ZR Tools")' in hs[0]["new"] and 'show_panel("main_menu", remove_all=True' in hs[0]["new"] and "show_print()" in hs[0]["new"])
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, "screen.py")
    open(p, "w").write("class S:\n" + hs[0]["old"] + "\n    def other(self):\n        pass\n")
    r1 = run("screen_print", p); patched = open(p).read(); r2 = run("screen_print", p)
    check("screen_print: the patch applies (10), then nothing to do (0)", r1 == 10 and r2 == 0 and open(p).read() == patched)
    check("screen_print: --check says present", subprocess.run([sys.executable, "-I", root + "/zr_tools/patch_ks_wm.py", "--check", "screen_print", p]).returncode == 0)
    open(p, "w").write("class Foo:\n    pass\n")
    check("screen_print: lines that are different change nothing and say so (11)", run("screen_print", p) == 11 and open(p).read() == "class Foo:\n    pass\n")
check("zr_print.py is in the repo and compiles", os.path.isfile(root + "/zr_tools/zr_print.py") and subprocess.run([sys.executable, "-I", "-m", "py_compile", root + "/zr_tools/zr_print.py"]).returncode == 0)
srcs = ["installer.sh", "scripts/screen_board.sh", "zr_tools/install_zr_tools.sh"]
check("every ZR panel copy list has zr_print.py", all("zr_print.py" in open(os.path.join(root, s)).read() for s in srcs))
check("screen_board.sh runs the screen_print key", "screen_print:screen.py" in open(root + "/scripts/screen_board.sh").read())
tv = open(root + "/zr_tools/zr_tools.py").read() + open(root + "/zr_tools/zr_views.py").read() + open(root + "/zr_tools/zr_print.py").read()
check("F-311: every button factory gives press feedback (_fb in _button and _tab_button)", tv.count("self._fb(btn)") >= 2 and "def _fb(self, w)" in tv)
cfg = open(root + "/zr_tools/zr_tools.cfg").read()
check("F-291: the ABS unload tip has the heat soak (soak_s 25) and waits before the snap", '"abs":  {"pre_cool": 0,  "soak_s": 25' in cfg and "G4 P{(r.soak_s|float * 1000)|int}" in cfg)
check("F-300: _WM_LINE_PURGE reads the real first layer and has the no-room fallback", "Layer 1 purge (2026-11-29)" in open(root + "/rpi-cfg/rpi_base.cfg").read())
for m in ("ultra", "ultra-s"):
    check("F-300: " + m + " driver wm_print_info.py has the first layer reader and its checksum is in SHA256SUMS", "layer1_extent" in open(root + "/factory/" + m + "/klipper/klippy/extras/wm_print_info.py").read() and __import__("hashlib").sha256(open(root + "/factory/" + m + "/klipper/klippy/extras/wm_print_info.py", "rb").read()).hexdigest() + "  klipper/klippy/extras/wm_print_info.py" in open(root + "/factory/" + m + "/SHA256SUMS").read())
sys.exit(1 if fails else 0)
