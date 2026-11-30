# WonderMaker add-on: WM_PRINT_INFO_READ reads the end of the G-code file that is printing and keeps
# which slicer tools the print uses and their first layer nozzle temperatures, so the print start can
# purge every used toolhead (_WM_START_PURGE in rpi_base.cfg).
#
#   WM_PRINT_INFO_READ [FILE=<name in the gcodes folder>]
#
# Only the last 512 KB of the file are read: OrcaSlicer, PrusaSlicer and Bambu Studio write their
# "; filament used [mm] = a, b, c, d" line and their settings there. A tool with more than 0 mm of
# filament is a used tool. Nothing found (another slicer, a file without these lines): found is False and
# the print start purges the first tool only, as before.
#
# Layer 1 extent (purge line placement): the start of the file is read up to the second layer marker
# (";LAYER_CHANGE" for OrcaSlicer, PrusaSlicer, Bambu Studio, ";LAYER:n" for Cura) and the lowest and
# highest X and Y of every extruding move of the first layer are kept: parts, brim, skirt, prime tower.
# Nothing printed before the first layer marker counts (the slicer's own purge lines). The purge line
# macro (_WM_LINE_PURGE) puts the line beside that extent, so a wide brim is never printed over the line.
# Moves are followed in absolute and relative X/Y (G90/G91) and absolute and relative E (M82/M83), G92 E,
# and arcs (G2/G3 with I J, the real extremes of the arc). Not followed: G92 X/Y shifts, arcs with R,
# tool offsets (a fraction of a mm). At most LAYER1_MAX_BYTES of the file are read.
#
# Status (printer.wm_print_info): found (bool), tools (list of used slicer tools 0-3), temps (first layer
# nozzle temperature of every slicer tool, 0 when unknown), file (file name), layer1 (dict: found, x_min,
# y_min, x_max, y_max in mm, and file; found False when the first layer could not be measured).
# This file may be distributed under the terms of the GNU GPLv3 license.
import logging
import math
import os
import re

TAIL_BYTES = 512 * 1024
LAYER1_MAX_BYTES = 24 * 1024 * 1024   # the first layer of a big print can be a few MB; stop here at the latest
MAX_TOOLS = 4
TEMP_KEYS = ("nozzle_temperature_initial_layer", "first_layer_temperature",
             "nozzle_temperature", "temperature")
_WORD = re.compile(rb'([XYEIJ])(-?\d*\.?\d+)')


def _numbers(text):
    out = []
    for part in text.replace(";", ",").split(","):
        try:
            out.append(float(part.strip()))
        except ValueError:
            out.append(0.)
    return out


def parse_tail(text):
    """(used tools, temps) from the end of a G-code file; used is None when the file has no usage line."""
    used = None
    found = {}
    for line in text.splitlines():
        if not line.startswith(";"):
            continue
        key, sep, val = line[1:].partition("=")
        if not sep:
            continue
        key = key.strip()
        if key == "filament used [mm]":
            used = _numbers(val)
        elif key in TEMP_KEYS and key not in found:
            found[key] = _numbers(val)
    temps = []
    for key in TEMP_KEYS:
        if key in found and any(t > 0 for t in found[key]):
            temps = found[key]
            break
    if used is None:
        return None, []
    tools = [i for i, mm in enumerate(used) if mm > 0. and i < MAX_TOOLS]
    temps = [int(round(t)) for t in temps[:MAX_TOOLS]]
    temps += [0] * (MAX_TOOLS - len(temps))
    return tools, temps


def _arc_extremes(x0, y0, x1, y1, i, j, clockwise):
    """The points of an arc that can reach beyond its two end points: the four axis extremes of the circle that
    the arc really passes. Returns a list of (x, y)."""
    cx, cy = x0 + i, y0 + j
    r = math.hypot(i, j)
    if r < 1e-9:
        return []
    a0 = math.atan2(y0 - cy, x0 - cx)
    a1 = math.atan2(y1 - cy, x1 - cx)
    two_pi = 2. * math.pi
    if clockwise:
        sweep = -((a0 - a1) % two_pi)
    else:
        sweep = (a1 - a0) % two_pi
    if abs(x1 - x0) < 1e-6 and abs(y1 - y0) < 1e-6:
        sweep = -two_pi if clockwise else two_pi    # same start and end point = a full circle
    pts = []
    for k in range(4):
        ang = k * math.pi / 2.
        rel = (ang - a0) % two_pi if sweep >= 0 else -((a0 - ang) % two_pi)
        if (sweep >= 0 and rel <= sweep) or (sweep < 0 and rel >= sweep):
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def layer1_extent(lines, max_bytes=LAYER1_MAX_BYTES):
    """(x_min, y_min, x_max, y_max) of the extruding moves of the first layer, or None when the first layer
    marker or its extrusions were not found. lines: an iterable of bytes lines (an open file in binary mode)."""
    x = y = 0.
    e_last = 0.
    abs_xy = True
    abs_e = True          # Klipper's default; OrcaSlicer and PrusaSlicer write M83 before the first layer
    layer = 0
    lo_x = lo_y = hi_x = hi_y = None
    seen = 0

    def add(px, py):
        nonlocal lo_x, lo_y, hi_x, hi_y
        if lo_x is None:
            lo_x = hi_x = px
            lo_y = hi_y = py
        else:
            if px < lo_x: lo_x = px
            if px > hi_x: hi_x = px
            if py < lo_y: lo_y = py
            if py > hi_y: hi_y = py

    for raw in lines:
        seen += len(raw)
        if seen > max_bytes:
            break
        if raw[:1] == b';':
            if raw.startswith(b';LAYER_CHANGE'):
                layer += 1
            elif raw.startswith(b';LAYER:'):
                try:
                    n = int(raw[7:].strip())
                    layer = n + 1 if n >= 0 else 0
                except ValueError:
                    pass
            if layer >= 2:
                break
            continue
        if not raw or raw[:1] not in b'GM':
            continue
        code = raw.split(b';', 1)[0].split()
        if not code:
            continue
        cmd = code[0].upper()
        if cmd == b'G90':
            abs_xy = True
            continue
        if cmd == b'G91':
            abs_xy = False
            continue
        if cmd == b'M82':
            abs_e = True
            continue
        if cmd == b'M83':
            abs_e = False
            continue
        if cmd == b'G92':
            for w in _WORD.finditer(raw.split(b';', 1)[0]):
                if w.group(1) == b'E':
                    e_last = float(w.group(2))    # a G92 X/Y shift is not followed
            continue
        if cmd not in (b'G0', b'G00', b'G1', b'G01', b'G2', b'G02', b'G3', b'G03'):
            continue
        nx, ny, ne, ni, nj = x, y, None, 0., 0.
        for w in _WORD.finditer(raw.split(b';', 1)[0]):
            k, v = w.group(1), float(w.group(2))
            if k == b'X':
                nx = v if abs_xy else x + v
            elif k == b'Y':
                ny = v if abs_xy else y + v
            elif k == b'E':
                ne = v
            elif k == b'I':
                ni = v
            elif k == b'J':
                nj = v
        extruding = False
        if ne is not None:
            extruding = (ne > e_last + 1e-9) if abs_e else (ne > 1e-9)
            if abs_e:
                e_last = ne
        if extruding and layer == 1:
            add(x, y)
            add(nx, ny)
            if cmd in (b'G2', b'G02', b'G3', b'G03'):
                for px, py in _arc_extremes(x, y, nx, ny, ni, nj, cmd in (b'G2', b'G02')):
                    add(px, py)
        x, y = nx, ny
    if lo_x is None:
        return None
    return (lo_x, lo_y, hi_x, hi_y)


class WMPrintInfo:
    def __init__(self, config):
        self.printer = config.get_printer()
        self.found = False
        self.tools = []
        self.temps = [0] * MAX_TOOLS
        self.file = ""
        self.layer1 = {'found': False, 'x_min': 0., 'y_min': 0., 'x_max': 0., 'y_max': 0., 'file': ""}
        gcode = self.printer.lookup_object('gcode')
        gcode.register_command('WM_PRINT_INFO_READ', self.cmd_WM_PRINT_INFO_READ,
                               desc=self.cmd_WM_PRINT_INFO_READ_help)

    cmd_WM_PRINT_INFO_READ_help = "Read which tools the printing G-code file uses and their first layer temperatures, and the extent of its first layer [FILE=]"

    def get_status(self, eventtime):
        return {'found': self.found, 'tools': list(self.tools),
                'temps': list(self.temps), 'file': self.file,
                'layer1': dict(self.layer1)}

    def _path(self, gcmd):
        sd = self.printer.lookup_object('virtual_sdcard', None)
        name = gcmd.get('FILE', None)
        if name is None:
            return sd.file_path() if sd is not None else None
        if os.path.isabs(name) or sd is None:
            return name
        return os.path.join(sd.sdcard_dirname, name.lstrip("/"))

    def _read_layer1(self, path, gcmd):
        self.layer1 = {'found': False, 'x_min': 0., 'y_min': 0., 'x_max': 0., 'y_max': 0.,
                       'file': os.path.basename(path)}
        try:
            with open(path, 'rb') as f:
                ext = layer1_extent(f)
        except Exception:
            logging.exception("wm_print_info: first layer read failed")
            gcmd.respond_info("Print info: could not measure the first layer of %s, the purge line uses the object outlines" % (
                self.layer1['file'],))
            return
        if ext is None:
            gcmd.respond_info("Print info: %s has no first layer I can measure, the purge line uses the object outlines" % (
                self.layer1['file'],))
            return
        self.layer1.update({'found': True, 'x_min': round(ext[0], 3), 'y_min': round(ext[1], 3),
                            'x_max': round(ext[2], 3), 'y_max': round(ext[3], 3)})
        gcmd.respond_info("Print info: first layer X %.1f to %.1f, Y %.1f to %.1f mm (parts, brim, skirt)" % (
            ext[0], ext[2], ext[1], ext[3]))

    def cmd_WM_PRINT_INFO_READ(self, gcmd):
        self.found, self.tools, self.temps, self.file = False, [], [0] * MAX_TOOLS, ""
        self.layer1 = {'found': False, 'x_min': 0., 'y_min': 0., 'x_max': 0., 'y_max': 0., 'file': ""}
        path = self._path(gcmd)
        if not path or not os.path.isfile(path):
            gcmd.respond_info("Print info: no G-code file to read")
            return
        self.file = os.path.basename(path)
        self._read_layer1(path, gcmd)
        try:
            size = os.path.getsize(path)
            with open(path, 'rb') as f:
                f.seek(max(0, size - TAIL_BYTES))
                text = f.read().decode('utf-8', 'replace')
        except Exception as e:
            logging.exception("wm_print_info: read failed")
            gcmd.respond_info("Print info: could not read %s (%s)" % (self.file, e))
            return
        tools, temps = parse_tail(text)
        if tools is None:
            gcmd.respond_info("Print info: %s has no 'filament used' line, only the first tool is purged" % (self.file,))
            return
        self.found, self.tools, self.temps = True, tools, temps
        gcmd.respond_info("Print info: %s uses %s, first layer %s C" % (
            self.file, ", ".join("T%d" % t for t in tools) or "no tool",
            ", ".join("%d" % temps[t] for t in tools) or "-"))


def load_config(config):
    return WMPrintInfo(config)
