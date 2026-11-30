# ZR Tools print status view (F-303), mockup A: the ZR look while a print runs, with the tab bar kept.
# Used by zr_tools.Panel as a mixin. Pause, Resume, Cancel work as on the native print page; Tune opens the
# native Fine tuning page. The native job_status page stays available (Exclude object, thumbnail, details).
import logging
import time

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib  # noqa: E402

_CSS_DONE = []


def _ensure_css():
    """F-309: a pressed print button lights up green at once (finger down) and stays lit a moment after release."""
    if _CSS_DONE:
        return
    prov = Gtk.CssProvider()
    prov.load_from_data(b"button.zr_btn:active, button.zr_btn.zr_pressed, button.zr_fb:active, button.zr_fb.zr_pressed { background-image: none; background: #35c46a; color: #0b1a10; border-color: #35c46a; }"
                        b" button.zr_fb.zr_pressed label, button.zr_fb:active label { color: #0b1a10; }"
                        b" eventbox.zr_fb_ev.zr_pressed { background-color: #2f6b4a; }"
                        b" button.zr_btn:disabled { background: #2d3944; color: #ffffff; }")
    Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_USER)
    _CSS_DONE.append(1)

PRINT_STATES = ("printing", "paused")
TXT = "<span font='15' foreground='#ffffff'>%s</span>"
DONE_TEXT = {"complete": "Print complete", "cancelled": "Print cancelled", "error": "Print stopped", "standby": "Ready"}


def _hms(seconds):
    try:
        s = int(max(0, seconds))
    except (TypeError, ValueError):
        return "--"
    return "%d:%02d" % (s // 3600, (s % 3600) // 60)


def _is_button(w):
    """True for a Gtk.Button. A stand-in Gtk (the screen tests) has no real Button type: treat it as a button."""
    try:
        return isinstance(w, Gtk.Button)
    except TypeError:
        return True


class PrintMixin:

    def _fb(self, w):
        """F-311: press feedback for any tappable widget: lights up green on finger down, stays lit 350 ms."""
        _ensure_css()
        ctx = w.get_style_context()
        if _is_button(w):
            ctx.add_class("zr_fb")
        else:
            ctx.add_class("zr_fb_ev")
            w.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.BUTTON_RELEASE_MASK)
            w.connect("button-press-event", lambda x, _e: (x.get_style_context().add_class("zr_pressed"), False)[1])
            w.connect("button-release-event", lambda x, _e: (GLib.timeout_add(350, self._pr_unpress, x), False)[1])
            return w
        w.connect("pressed", lambda x: x.get_style_context().add_class("zr_pressed"))
        w.connect("released", lambda x: GLib.timeout_add(350, self._pr_unpress, x))
        return w

    def _pr_color_name(self, color):
        try:
            from panels.zr_tools import _color_name
        except ImportError:
            from zr_tools import _color_name
        return _color_name(color)

    def _pr_progress(self):
        vs = self.st.get("virtual_sdcard") or {}
        ds = self.st.get("display_status") or {}
        p = vs.get("progress")
        if p is None:
            p = ds.get("progress")
        try:
            return max(0.0, min(1.0, float(p)))
        except (TypeError, ValueError):
            return 0.0

    def _pr_slicer_of(self, i):
        """The slicer tools that print on physical tool i (the mapping of the printer)."""
        return [t for t, phys in enumerate(self._mapping()) if phys == i]

    def show_print(self):
        self.view = "print"
        self._clear()
        w = self.w
        w["pr_state"] = self._pill("", "info")
        w["pr_layer"] = self._pill("", "info")
        w["pr_speed"] = self._pill("", "info")
        w["pr_flow"] = self._pill("", "info")
        pills = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        for k in ("pr_state", "pr_layer", "pr_speed", "pr_flow"):
            pills.pack_start(w[k], False, False, 0)
        self.root.pack_start(pills, False, False, 0)

        # job card and temperature card
        mid = Gtk.Grid()
        mid.set_column_spacing(8)
        mid.set_column_homogeneous(True)
        job = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        job.get_style_context().add_class("zr_card")
        for m in ("top", "bottom", "start", "end"):
            getattr(job, "set_margin_" + m)(0)
        w["pr_file"] = self._label("", "zr_title")
        w["pr_file"].set_halign(Gtk.Align.START)
        w["pr_file"].set_ellipsize(3)
        w["pr_pct"] = self._label("", "zr_value")
        w["pr_pct"].set_halign(Gtk.Align.START)
        w["pr_times"] = self._label("", "zr_mat")
        w["pr_times"].set_halign(Gtk.Align.START)
        w["pr_bar"] = self._tempbar()
        w["pr_bar"].set_size_request(-1, 14)
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        row.pack_start(w["pr_pct"], False, False, 6)
        row.pack_start(w["pr_times"], False, False, 0)
        job.pack_start(w["pr_file"], False, False, 6)
        job.pack_start(row, False, False, 0)
        job.pack_start(w["pr_bar"], False, False, 6)
        temps = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        temps.get_style_context().add_class("zr_card")
        w["pr_t1"] = self._label("", "zr_small")
        w["pr_t2"] = self._label("", "zr_small")
        w["pr_t3"] = self._label("", "zr_small")
        w["pr_t0"] = self._label("", "zr_title")
        w["pr_t0"].set_markup("<span font='16' weight='bold' foreground='#ffffff'>Temperatures</span>")
        for k in ("pr_t0", "pr_t1", "pr_t2", "pr_t3"):
            w[k].set_halign(Gtk.Align.START)
            temps.pack_start(w[k], False, False, 3)
        mid.attach(job, 0, 0, 1, 1)
        mid.attach(temps, 1, 0, 1, 1)
        self.root.pack_start(mid, False, False, 0)

        # the four toolheads: colour, filament, which slicer tool prints on it
        cards = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        cards.set_homogeneous(True)
        w["pr_cards"] = []
        for i in range(4):
            ev = Gtk.EventBox()
            ev.get_style_context().add_class("zr_card")
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            for m in ("top", "bottom"):
                getattr(box, "set_margin_" + m)(6)
            title = self._label("Tool %d" % (i + 1), "zr_small")
            spool = self._spool(48)
            mat = self._label("", "zr_small")
            slic = self._label("", "zr_small")
            for k in (title, spool, mat, slic):
                box.pack_start(k, False, False, 0)
            ev.add(box)
            cards.pack_start(ev, True, True, 0)
            w["pr_cards"].append({"ev": ev, "title": title, "spool": spool, "mat": mat, "slic": slic})
        self.root.pack_start(cards, False, False, 0)

        # actions
        bh = max(self.sz["btn_h"], 48)
        acts = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        acts.set_homogeneous(True)
        _ensure_css()
        w["pr_pause"] = self._button("pause", "Pause", "color3", self._pr_pause_resume)
        cancel = self._button("stop", "Cancel", "color3", self._pr_cancel)
        cancel.get_style_context().add_class("zr_btn_red")
        tune = self._button("fine-tune", "Tune", "color3", self._pr_tune_or_tool)
        w["pr_tune"] = tune
        excl = self._button("exclude", "Exclude", "color3", self._pr_exclude)   # F-321 Exclude Object on the ZR print page
        w["pr_excl"] = excl
        for b in (w["pr_pause"], cancel, tune, excl):
            b.set_size_request(-1, bh)
            b.connect("pressed", lambda x: x.get_style_context().add_class("zr_pressed"))
            b.connect("released", lambda x: GLib.timeout_add(350, self._pr_unpress, x))
            acts.pack_start(b, True, True, 0)
        self.root.pack_end(acts, False, False, 0)
        self.root.show_all()
        self._refresh_print()

    def _refresh_print(self):
        w = self.w
        if "pr_file" not in w:
            return
        ps = self.st.get("print_stats") or {}
        state = ps.get("state", "")
        prog = self._pr_progress()
        done = float(ps.get("print_duration") or ps.get("total_duration") or 0)
        kind = {"printing": "ready", "paused": "active"}.get(state, "info")
        self._set_pill(w["pr_state"], {"printing": "Printing", "paused": "Paused"}.get(state, DONE_TEXT.get(state, state or "--").title() if state not in DONE_TEXT else DONE_TEXT[state]), kind)
        info = ps.get("info") or {}
        cl, tl = info.get("current_layer"), info.get("total_layer")
        w["pr_layer"].set_text("Layer %s / %s" % (cl, tl) if cl is not None and tl else "")
        w["pr_layer"].set_visible(cl is not None and bool(tl))
        gm = self.st.get("gcode_move") or {}
        w["pr_speed"].set_text("Speed %d%%" % round(float(gm.get("speed_factor", 1.0)) * 100))
        w["pr_flow"].set_text("Flow %d%%" % round(float(gm.get("extrude_factor", 1.0)) * 100))
        name = (ps.get("filename") or "").rsplit("/", 1)[-1]
        if name.lower().endswith(".gcode"):
            name = name[:-6]
        w["pr_file"].set_text(name or "No print")
        pct = int(round(prog * 100)) if state != "complete" else 100
        w["pr_pct"].set_markup("<span font='40' weight='bold' foreground='#35c46a'>%d%%</span>" % pct)
        w["pr_bar"].zr_frac = 1.0 if state == "complete" else prog
        w["pr_bar"].queue_draw()
        if prog > 0.02 and state in PRINT_STATES:
            left = done / prog - done
            ends = time.strftime("%H:%M", time.localtime(time.time() + left))
            w["pr_times"].set_text("Elapsed %s\nLeft %s\nEnds %s" % (_hms(done), _hms(left), ends))
        else:
            w["pr_times"].set_text("Elapsed %s\nLeft --\nEnds --" % _hms(done))
        # temperatures
        active = self._active_tool()
        cur, tgt = self._temps(active if active >= 0 else 0)
        nz = "--" if cur is None else "%.0f° / %.0f°" % (cur, tgt or 0)
        w["pr_t1"].set_markup(TXT % ("Nozzle T%d   %s" % ((active if active >= 0 else 0) + 1, nz)))
        hb = self.st.get("heater_bed") or {}
        bed = "--" if hb.get("temperature") is None else "%.0f° / %.0f°" % (hb["temperature"], hb.get("target") or 0)
        ch = self._chamber_text().replace("Chamber ", "")
        z = (self.st.get("toolhead") or {}).get("position") or [0, 0, 0]
        w["pr_t2"].set_markup(TXT % ("Bed   %s     Chamber %s" % (bed, ch or "--")))
        fan = (self.st.get("fan") or {}).get("speed")
        w["pr_t3"].set_markup(TXT % ("Z %.2f mm     Fan %s" % (float(z[2]) if len(z) > 2 else 0.0, "--" if fan is None else "%d%%" % round(fan * 100))))
        # toolhead cards
        for i, c in enumerate(w["pr_cards"]):
            info_t = self._tool_info(i)
            has = bool(info_t["mat"])
            self._set_swatch(c["spool"], info_t["color"] if has else 0x303030)
            c["mat"].set_text(("%s %s" % (self._mat_name(i), self._pr_color_name(info_t["color"]))) if has else "Empty")
            sl = self._pr_slicer_of(i)
            c["slic"].set_text(("slicer " + ", ".join("T%d" % t for t in sl)) if sl else "free")
            ctx = c["ev"].get_style_context()
            if i == active and state in PRINT_STATES:
                ctx.add_class("zr_active")
            else:
                ctx.remove_class("zr_active")
            fil = self._sensor("filament%d" % i)
            self._mark_empty(c["ev"], c["spool"], (not has) or (fil is False))
        self._pr_sync_pause_btn(w.get("pr_pause"), state)
        # F-309: while paused the third button is "Resume tool" (pick the tool, temperature and purge before resuming), else Tune
        t3 = w.get("pr_tune")
        if t3 is not None:
            want3 = "Resume tool" if state == "paused" else "Tune"
            if getattr(t3, "zr_txt", None) != want3:
                t3.zr_txt = want3
                self._pr_set_button_text(t3, want3)

    def _pr_sync_pause_btn(self, b, state):
        """Pause / Resume button follows the print state; shows Pausing... / Resuming... after a press (F-307, F-309)."""
        if b is None:
            return
        want = "Resume" if state == "paused" else "Pause"
        waiting = getattr(b, "zr_wait", None)
        if waiting is not None and (state != waiting or time.time() > getattr(b, "zr_wait_until", 0)):
            b.zr_wait = waiting = None
            b.zr_txt = None
        if waiting is not None:
            busy = "Pausing..." if want == "Pause" else "Resuming..."
            if getattr(b, "zr_txt", None) != busy:
                b.zr_txt = busy
                self._pr_set_button_text(b, busy)
            b.set_sensitive(False)
        else:
            if getattr(b, "zr_txt", None) != want:
                b.zr_txt = want
                self._pr_set_button_text(b, want)
            b.set_sensitive(state in PRINT_STATES)

    def _pr_set_button_text(self, btn, text):
        btn.set_label(text)
        icon = {"Resume": "resume", "Resuming...": "resume", "Pause": "pause", "Pausing...": "pause",
                "Resume tool": "toolchanger", "Tune": "fine-tune"}.get(text)
        if icon is None:
            return
        try:
            size = self._gtk.img_scale * self._gtk.bsidescale
            btn.set_image(self._gtk.Image(icon, size, size))
            btn.set_name(icon)
        except Exception:
            logging.exception("ZR print: button icon")

    def _pr_pause_resume(self):
        state = (self.st.get("print_stats") or {}).get("state", "")
        action = "printer.print.resume" if state == "paused" else "printer.print.pause"
        b = self.w.get("pr_pause") or self.w.get("zt_pause")
        if b is not None:          # F-309: the button says Pausing... / Resuming... and waits for the printer's answer (90 s at most)
            b.zr_wait = state
            b.zr_wait_until = time.time() + 90
            b.zr_txt = None
            self._pr_sync_pause_btn(b, state)
        try:
            self._screen._send_action(None, action, {})
        except Exception as e:
            logging.exception("ZR print: %s failed: %s" % (action, e))

    def _pr_unpress(self, btn):
        btn.get_style_context().remove_class("zr_pressed")
        return False

    def _pr_tune_or_tool(self):
        if (self.st.get("print_stats") or {}).get("state", "") == "paused":
            self._resume_tool_open()
        else:
            self.show_ztune()

    def _pr_exclude(self):
        # F-321: open the object map; with fewer than 2 labelled objects say why there is nothing to pick
        try:
            n = len(self._printer.get_stat("exclude_object", "objects"))
        except Exception:
            n = 0
        if n > 1:
            self._screen.show_panel("exclude", "Exclude Object")
        else:
            self._screen.show_popup_message("No objects to exclude.\nTurn on Label objects in the slicer.")

    def _pr_cancel(self):
        buttons = [
            {"name": "Cancel print", "response": Gtk.ResponseType.OK, "style": "dialog-error"},
            {"name": "Go back", "response": Gtk.ResponseType.CANCEL, "style": "dialog-info"},
        ]
        label = Gtk.Label(hexpand=True, vexpand=True, wrap=True)
        label.set_markup("Are you sure you wish to cancel this print?")
        self._gtk.Dialog("Cancel", buttons, label, self._pr_cancel_confirm)

    def _pr_cancel_confirm(self, dialog, response_id):
        self._gtk.remove_dialog(dialog)
        if response_id == Gtk.ResponseType.OK:
            logging.debug("ZR print: cancelling print")
            self._screen._ws.api.print_cancel()

    def _pr_tune(self):
        self._screen.show_panel("fine_tune", "Fine tuning")

    # ------------------------------------------------------------------
    # F-310 ZR Z tune page (mockup A): live Z of the tool on the carriage, Speed, Flow, Fan. Every button lights up when pressed.
    # ------------------------------------------------------------------
    ZT_STEPS = ("0.01", "0.025", "0.05", "0.1")

    def _pr_fb(self, b):
        b.connect("pressed", lambda x: x.get_style_context().add_class("zr_pressed"))
        b.connect("released", lambda x: GLib.timeout_add(350, self._pr_unpress, x))
        return b

    def _zt_send(self, widget, script):
        try:
            self._screen._send_action(widget, "printer.gcode.script", {"script": script})
        except Exception:
            logging.exception("ZR Z tune: %s" % script)

    def show_ztune(self):
        self.view = "ztune"
        self._clear()
        _ensure_css()
        w = self.w
        self.__dict__.setdefault("_zt_step", "0.025")
        w["zt_state"] = self._pill("", "ready")
        w["zt_tool"] = self._pill("", "info")
        pills = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        pills.pack_start(w["zt_state"], False, False, 0)
        pills.pack_start(w["zt_tool"], False, False, 0)
        self.root.pack_start(pills, False, False, 0)
        mid = Gtk.Grid()
        mid.set_column_spacing(8)
        mid.set_column_homogeneous(True)
        # left card: live Z
        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        left.get_style_context().add_class("zr_card")
        w["zt_title"] = self._label("", "zr_title")
        w["zt_val"] = self._label("", "zr_value")
        w["zt_hint"] = self._label("Minus = closer to the bed. Live, this tool.", "zr_small")
        for k in ("zt_title", "zt_val", "zt_hint"):
            w[k].set_halign(Gtk.Align.START)
            left.pack_start(w[k], False, False, 2)
        zr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        zr.set_homogeneous(True)
        closer = self._pr_fb(self._button("z-closer", "Closer", "color3", self._zt_z, -1))
        further = self._pr_fb(self._button("z-farther", "Further", "color3", self._zt_z, 1))
        for b in (closer, further):
            b.set_size_request(-1, 46)
            zr.pack_start(b, True, True, 0)
        left.pack_start(zr, False, False, 2)
        sr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        sr.set_homogeneous(True)
        w["zt_steps"] = {}
        for st_ in self.ZT_STEPS:
            b = self._pr_fb(self._button(None, st_, "color3", self._zt_pick, st_))
            b.set_size_request(-1, 34)
            w["zt_steps"][st_] = b
            sr.pack_start(b, True, True, 0)
        left.pack_start(sr, False, False, 2)
        zero = self._pr_fb(self._button(None, "Set to 0", "color3", self._zt_zero))
        zero.set_size_request(-1, 32)
        left.pack_start(zero, False, False, 2)
        # right card: speed, flow, fan
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        right.get_style_context().add_class("zr_card")
        for key, name, step in (("speed", "Speed", 5), ("flow", "Flow", 5), ("fan", "Fan", 10)):
            w["zt_" + key] = self._label("", "zr_value")
            w["zt_" + key].set_halign(Gtk.Align.START)
            nm = self._label(name, "zr_title")
            nm.set_halign(Gtk.Align.START)
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
            col.pack_start(nm, False, False, 0)
            col.pack_start(w["zt_" + key], False, False, 0)
            row.pack_start(col, True, True, 0)
            for sym, d in (("-", -step), ("+", step)):
                b = self._pr_fb(self._button(None, sym, "color3", self._zt_pct, key, d))
                b.set_size_request(70, 44)
                row.pack_start(b, False, False, 0)
            right.pack_start(row, False, False, 2)
        hint = self._label("After the print a window asks: Save the Z offset or Do not save.", "zr_small", wrap=True)
        hint.set_halign(Gtk.Align.START)
        right.pack_start(hint, False, False, 2)
        mid.attach(left, 0, 0, 1, 1)
        mid.attach(right, 1, 0, 1, 1)
        self.root.pack_start(mid, False, False, 0)
        # bottom buttons
        acts = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        acts.set_homogeneous(True)
        back = self._pr_fb(self._button("back", "Back to print", "color2", self.show_print))
        back.get_style_context().add_class("zr_btn_green")
        w["zt_pause"] = self._pr_fb(self._button("pause", "Pause", "color3", self._pr_pause_resume))
        native = self._pr_fb(self._button("fine-tune", "Native tuning", "color3", self._pr_tune))
        for b in (back, w["zt_pause"], native):
            b.set_size_request(-1, 44)
            acts.pack_start(b, True, True, 0)
        self.root.pack_end(acts, False, False, 0)
        self.root.show_all()
        self._refresh_ztune()

    def _zt_livez(self):
        m = self.st.get("gcode_macro _WM_LIVEZ") or {}
        try:
            return float(m.get("show", 0.0))
        except (TypeError, ValueError):
            return 0.0

    def _zt_fmt(self, z):
        return "0.000" if abs(z) < 0.0005 else "%+.3f" % z

    def _zt_pick(self, step):
        self.__dict__["_zt_step"] = step
        self._refresh_ztune()

    def _zt_z(self, sign):
        step = float(self.__dict__.get("_zt_step", "0.025"))
        cur = self._zt_livez()
        self.st.setdefault("gcode_macro _WM_LIVEZ", {})["show"] = round(cur + sign * step, 4)      # shown at once, Klipper's answer replaces it
        self._zt_send(None, "SET_GCODE_OFFSET Z_ADJUST=%s%s MOVE=1" % ("+" if sign > 0 else "-", self.__dict__.get("_zt_step", "0.025")))
        self._refresh_ztune()

    def _zt_zero(self):
        self.st.setdefault("gcode_macro _WM_LIVEZ", {})["show"] = 0.0
        self._zt_send(None, "_WM_LIVE_Z_ZERO")
        self._refresh_ztune()

    def _zt_pct(self, key, delta):
        if key == "speed":
            v = int(round(float((self.st.get("gcode_move") or {}).get("speed_factor", 1.0)) * 100)) + delta
            v = max(10, min(300, v))
            self.st.setdefault("gcode_move", {})["speed_factor"] = v / 100.0
            self._zt_send(None, "M220 S%d" % v)
        elif key == "flow":
            v = int(round(float((self.st.get("gcode_move") or {}).get("extrude_factor", 1.0)) * 100)) + delta
            v = max(10, min(300, v))
            self.st.setdefault("gcode_move", {})["extrude_factor"] = v / 100.0
            self._zt_send(None, "M221 S%d" % v)
        else:
            v = int(round(float((self.st.get("fan") or {}).get("speed") or 0.0) * 100)) + delta
            v = max(0, min(100, v))
            self.st.setdefault("fan", {})["speed"] = v / 100.0
            self._zt_send(None, "M106 S%d" % int(round(v * 255 / 100.0)))
        self._refresh_ztune()

    def _refresh_ztune(self):
        w = self.w
        if "zt_val" not in w:
            return
        ps = self.st.get("print_stats") or {}
        state = ps.get("state", "")
        self._set_pill(w["zt_state"], {"printing": "Printing", "paused": "Paused"}.get(state, DONE_TEXT.get(state, state or "--")),
                       {"printing": "ready", "paused": "active"}.get(state, "info"))
        active = self._active_tool()
        n = (active if active >= 0 else 0) + 1
        w["zt_tool"].set_text("Tool %d on the carriage" % n if active >= 0 else "No tool on the carriage")
        w["zt_title"].set_markup("<span font='15' weight='bold' foreground='#ffffff'>Z offset, live (Tool %d)</span>" % n)
        w["zt_val"].set_markup("<span font='30' weight='bold' foreground='#35c46a'>%s</span><span font='15' foreground='#ffffff'> mm</span>" % self._zt_fmt(self._zt_livez()))
        gm = self.st.get("gcode_move") or {}
        fan = (self.st.get("fan") or {}).get("speed")
        for key, val in (("speed", round(float(gm.get("speed_factor", 1.0)) * 100)), ("flow", round(float(gm.get("extrude_factor", 1.0)) * 100)),
                         ("fan", round(float(fan or 0.0) * 100))):
            w["zt_" + key].set_markup("<span font='22' weight='bold' foreground='#ffffff'>%d%%</span>" % val)
        cur = self.__dict__.get("_zt_step", "0.025")
        for st_, b in w["zt_steps"].items():
            ctx = b.get_style_context()
            if st_ == cur:
                ctx.add_class("zr_btn_primary")
            else:
                ctx.remove_class("zr_btn_primary")
        self._pr_sync_pause_btn(w.get("zt_pause"), state)
