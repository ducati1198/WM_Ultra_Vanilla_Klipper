#!/usr/bin/env python3
# B-129: _WM_HUB_TANGLE pauses only for the toolhead that is printing. Usage: hub_tangle_render.py rpi_base.cfg
import sys, re, jinja2
with open(sys.argv[1]) as f:
    src = f.read()
body = src.split("[gcode_macro _WM_HUB_TANGLE]", 1)[1].split("gcode:", 1)[1]
body = re.split(r"\n\[", body, maxsplit=1)[0]
env = jinja2.Environment("{%", "%}", "{", "}")
tpl = env.from_string(body)
def run(t, state, ext, endless=True):
    pr = {"print_stats": {"state": state}, "toolhead": {"extruder": ext}}
    if endless:
        pr["gcode_macro _WM_ENDLESS_TANGLE"] = {}
    return [l.strip() for l in tpl.render(printer=pr, params={"T": str(t)}).splitlines() if l.strip()]
fail = 0
def check(name, ok):
    global fail
    print(("ok   " if ok else "FAIL ") + name)
    fail |= not ok
o = run(1, "printing", "extruder1"); check("printing tool 1, sensor 1: PAUSE + message T1 + popup + endless", o[0] == "PAUSE" and "tangle on T1" in o[1] and "_WM_ENDLESS_TANGLE T=1" in o[-1])
check("F-358: the tangle popup of T1 has Resume (_WM_POPUP_RESUME), Unload T1 (_WM_UNLOAD_GO T=1) and Close, and ends with prompt_show", any("prompt_begin Filament tangle T1" in l for l in o) and any("Resume|_WM_POPUP_RESUME|success" in l for l in o) and any("Unload T1|_WM_UNLOAD_GO T=1|info" in l for l in o) and any("Close|_WM_PROMPT_CLOSE|secondary" in l for l in o) and any(l.endswith("action:prompt_show\"") for l in o))
o = run(1, "printing", "extruder2"); check("printing tool 2, sensor 1: no PAUSE, info message only", not any(l == "PAUSE" for l in o) and len(o) == 1 and not any("prompt" in l for l in o) and "T1 is not printing (T2 is)" in o[0])
o = run(0, "printing", "extruder"); check("tool 0 = 'extruder'", o[0] == "PAUSE" and "tangle on T0" in o[1])
o = run(2, "paused", "extruder2"); check("paused, same tool: message + endless, no second PAUSE", "PAUSE" not in o and "tangle on T2" in o[0])
o = run(3, "standby", "extruder3"); check("not printing: nothing", o == [])
sys.exit(fail)
