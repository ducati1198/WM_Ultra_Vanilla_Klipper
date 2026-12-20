# Changelog

## 2.50.11

- **F-353: the Fluidd panel is on Fluidd v1.39.0 (`panel/fluidd/fluidd-v1.39.0-zr-ace.zip`, `.patch`, `.zip.sha256`; `panel/installer.sh`; `panel/tests/run_tests.sh`; panel 1.31.0).** The Toolheads card, the Choose toolheads window, the ACE parts, the red/green lines and the pictures in macro windows are the same, now built on the current Fluidd (it was v1.38.0). Fluidd 1.39.0 reformatted much of its code, so the patch was merged onto it by hand (seven files: `App.vue`, `ActionCommandPromptDialog.vue`, `FileSystem.vue`, `Dashboard.vue`, `console/actions.ts`, `console/types.ts`, `printer/types.ts`), and the three confirm windows (start drying, stop drying, reset the tool-change counters) use Fluidd 1.39's new confirm window. What 1.39.0 brings by itself: a Z_TILT_ADJUST button in the bed mesh controls, a probe accuracy results window, new camera types (raw H.264, go2rtc and MediaMTX aligned), a metadata errors column in the file list, multi-colour spool icons (Spoolman, AFC), prompt windows that can be closed while Klipper is down, a Klipper restart that works when Klipper is not ready, and error messages for failed uploads. Checks: Fluidd build ok, type check clean, Fluidd's own 862 unit tests pass, the new patch applies to a fresh v1.39.0 clone and gives the same files. Tested by the user on the pi400. `panel/fluidd/fluidd-v1.38.0-zr-ace.patch` (the 39-part series) stays as history; the old v1.38.0 zip is gone from the folder (it is in the git history).

## 2.50.10

- **B-131: Print from the screen is no longer blocked by an empty toolhead the file does not use (`zr_tools/zr_tools.py` `_map_meta_cb` and `file_colours`, `zr_tools/zr_views.py` `_mg_meta_cb`; screen S1.5.17).** The Choose toolheads page asked Moonraker for the file data, but KlipperScreen hands the callback the whole JSON-RPC reply (`{"result": {...}}`), and the page read the colours at the top level. It found nothing and used its fallback of four plain rows, counting every tool as used, so an empty T3 stopped a file that only uses T1 ("T3 has no filament. Pick another toolhead."). Fluidd does not run this check, which is why the same file started there. Both callbacks now read `result["result"]`, and `file_colours` also reads `filament_weights` (Moonraker's grams per tool: a tool counts as used when its weight is above 0). The page now shows the file's real colours and matches each to the closest loaded toolhead, as F-208 intended. Tested on the screen board .36 with T3 empty. Found by an outside user.
- **Screen S1.5.17:** `zr_tools/zr_tools.py` and `zr_tools/zr_views.py` are screen files, so the screen version moves from S1.5.16 to S1.5.17 (the stamp `SCREEN_FILES.sha256` and the small download `screen_board_bundle/wm-screen-board.tar.gz` are rebuilt).

## 2.50.9

- **F-352: Raspberry Pi mount (printed part) in the repository (`hardware/rpi-mount/`).** `RPI_WM_Ultra_4mm.stl` holds the Raspberry Pi 4 on the printer: 176.5 x 121.5 x 9 mm, Raspberry Pi 4 hole pattern (49 x 58 mm) for M2.5 screws, slots and holes on the long arm to fix it to the printer. Print it flat in PETG or ABS, no supports. A picture and a README come with it, and the main README points to it (2.1 What you need). No change to the installer or the macros.

## 2.50.8

- **F-351: endless spool without an ACE Pro (`installer.sh` `step_endless_noace`, `step_acepro`, ACE removal; `panel/installer.sh`; `panel/scripts/wm_fluidd_categories.py`).** The endless spool macros always worked without an ACE (they then use the toolhead filament sensors alone), but the installer only added them with the ACE Pro add-on, so a printer installed with "ACE Pro: No" had no endless spool (seen on a test Pi on 2026-12-12). Now "ACE Pro: No" adds `rpi_endless.cfg` and `rpi_stats.cfg` with their include lines (endless spool switched off until you turn it on in Fluidd), also on an update. The main installer tells the panel installer what it asked (`ACE_HAVE_ACE`), so an install with endless spool only gets the ACE when `--acepro on` is used later. `--remove acepro` keeps endless spool and the statistics (the full uninstall still removes everything). Without an ACE the panel installer no longer speaks of the ACE include lines and the ACE driver restart, and the tool map macro `WM_SET_TOOL_MAP` goes to the WM Ultra Print category (no AcePro category).
- **F-350: switching the dev box on sorts the macros into the Fluidd categories (`tools/devbox/devbox.py`).** A dev box is installed with no printer board, so the install skips the Fluidd categories (Klipper is not ready) and Fluidd showed one long row of macros (seen on both dev boxes). `devbox.py on` now runs the installer's own category step once Klipper is ready (Fluidd's old macro settings are saved first; a macro you moved, recoloured, renamed or hid is never changed). `README-DEVBOX.md` says so.
- **Tests:** suite checks for F-350 and F-351; `panel/tests/test_fluidd_categories.py` (tool map without and with an ACE).

## 2.50.7

- **B-129: no false "tangle" pause when the ACE loads another slot (`rpi_base.cfg` `_WM_HUB_TANGLE`, `factory/*/config/hub.cfg`, macro patches 2.50.7).** Seen on the .35 on 2026-12-12 at 03:23: T1 and T3 (Klipper numbering T0 and T2) were printing, the ACE finished an automatic slot load (driver: "automatic disable during slot loading"), the T1 line (hub sensor path_1) moved, and the print paused with "Filament tangle on T1 (tool 2)" although that line was fine. Now each hub sensor calls `_WM_HUB_TANGLE T=n`: it pauses (and lets endless spool act) only when n is the toolhead that is printing; another line only gets a message and the print goes on. Messages say T0 to T3 (Klipper's numbering). hub.cfg now holds only the call (the old pause code and the mixed "T1 (tool 2)" text are gone); the suite fails if the macro is missing.
- **F-347: PLA unload pulls the tip out slowly (`zr_tools.cfg` `tip_recipes`).** B-128: two PLA unloads on the .35 stopped with "the filament is still in the head sensor after 3 pulls" after the tip was formed; a hand retract of 100 mm at 5 mm/s freed it. The PLA final pull is now 100 mm at 5 mm/s (was 50 mm at 60 mm/s); the ACE follows at the same speed. Heat, soak, snap and cooling are unchanged.
- **F-348: every tool name is T0 to T3, as in Klipper (macros, windows, console, ZR Tools pages, Fluidd Toolheads card).** Until now most messages, windows and screens counted the toolheads 1 to 4 (T1 to T4, "Toolhead 2", "head 3", "(tool 2)"), while Klipper, the slicer G-code and the calibration pages count 0 to 3. Now all of them say T0, T1, T2, T3: `rpi_base.cfg`, `rpi_nozzle.cfg`, `rpi_calibration.cfg`, `zr_tools.cfg`, `panel/config/rpi_ace.cfg`, `panel/config/rpi_endless.cfg`, the factory `macros.cfg`, `change_macros.cfg` and `fz-wipe-nozzle.cfg` (macro patches 2.50.7), the KlipperScreen ZR Tools pages (`zr_tools.py`, `zr_views.py`) and the Fluidd patch and zip (the card title is `T1`, no more `TOOLHEAD 2`). The slicer's own filament numbers (Orca's Filament 1 to 4) stay as the slicer shows them. Only words change: no macro parameter, saved variable or G-code command changes (they were always 0 to 3).
- **Tests:** `tests/hub_tangle_render.py` (B-129) and the suite check; the macro patch check now uses 0e17d13 / 2.50.7.

## 2.50.6

- **B-127: no false "not all on the same release" warning at the end of an update (`installer.sh`, `do_update_boards`, `release_report`).** Seen on the .35 on 2026-12-11: the update started the .36's own update in the background (about a minute), then the Release check read the .36 at once and found the old release, so the update ended with "1 thing(s) need your attention" although the .36 was on 2.50.5 a minute later. The boards whose update this run started are now read again every 5 s, up to 2 minutes, before they count as behind. A board that does not finish in time is still reported.
- **Tests:** `tests/b127_release_wait.sh` (a started board is waited for, a board not started is read once, a board that never finishes is still reported).

## 2.50.5

Fixes from the fresh install test on the test pair (pi400 new drive + test screen board .37, 2026-12-10).

- **B-121: Back to factory mode removes everything this project put on the screen board (`scripts/screen_board.sh`, screen S1.5.15).** Seen on the .37 after an uninstall: helper-script copies and `__pycache__` in `/usr/local/sbin`, `KlipperScreen.service.wm-orig`, KlipperScreen config copies in `printer_data/config/backup`, the `wm-pi-updater` ssh key. New `remove_leftovers`: every `wm-*` helper and its copies, `KlipperScreen.service*`, `wm-*` units and sudo rules, the board user's `sudo without password` line (only when it is exactly ours and the factory sudo group rule gives the same), X/udev `wm` files, `/run/.../KlipperScreen.service.d`, `Xwrapper.config` put back, the KlipperScreen config copies and log, `~/ks-backup`, `~/ks-rollback-*`, `~/wm-screen-backups`. `remove_installer_dir` deletes the downloaded installer folder last (never a git clone). The `wm-pi-updater` key goes also when an older install added it. The install now records the board's file list (`originals/files`); the uninstall compares with it and names anything still there. `~/wm-screen-backup` (factory boot picture, restore record) stays on purpose. The time zone the board had before the Pi set its own (`installer.sh` `board_sync_tz`, which runs just before the board install) is now saved as `tz_before_install` and is the one put back (the .37 stayed on Toronto time after the uninstall).
- **B-126: a power cut during Back to factory mode no longer leaves the screen on the boot logo (`scripts/screen_board.sh`, `do_restore`).** Seen on the .37 on 2026-12-11: the board was unplugged after KlipperScreen was removed and before the factory services were switched back on, so nothing drew the screen after the restart. The factory services are now switched on for the next start (not started) before anything is removed.
- **B-122: no false Fluidd-categories warning on a new install without the main board (`installer.sh`, `panel/installer.sh`).** `step_fluidd_categories` waits for Klipper (`[SECONDS]`), and when Klipper is not ready it says so once and points to `--first-start`. `--first-start` now sets the categories. New option `./installer.sh --fluidd-categories` (waits up to 90 s).
- **B-123: the screen board is installed at the very end, after the plan (`installer.sh`).** The board install ran in the questions, before the plan was shown. It is now listed in the plan and done last, over ssh; if it fails the warning gives `./installer.sh --screen-board user@host`.
- **B-124: the ultra backup keeps the oldest copy of each file (`scripts/wm_ultra_backup.py`).** With 7 copies of one file from one install the original was pruned. Now the oldest copy is never pruned and the size cap skips it too.
- **B-125: the ACE Pro / Fluidd panel no longer prints its own end screen inside the main install (`panel/installer.sh`, `installer.sh`).** Run from the main installer (`ACE_FROM_MAIN=1`) the panel installer hands its warnings back to the main install's summary and skips its "Next / Undo / Things to look at" block and the "no untouched copy of Fluidd" note.
- **Suite fix:** `tests/test_screen.py` uses a stand-in for `cairo` when the machine has none (a fresh install has no python3-cairo; 21 errors in the quick check on the new pi400 drive); the macro render tests (jinja2) run with Klipper's own python (`~/klippy-env`) when the system python has no jinja2 (`WM_PY_J`, main and panel suite).
- **Tests:** suite checks for B-121 (Back to factory mode deletes the downloaded installer folder; fake system folders: copies removed, factory files kept, leftovers named; the time zone from before the Pi's own), B-126 (services switched on before the removal), B-122, B-123, B-125, and `tests/test_ultra_backup.py` for B-124.

## 2.50.4

- **B-120: the boot picture now reaches a screen board on its first update after 2.50.1 (`scripts/screen_board.sh`, screen S1.5.14).** The user's production screen board was updated from 2.50.1 to 2.50.3 and kept the WonderMaker boot picture. A screen board update does its copy step with the board's OWN, older script (here 2.50.1), and F-344d had put the boot picture step only in that copy step, so it never ran. Only the last step (`--post-update`: permissions, version marks) runs with the new script. The boot picture step is now also in that step: it saves the factory boot partition first, writes the nozzles picture once, and skips when a factory copy is saved; an update started with `--no-boot-picture` passes it on. Test: `--post-update` on a board that never had the picture writes it with the factory copy saved, a second run and `--no-boot-picture` leave the partition alone (fails on 2.50.3). Checked on the user's test screen board .37 too, with a copy of its real factory boot partition: factory copy saved byte for byte, the result is the same nozzles image as on the board.

## 2.50.3

- **B-119: a screen board update no longer ends with a syntax error (`scripts/screen_board.sh`, screen S1.5.13).** Seen on the user's test screen board: `screen_board.sh --update` printed *Updated to S1.5.12*, then *syntax error near unexpected token `done'* and exit code 2. Bash reads a script while it runs; the update copies the new installer folder over the old one (a folder that is not a git clone), which rewrites the running script, and after the update bash went on reading the new file at the old place. The update itself was complete. Now the whole option dispatch at the end of the script is one brace group that ends in `exit`: bash reads it completely before it runs and stops before reading more. The Update button (which runs its own copy) was not affected. Test: an update that copies a longer `screen_board.sh` over the running one ends with exit 0 and no syntax error (fails on 2.50.2).

## 2.50.2

Clean filament tips with the ACE Pro. Tested on the user's ZR Ultra-S (main Pi): PLA tip clean, no blob, out of the head on the first pull; PETG and ABS use the same method (accepted by the user without a separate test).

- **F-346: tip forming fitted to the hotend, the ACE pulls along (`zr_tools/zr_tools.cfg` = screen S1.5.12, `panel/config/rpi_ace.cfg`).** Measured on the WonderMaker hotend from the nozzle tip: hot part 0-21 mm, heatbreak 21-26.5 mm, cold part 26.5-41 mm, extruder gears at 64 mm. The old recipes (28 mm snap, three 8 mm back and forth cooling moves, 45 mm pull) left a blob on the tip that could not pass the gears, and the ACE Pro held the filament against the snap. Now every recipe in `tip_recipes` (`_WM_LOAD_SETTINGS`) snaps 29 mm, has `cool_moves` 0 (the tip stays still in the cold part while the nozzle cools; PLA waits 2 s instead of 4) and pulls 50 mm. `ACE_WM_UNLOAD` calls `_WM_UNLOAD_TIP ... ACE=1`; with `ace_follow: 1` in the recipe the snap and the final pull are wrapped in `ACE_ROLLBACK_ASSIST START=1 ... / START=0`, so the ACE pulls back together with the extruder (speed: the lower of the extruder speed and the new `tip_ace_speed`, 45 mm/s). An unload without the ACE is unchanged apart from the recipe values. New optional recipe value `cool_speed_last`: cooling moves slow down from `cool_move_speed` to it.
- **F-344d: a screen board update writes the boot picture once (`scripts/screen_board.sh`, `update_boot_picture`).** 2.50.1 wrote the nozzles boot picture only in a full KlipperScreen install, so a board that was only updated (the user's .36) kept the WonderMaker picture. Now `--update` (and the Update button) runs the same boot picture step once on a board that has no saved factory copy yet: it saves the factory partition first, then writes the nozzles picture (you see it at the next start). Once a factory copy is saved the update never writes it again; `--no-boot-picture` skips it. Test: an update writes it once with the factory copy saved, a second update leaves the partition alone.
- **Suite fix (`scripts/wm_ultra_backup.py`, `tests/`):** the 6 ultra backup checks failed in a full suite run on the test Pi because the run itself fills the card for a while and the backup helper's disk guard (under 2 GB free: nothing written) stopped them. In test mode only (`WM_INSTALLER_TEST=1`) the helper now reads the free space from `WM_TEST_FREE_MB`, which those checks set; the python tests fake a roomy disk except in the disk guard test. On a real Pi nothing changes.
- **Tests:** `tests/test_tip_recipes.py` (ACE starts before and stops after the snap and the pull, never faster than `tip_ace_speed`; no ACE lines without `ACE=1`; every recipe without cooling moves; the slowing moves) and a panel check that the ACE unload passes `ACE=1`.

## 2.50.1

The screen board shows the Vanilla Klipper nozzles picture while it starts, and gives the factory picture back when KlipperScreen is uninstalled. Tested on the user's test screen board (.37): picture, install and uninstall.

- **F-344: boot picture (screen S1.5.11, `scripts/screen_board.sh`, new `zr_tools/wm_bootlogo.py` and `zr_tools/boot_logo_nozzles.bmp.gz`).** The boot partition of the screen board (partlabel `boot`) holds the kernel and a Rockchip resource image with `logo.bmp` (boot loader) and `logo_kernel.bmp` (kernel). The install (new step after the rescue tool, `install_boot_picture`) saves the board's own partition once as `~/wm-screen-backup/boot-picture/boot_factory.img`, swaps the two pictures for the nozzles picture (same size, so nothing moves), recomputes the boot image id, writes it and reads it back (on a mismatch it writes the old partition back). The kernel and device tree stay byte-identical. `--no-boot-picture` skips it.
- **F-344b: Uninstall KlipperScreen / Factory mode puts the factory boot picture back (`restore_boot_picture`).** It runs first, while the board user still has its sudo rule. It writes only a saved copy that is a boot image of the exact partition size and has the board's own kernel; it skips when the factory picture is already there and never stops the restore.
- **New command:** `screen_board.sh --boot-picture status|install|restore` (with `--dry-run`).
- **Tests:** `tests/test_bootlogo.py` (a made-up boot image: pictures swapped, kernel untouched, broken images and other picture sizes refused) and suite checks for the install, a second install, the dry run, the factory restore order, a copy with another kernel and `--no-boot-picture`. In test mode the script never sees a real boot partition.

## 2.50.0

Filament change in one go, clearer load and unload windows, purge lines that fit a full bed, and a safe stop when the bed probing fails. All tested on the user's ZR Ultra-S (main Pi and screen board) and on the pi400 test pair.

- **F-341: filament change in one go (`rpi-cfg/rpi_base.cfg`, `zr_tools/zr_tools.cfg`, `panel/config/rpi_ace.cfg`, screen S1.5.10 `zr_tools/zr_tools.py`, panel 1.30.3).** No new button: the Unload window (`_WM_UNLOAD_SHOW`, and the touchscreen Unload page) has the choice **Unload only** / **Unload, then load new** (new `_WM_UNLOAD_MODE`; `_WM_UNLOAD_GO CHANGE=1`), and the B-116 load window has **Change it now** (`_WM_LOAD_CHANGENOW`, `_WM_LOAD_CHANGED`: the load list goes on after it). The unload of a tool being changed is not parked and keeps its heater (`_WM_CHANGE.keep`, read by `_ZR_RETRACT`, `_WM_ACE_UNLOAD_FULL` and the ACE unload ticks). The tool then waits at the purge location (`_WM_CHANGE_SWAP`, window `_WM_CHANGE_SHOW` drawn by `_wm_change_watch` every 2 s when something changes): no ACE = pull the old filament out, push the new one in (auto load on: it loads by itself; off: **Load**, green only when the head sensor sees filament); ACE = swap the spool in the slot, then **Load** (`ACE_WM_LOAD`). Material buttons PLA 220 / PETG 240 / ABS 260 / Same (`_WM_CHANGE_MAT`, saved as the tool's material). `_WM_INSERT` loads during a change, purges at the higher of the old and new temperatures (`_WM_CHANGE_PURGING`, red Please wait bar), then `_WM_CHANGE_DONE` (Close, or **Next: T2** / **Stop the list** in a list, where the next tool pre-heats in its dock). Waiting 5 min = 150 C, 10 min = heater off, **Heat again** (`_WM_CHANGE_HEAT`); **Cancel** (`_WM_CHANGE_CANCEL`) = heater off, tool parked, rest of the list dropped. A head with nothing in it is picked up and heated directly (`_WM_CHANGE_PICK`). The touchscreen Unload page fits on one screen, start button blue.
- **B-116: a load no longer skips a full head silently (`rpi-cfg/rpi_base.cfg`, `zr_tools/zr_tools.cfg`).** Reported by a user without an ACE: Load right after Unload did nothing (the filament was still in the head). The load list now waits on the window *Load: T1 still has filament* (`_WM_LOAD_SKIP`: Change it now, Check again, Skip T1, Cancel load; `_WM_LOAD_RECHECK`, `_WM_LOAD_SKIPONE`, `_WM_LOAD_CANCEL`). Without an ACE, the end of an unload opens *Unload T1: pull the filament out* for each tool whose head sensor still sees filament (`_WM_PULLOUT_ASK`, `_WM_PULLOUT_DONE`, `_wm_pullout_watch`: closes by itself when the sensor is clear, 10 min at most). Every load and unload message counts T1 to T4 (six lines said T0 to T3).
- **F-342: purge lines in one straight row (`rpi-cfg/rpi_base.cfg`, `_WM_LINE_PURGE`).** On a nearly full bed the stacked start purge lines (25 mm + 6 mm per extra head) did not fit and every head only pushed at the purge location. Now the lines go one after the other in one straight row (25 mm of room, `row_gap` 10 mm), shortened to fit the side if needed (not under `row_min_line` 25 mm, the rest pushed first); the push stays the last resort. New `_WM_PURGE_SETTINGS` variables `row_gap`, `row_min_line`.
- **F-343: Bed Leveling and Bed Screws stop safely (`rpi-cfg/rpi_calibration.cfg`).** `WM_BED_LEVELING` and `WM_SCREWS_CAL` use the shared *please wait / stopped* window (`_WM_WIN_WAIT` / `_WM_WIN_DONE`, like Bed PID). When a probe point fails ("Probe samples exceed samples_tolerance") every heater and the part fan go off at once, the bed goes to Z 50 and *Bed Leveling: stopped* opens; before, the bed and the nozzle stayed hot over the bed until the idle timeout. First Run Calibration keeps its own window.
- **Tests:** render checks for all four (load window buttons, pull-out window per head, unload choice and change button, no park and KEEP for the changed tool, swap window with and without auto load, the straight row and the stacked lines, the bed leveling window inside and outside First Run Calibration).

## 2.49.1

- **B-114: two macros had no Fluidd category (`panel/scripts/wm_fluidd_categories.py`, panel 1.30.2).** `WM_ESTEP_CAL` (E-step calibration) now goes into **RPI Calibration** and `WM_NOZZLE_CLEAN` (Nozzle Clean window) into **WM Ultra Filament**, as chosen by the user. Before, both showed in Fluidd without a category. A macro you moved yourself is still left alone. Test added in `panel/tests/test_fluidd_categories.py`.

## 2.49.0

The ZR Ultra-S chamber heater can be PID-tuned and saved again, with windows like Bed PID, from Fluidd and from the screen board.

- **F-338: the chamber heater's PID can be saved (`factory/ultra-s/config/printer.cfg`, `zru-s.cfg`, `scripts/wm_pidcfg.py`).** Klipper's `SAVE_CONFIG` refuses to save a value that an included file sets ("conflicts with included value"), and `zru-s.cfg` set the chamber's `control` and `pid_Kp/Ki/Kd`, so a chamber PID result could never be saved. A new Ultra-S install now has the whole `[heater_generic chamber]` section in `printer.cfg`, right under `[verify_heater heater_bed]` and above the SAVE_CONFIG block; `zru-s.cfg` keeps `[verify_heater chamber]`, the chamber fans and the rest. On an Ultra-S from before 2.49.0 the update step "PID settings where Klipper can save them" (`--pid-cfg`, also offered by `--doctor`) moves the chamber's `control` and `pid_Kp/Ki/Kd` (your own values) into a `[heater_generic chamber]` of `printer.cfg`, above SAVE_CONFIG; every other chamber line stays in `zru-s.cfg`; both files are copied first (`<file>.wm-before-pidcfg-<time>`). The chamber was left out of that step since 1.23.47 because WonderMaker's Klipper multiplied the chamber reading by 1.18 while heating; vanilla Klipper does not (see `chamber_test/README.md`).
- **F-339: new `WM_CHAMBER_PID` with windows (`rpi-cfg/rpi_calibration.cfg`).** Same windows as `WM_BED_PID`: pick 40, 50 or 60 C (default 50), What it does, a Please wait window while `PID_CALIBRATE HEATER=chamber` runs (no homing, no moves; 20 to 40 minutes), then the old and the new Kp, Ki, Kd with **Save and restart** or **Do not save**. Macros `WM_CHAMBER_PID` (`TARGET=30..60`, `CONFIRM=1` runs without windows), `_WM_CHAMBERPID_INFO`, `_START`, `_RUN`, `_RESULT`, `_SAVE`, `_CANCEL`. It stops with a clear message on a printer without a chamber heater (the Ultra). In Fluidd it is in the **RPI Calibration** category (`panel/scripts/wm_fluidd_categories.py`, panel 1.30.1); `_WM_CAL_HELP` lists it on an Ultra-S.
- **Screen S1.5.9 (`zr_tools/zr_tools.py`):** a **Chamber PID** tile on the Calibration & Tools > Machine page, only on a printer with a chamber heater; it opens the same windows.
- **Tests:** render checks for the new windows, the factory Ultra-S files, and the chamber move of `--pid-cfg` on a printer from before 2.49.0 (fixture `tests/fixtures/zru-s_before_2_49_0.cfg`).

## 2.48.0

The Fluidd panel project is part of this repository: one release, one Update entry, one test suite for the Pi, the screen boards and the panel.

- **Panel merged into `panel/`** (from wm-ultra-fluidd-acepro-panel f00114c, its git history kept; its old Fluidd copy `old_backup/` and its own release workflow left out). Panel 1.30.0, release 2.48.0.
- **Fluidd web page (`installer.sh`, `panel_get`):** the panel build comes from `panel/fluidd/` (checksum checked), no longer downloaded from the panel repository's `main` at update time. A printer only gets the panel of the release it updates to.
- **ACE Pro (`ace_dir`, `step_acepro`):** the driver, its config and the panel installer run from `panel/`; no more `git clone`/`git pull` of the panel repository. The panel installer moves Klipper's three ACE links (`ace`, `temperature_ace.py`, `virtual_pins.py`) to `panel/extras` on the first 2.48.0 update. The old download `~/wm-ultra-fluidd-acepro-panel` is left in place (unused). `--remove acepro` never deletes `panel/`.
- **Panel update watcher retired (`step_panel_updater`):** `wm-panel-update.path` and `.service` are disabled and removed once (copies in `~/ultra-backup/installer/panel-update-units-<time>`).
- **Folder rename (`migrate_installer_folder`):** when the installer folder is renamed to lower case, Klipper's ACE links follow it.
- **Tests:** new checks for 2.48.0, and the panel's own 205 tests run inside the suite. No screen file changes (screen stays S1.5.8); the screen download bundle is rebuilt for the new version files.

## 2.47.6

The F-337 line now also reaches a board whose update was started by the Update button.

- **B-113: F-337 was missed when the Update button ran the older script (`scripts/screen_board.sh`, `do_post_update`).** The Update button on a screen starts the root copy of the script, which is the OLD one until the update has finished; the 2.47.5 call sat only in the update path, so the .36 became S1.5.7 without `auto_open_extrude: False`. The step that always runs with the NEW script (`do_post_update`) now calls `ks_no_auto_extrude` too (same rules: once, never over a value you chose, KlipperScreen restarted when the file changed outside an update).
- **Screen S1.5.8:** `scripts/screen_board.sh` is a screen file, so the screen version moves from S1.5.7 to S1.5.8.

## 2.47.5

A filament tangle (or any pause) no longer throws the screen onto KlipperScreen's own Extrude page: the ZR Tools print view stays.

- **F-337: `auto_open_extrude` is set to False on a screen board (`scripts/screen_board.sh`, new function `ks_no_auto_extrude`).** KlipperScreen's own `state_paused()` opens its native Extrude page on every pause because `auto_open_extrude` is on by default; a tangle on the main printer sent the .36 there. The install and every screen update now write `[main] auto_open_extrude: False` into `KlipperScreen.conf` once, above the saved-settings marker, and only when neither `[main]` nor the saved settings already have a value, so a choice made on the screen's settings page ("Auto-open Extrude On Pause") is kept. A copy of the file is made first (`backup/KlipperScreen.conf.wm-before-install-<date>`).
- **Screen S1.5.7:** `scripts/screen_board.sh` is one of the screen files, so the screen version moves from S1.5.6 to S1.5.7 (the stamp `SCREEN_FILES.sha256` and the small download `screen_board_bundle/wm-screen-board.tar.gz` are rebuilt).

## 2.47.4

Fluidd panel 1.29.1 reaches the printers, and the Fluidd card gets a Check update button. No macro and no screen file changes (screen stays S1.5.6).

- **Every PLA type shows 220 C in the Fluidd panel (F-335, panel 1.29.0).** F-279 only changed the touchscreen and KlipperScreen table; the Fluidd Toolheads card has its own material list that still said PLA 210, PLA Silk 215, PLA Matte 210, PLA Metal 215, PLA+ 215 and Marble 210. All six are 220 now, and a toolhead with no saved temperature starts at 220. A spool that already has 210 saved keeps it until its material is picked again. Tested good on the pi400 by the user, 2026-12-03.
- **Check update button in the Fluidd panel (F-336, panel 1.29.1).** On the versions line of the Toolheads card, next to **Update now**: it asks GitHub right away if a new version exists and says "New version found: X" or "Checked: you have the newest version". Before, the card only showed what Moonraker had checked earlier.
- **Why a release:** the Fluidd update button only watches this installer (one update entry), so a panel change on its own was never offered. The panel now ships with an installer release.

## 2.47.3

The heads are half hot when their purge line comes, and a PLA unload from a cold head works. Both are tested good on the main printer (.35) by the user, 2026-12-03.

- **F-333: every toolhead the print uses is heated to 140 C just before the start purge lines (`rpi-cfg/rpi_base.cfg`, `_WM_START_PURGE_RUN`, `_WM_WIPE_PURGE_GO`).** All used heads get the 140 C target at the same moment, with no wait. Each head except the last is turned off after its own purge (this already existed); a head with no filament (skipped) is now also turned off. The last head stays on and draws its line as before. The Fluidd switch `Purge_Line_Every_Toolhead` still decides which heads take part.
- **F-334: the PLA tip recipe holds the full temperature 15 s before the snap (`zr_tools/zr_tools.cfg`, `variable_tip_recipes`, `soak_s: 15`, B-113).** A PLA unload from a cold head on the .35 left the filament in the head sensor; the retry from a warm head worked. `_WM_UNLOAD_TIP` is unchanged (it already supports `soak_s`, ABS uses 25 s).
- **Screen S1.5.6:** `zr_tools/zr_tools.cfg` is one of the screen files, so the F-334 change moves the screen version from S1.5.5 to S1.5.6 (the stamp `SCREEN_FILES.sha256` and the small download `screen_board_bundle` are rebuilt). A screen board gets the new file at its next update. No other screen file changed.

## 2.47.2

A screen board now gets the newest KlipperScreen patches even when its update is started by its own older script (B-111 follow-up, found on the test screen board .37 after the 2.47.1 update).

- **Screen S1.5.5: the board patches KlipperScreen with the NEW list (B-112), `scripts/screen_board.sh` (`do_post_update`).** An update of a screen board is started by the script that is already on the board, and that older script patches KlipperScreen's own files (`ks_includes/widgets/prompts.py` and the others) with its own older list. A patch added in a newer version was skipped: the .37 had the new files and S1.5.4, but no red `DANGER` and green `DONE:` lines (`prompts4`) until `--doctor --fix-all` was run by hand. Every update already runs the NEW script with `--post-update` at the end; that step now also applies all the ZR changes inside KlipperScreen's own files with the new list, and restarts the screen only when it is run on its own (inside an update the restart of step 4 follows). Nothing else changes for a board that is already current. The .36 (screen S1.5.3) gets the red/green lines with its next update, with no extra command.
- A suite check builds a fake board, runs the new script's `--post-update`, and looks that a KlipperScreen file is patched.
- No macro, no Pi file and no printer setting changed in 2.47.2.

## 2.47.1

The red and green window lines now reach the screen boards. Found when the test pair was updated to 2.47.0: the .37 said "up to date (screen S1.5.3)" and still had the old KlipperScreen files.

- **Screen S1.5.4 (the screen boards update again).** A screen board updates only when the screen version number changes. 2.46.0 added the red `DANGER` and green `DONE:` lines of the Extruder Setup warning (KlipperScreen patch `prompts4`, `zr_tools/ks_wm_patches.json`, `zr_tools/patch_ks_wm.py`) and 2.47.0 rebuilt the screen bundle, but the number stayed S1.5.3, so no screen board (.37, .36) took the new files. `SCREEN_VERSION` is now S1.5.4. A board on S1.5.3 gets the files with `./installer.sh --update` on its Pi (or the Update button), as any screen update.
- **A test that stops this from happening again (`scripts/screen_stamp.sh`, `SCREEN_FILES.sha256`, `tests/run_tests.sh`).** `SCREEN_FILES.sha256` holds a fingerprint of the screen files next to the screen version. The suite fails when a screen file changed and the version did not, and says to bump `SCREEN_VERSION` first; `bash scripts/screen_stamp.sh --write` refuses the same way.
- No macro, no Pi file and no printer setting changed in 2.47.1.

## 2.47.0

Nozzle heat growth in the First Run Calibration: a better order, wiping while the nozzle cools, a failure that keeps what passed. Asked for after the first calibration on the main printer (RPi4 .35) failed at the heat growth step. Built on the pi400.

- **Heat growth is step 7, nozzle PID step 8 (F-332), `rpi-cfg/rpi_calibration.cfg` (`_WM_FIRST_RUN_CAL`, `_WM_FRC_GROWTH`, `_WM_FRC_AFTER_GROWTH`, `_WM_FRC_PID_FINISH`).** The nozzle PID leaves filament in the tip, which spoils the touches, so the heat growth now comes first.
- **A failed heat growth keeps steps 1 to 6 (F-332) (`_WM_FRC_GROWTH_FAILED`, `_WM_FRC_GROWTH_SAVE`, `_WM_FRC_RESUME_CHECK`, `_WM_FRC_RESUME_ASK`, `_WM_FRC_RESUME`, `_WM_FRC_RESUME_GO`).** Window "Heat growth failed" (steps 1 to 6 passed, the reason, Save and Restart / Not now / Close). After the restart a window "Continue First Run Calibration" (Start / Not now) runs nozzle clean, heat growth, nozzle PID. The deviation from the plan: no new Klipper module, the existing wait window watcher (`_WM_WIN_WATCH_RUN`) opens the failure window when a step dies.
- **The nozzle is wiped while it cools (F-332) (the existing `_WM_WIPE_COOL`, also used by Insert, Load and Unload).** The slow and fast wipe repeats without a stop every time the nozzle cools from 250 to 140 C in the heat growth calibration, and once more down to 140 C before the tool is parked.
- **Touch places (F-332) (`_WM_Z_TOUCH` X=).** Hot touch 1 at X150, cold touch at X148, hot touch 2 at X152, so a touch never lands on the blob of the one before.
- **The "Heat growth: please wait" window closes (F-332) (`_WM_GROWTH_END_WIN`).** A heat growth run on its own ends with a window "Heat growth done" (the value, Z moved at 220 and 260 C, Close), or "Heat growth failed" (the reason, Run again, Close).
- **A stopped calibration lifts Z to 50 (F-332) (`_WM_Z_SAFE`, `_WM_ZHOT_UNPULL`, `_WM_WIN_WATCH_RUN`, `_WM_WIN_STOP`).** Heaters off, fan off, Z to 50 when Z is homed and nothing prints, no parking. Every calibration that uses the wait window is covered. A filament pulled back for the touches is pushed back first while the nozzle is hot. A failed nozzle PID (step 8) shows the generic "stopped" window.
- **Test suite does not start on a full disk (`tests/run_tests.sh`).** A run needs about 12 GB in /tmp and leaves it behind when it stops early; it now stops at once with a message when less than 14 GB is free (`WM_TESTS_MIN_FREE_GB` changes the limit, 0 switches it off).
- **Extruder Setup stopped by a hard error switches the tool change check back on (B-104) (`rpi-cfg/rpi_nozzle.cfg`: `_WM_MATCH_STATE` new `phase` and `pending`, `_WM_MATCH_RUN`, `_WM_MATCH_STEP`, `_WM_MATCH_AFTER`, `_WM_MATCH_FINISH`, `_WM_MATCH_STOP`, new `_WM_MATCH_WATCH` and `_WM_MATCH_WATCH_RUN`).** A Klipper error in the homing or in a tool pick stopped the chain of macros before `_WM_MATCH_STOP`, so `is_nozzle_setting` stayed 1. The watcher runs when Klipper is free: if the matching is marked running and no pick waits for its timer, it calls `_WM_MATCH_STOP` ("Matching stopped" window, check on again).
- **README:** the Status paragraph no longer carries the "tested on the wm-ultra-rpi setup", "ZR Ultra (not S) untested" and "needs tweaking" sentences. New Quick start order: hardware first (USB cable to the main board, screen board 24 V), then the SD card, then the installer with the main board already connected. New "How it works" picture (KlipperScreen is on the optional screen board, not in the Pi box).
- **Test suite:** render tests for all new macros (212 macros render and behave).

## 2.46.0

First Run Calibration asks first whether Extruder Setup was done. Asked for while the first calibration ran on the main printer (RPi4 .35). Built on the pi400.

- **A red warning window opens first when you press First Run Calibration (F-331), `rpi-cfg/rpi_calibration.cfg` (`_WM_FRC_WARN`, `_WM_FRC_OPEN`).** "WARNING: Extruder Setup": make sure Extruder Setup was done, wrong tool head ids can put any of T0 to T3 in the wrong dock and this can damage the printer. If the printer has not recorded Extruder Setup as done, the window says so in red and shows a red **Extruder Setup** button (and **Continue anyway**); if it is recorded, the window says so in green and **Continue** opens the old First Run Calibration window (what it does, Start), now the macro `_WM_FRC_OPEN`. First Run Calibration itself does not do Extruder Setup (a wrong comment in the file said it did; corrected).
- **Extruder Setup records that it finished (F-331), `rpi-cfg/rpi_nozzle.cfg`.** When all ids were already right, or Apply wrote them, it saves `wm_extruder_setup = 1`. A printer that never recorded it shows "NOT recorded as done" until Extruder Setup is run once.
- **Red and green lines in macro windows, KlipperScreen: new patch key `prompts4` (`zr_tools/ks_wm_patches.json`, `scripts/screen_board.sh`).** A line that starts with `DANGER` is red and a line that starts with `DONE:` is green, in the same writing as the other windows; the window "WARNING: Extruder Setup" has the Nozzle clean window colours (red, green and dark buttons). Fluidd does the same with the panel 1.28.0 (`wm-ultra-fluidd-acepro-panel`); an older Fluidd shows these lines as plain text.
- **Test fixes of 2.45.1.** The Shake&Tune repair test also looks in the `backup/` folder where the installer moves its copies.

## 2.45.1

Two things the fresh install of 2.45.0 on the main printer (RPi4 .35, new SD card) showed. Built on the pi400.

- **Shake&Tune no longer stops Klipper at the start (F-329, bug B-109), `installer.sh` (`shaketune_importlib_fix`).** Shake&Tune's code uses `importlib.util` but only imports `importlib`. It worked on the pi400 because another module had loaded `importlib.util` first, but on the real printer config Klipper stopped with `module 'importlib' has no attribute 'util'` and stayed in the error state. The installer now writes a 4-line Klipper module `~/klipper/klippy/extras/wm_importlib_fix.py` and puts `[wm_importlib_fix]` at the top of `shaketune.cfg`, so `importlib.util` is loaded before Shake&Tune. Shake&Tune's own files are not changed (Moonraker's update manager sees no changes). An older `shaketune.cfg` gets the section on `--update` (a copy `shaketune.cfg.wm-before-importfix-...` is kept); `--remove shaketune` deletes the module too.
- **ACE Pro: no false "NOANCHOR" warning on the Pi (F-330, bug B-110), `wm-ultra-fluidd-acepro-panel` 1.27.1 (`scripts/ace_hooks.py`).** The Pi's extruder0..3.cfg call `_WM_INSERT`, which already has the three ACE hooks inside (`_WM_ACE_HEAD`, `_WM_ACE_GRAB`, `_WM_ACE_HEAD_DONE`, only when the ACE macros exist). The check looked for the factory lines instead and said "the ACE load hooks were not added" on all four files. It now sees that the hooks are built in and reports OK; the files are not touched. The ACE feed assist was working all along.

## 2.45.0

The installer knows the new load cell board firmware V3 (project wm-load-cell-mcu 1.0.16). Tested on the main printer (RPi4 .35): V3 is on its CELL board; 6 bench runs of 300 touches with nothing moving gave 8 false touches in 1800 (the factory firmware's V2: 28 in 300); a full offset calibration had 0 retries in 240 touches (before: 15 in 271).

- **The doctor accepts firmware V2 and V3 (F-327), `installer.sh`.** Before, a board on V3 would have shown "not firmware V2" and offered a flash. Now V3 is "ok", V2 is "ok" with a note that V3 is newer (`./installer.sh --load-cell`, option 1), and anything else is a problem.
- **Texts say "newest firmware", `installer.sh`, `README.md` (4.1b, the anchor is now `#41b-load-cell-board-firmware`), `factory/README.md`, `docs/DIFFERENCES.md`, `docs/MACROS.md`.** The install step still flashes whatever `firmware/LATEST` of wm-load-cell-mcu names (now V3); a board on V2 is offered V3, always with a question.
- **Test suite:** the load cell section uses a project stub with V3 as newest; new check: a board on V2 is offered V3 and a run without questions does not flash; a board on V3 is left alone; the doctor check looks for both firmware lines.

## 2.44.0

Klipper runs in the system Python 3.11 and the load cell driver is readable Python. Tested on the main printer (RPi4 .35): a full offset calibration on Python 3.11 with the new driver, 271 XY touches and 15 retries (5.5%), no errors, offsets within 0.014 mm of the saved ones, hot Z saved. The factory driver measured 3.8% to 7.8% in earlier runs.

- **The load cell driver is plain Python (F-323), `factory/<model>/klipper/klippy/extras/cs1237.py`.** It sends the same commands to the CELL board as the factory compiled driver, reads the chip settings twice (and a third time if they differ) so the sometimes-wrong settings read (B-108) no longer shows, and its console texts are English. The false early touch of the load cell (about 1 in 15 to 20 arm cycles with nothing moving, B-049) is the same with the factory driver, so it is the board or card, not the driver; the existing retry rule still catches it.
- **Klipper and Moonraker both run in Bookworm's own Python 3.11 (F-326), `installer.sh`, `config/klippy-requirements.txt`.** Step 3 only checks that Python 3.11 is there; nothing extra is downloaded. `klippy-env` is built with the system Python from the pinned package list (all 16 packages install on 3.11). The Step 6 module check and the Doctor check look at WonderMaker's Python modules (`cs1237`, `tools_calibrate`, `echelon_stepper`, `custom_hall`); the Doctor can restore a missing one from the repository, checked against `SHA256SUMS`. The `--modules` option and `modules.sha256` are removed, and `scripts/stage_from_repo.sh` no longer takes a modules folder.
- **New folder `old driver/`.** The five factory compiled files (`cs1237`, `hx711`, `heater_air_core`, `heater_feng`, `xy_offset_calibrator_core`), the old open-source `cs1237.py` and two unused wrappers (`heater_air.py`, `xy_offset_calibrator.py`; no config section loads them) moved there from `factory/`, with `modules.sha256`, `SHA256SUMS` and a README. They are not installed.
- **Full offset calibration and First Run Calibration ask before skipping the nozzle growth step (F-325), `rpi-cfg/rpi_calibration.cfg` (new hidden macro `_WM_GROWTH_ASK`).** When a growth value is already saved, a window offers "Keep saved value", "Measure again" (for example after a nozzle change) and "Cancel". Tested by the user on the main printer.
- **Bed screw thread is M4 (F-324), `printer.cfg` and `printer1-4.cfg` of both models.** `screw_thread: CW-M3` is now `CW-M4` in the `[screws_tilt_adjust]` section.
- **Test suite:** the module checks follow the new layout (cs1237.py in both models, no `.so`, `old driver/` checksums, both environments built with the system Python).

## 2.43.0

Release number follows the panel 1.27.0. Screen S1.5.3. The System page (F-322) was built on the screen boards .37 and .36 and tried on the .36 with Moonraker off; the extended uninstall was tried in the installer test harness.

- **The System page and Uninstall KlipperScreen work when Klipper is off (F-322), `zr_tools/zr_tools.py`, `zr_tools/zr_views.py`, `zr_tools/ks_wm_patches.json` (new key `splash`, panel `splash_screen.py`).** With Klipper off the ZR Tools page was grey, so a screen board could not reach Uninstall KlipperScreen or Factory mode. The screen that shows while Klipper is off has a **System** button. It opens the System page: Uninstall KlipperScreen, Rescue, Factory software and Reboot screen work, Reboot the Pi and Shut down the Pi stay grey (they need Moonraker), and the confirm pages can be pressed. The tiles use two columns so the names are not cut off.
- **Uninstall KlipperScreen puts back what the installer changed (`scripts/screen_board.sh`: `record_originals`, `restore_originals`).** The first install now records the board as it was: time zone, time sync, installed packages, apt sources, the hosts line and `authorized_keys`. Uninstall, Back to factory mode and `--factory-restore` then remove the packages the installer added (only if apt does not need to take out anything that was on the board before; helper packages that only they needed go too), put back the apt sources, the time zone, the time sync setting and the hosts line, remove the Pi updater key line, and delete the downloaded installer folder and the installer's own copies. Your own ssh keys, the factory Klipper, Moonraker, Fluidd, timelapse and crowsnest and all their files are not touched. A board installed by an older version has no record: its packages, time zone and hosts stay as they are and the uninstall says so.
- **Uninstall also takes out packages an EARLIER install added (`zr_tools/factory_packages_tm_t1.txt`, new).** The file lists every package of the factory image of the screen board (742). A package the installer can add (xinput, libsystemd-dev, gir1.2-gtk-3.0 and so on) that is on the board but NOT in that list was put there by an earlier installer run, so Uninstall removes it too, after the same apt dry run (nothing is removed if apt would also remove a package that is in the factory image). Packages of the factory image (git, curl, gcc, xinit and so on) always stay. Tried in the installer test harness (2 new checks); not tried on a real board.
- **Copies of config files always end up in `printer_data/config/backup` (B-105, `installer.sh` `quiet_sweep`, `scripts/wm_ultra_backup.py`, B-106).** A command run on its own (`--light`, `--extruder-setup`, `--nozzle`, and every other one) now runs the backup sweep when it ends, so the `.wm-before-*` copies it made (for example `wm_zru_thr0.cfg.wm-before-match-<date>` from Extruder Setup) are moved into the backup folder at once, not at the next install. `saved_variables.cfg.wm-good` stays next to its file on purpose (the guard rewrites it every 10 minutes and the installer reads it again). Set `WM_NO_AUTO_SWEEP=1` to switch it off. The sweep dry run now also lists the old copies it will delete after the move (more than 5 copies of one file); before, it said "would delete 0" and the real run deleted one. 3 new test checks.
- **The installer waits for another apt instead of failing (B-107, `installer.sh` `APT_WAIT`).** On the new main printer the install of ffmpeg (timelapse videos) and libopenblas-dev (Shake&Tune) failed because another `apt-get` (the camera install) held the dpkg lock; the step still said "Timelapse ready" and the end summary blamed the network. Every `apt-get install` and `apt-get update` of the installer now waits up to 5 minutes for the lock (`-o DPkg::Lock::Timeout=300`), and a failed ffmpeg or libopenblas-dev install says what to run to try again. 1 new test check.
- **Test suite:** the patch key list includes `prompts3`, `screen_wmks` and `splash` (the 2.9.0 check was missing the first two), and four new checks cover the System page and the uninstall (put back, no record, dry run).

## 2.42.0

Release number follows the panel 1.27.0. Screen S1.5.2. Built on the pi400 and the screen board .37 first, then put on the main printer .35 and the screen board .36 by hand; the Exclude button (F-321) was tried on the .36 and passed on the user's word; the Z trim ask after a cancel (B-101) and the bed screw result window (B-102) were seen working on the .36 and the .35 with KlipperScreen.

- **Exclude button on the print page of the touchscreen (F-321), `zr_tools/zr_print.py`, `zr_tools/ks_wm_patches.json` (key `job_status`).** The ZR Tools Print view and KlipperScreen's own print page have a fourth button, Exclude: it opens the object map (the stock exclude page) so one object can be dropped from the running print. With fewer than two labelled objects it shows "No objects to exclude. Turn on Label objects in the slicer."
- **Z trim: the Save all / Do not save window also opens after a cancelled print (B-101), `rpi-cfg/rpi_calibration.cfg` `_WM_LIVEZ_WATCH`.** A cancel ends in the print state "standby", never "cancelled", so the watcher never asked. It now remembers that a print ran (`wasp` in `_WM_LIVEZ`) and asks when the print ends as complete, cancelled, error or standby after a print, if any tool still has a live Z adjust. A start of the next print clears the memory.
- **Bed screws: a result window on KlipperScreen (B-102), `rpi-cfg/rpi_calibration.cfg` `WM_SCREWS_CAL`, new hidden `_WM_SCREWS_RESULT`; `zr_tools/ks_wm_patches.json` keys `prompts2` and `screen`.** After the check each screw is shown on the touchscreen in the screw's place: red with the turn and the amount (for example "turn CW 00:10") when it is more than 5 minutes off, green when it is good, and "All level" when all four are good. Run again goes straight to the check (no start page). When the printer is already homed it is not homed again. The window is sent as `action:wmks_prompt_*` so only KlipperScreen shows it (Fluidd keeps its own Screws Tilt Adjust dialog); KlipperScreen strips the `wmks_` prefix in `process_action` (`screen.py`) and colours the window like the Nozzle clean window (`prompts.py`).
- **Faster XY travel between the screws, `factory/*/config/printer.cfg` and the config variants.** `[screws_tilt_adjust] speed: 150` (it was the default 50). A Pi that is already installed keeps its own `printer.cfg`: add the line `speed: 150` under `[screws_tilt_adjust]` by hand.
- **Test suite:** the check for the head sensor load mark follows 2.41.0 (the mark is now set inside `_WM_INSERT`), and three new checks cover the items above.

## 2.41.0

Release number follows the panel 1.27.0. No screen change (S1.5.1). Built on the main printer .35 and the pi400. The shared insert (F-313) and the ACE grab temperature (F-314) were tried by the user on the .35 with real tools; the 0.5 second runout pause (F-316) and the empty ACE slot message (F-315) were seen working in a runout test; the endless spool fix (F-317) has not been tried on a printer yet.

- **One insert for every toolhead (F-313), `rpi-cfg/rpi_base.cfg`, `factory/*/config/extruder0-3.cfg`.** Putting filament into any toolhead (with or without the ACE Pro) now runs the same new macro `_WM_INSERT`: it loads at the temperature saved for that tool (Edit filament), stops when no filament arrives, purges 100 mm, wipes, cools to 140 C at the wipe and parks the tool. During a print it does nothing; during a pause it loads the tool and leaves the print's own tool on the carriage. The new Fluidd switch `Auto_Filament_Load` (Outputs) turns the automatic load off (it then only prints a message); its state is kept over a restart (`WM_AUTO_INSERT_PIN_WATCH`). Settings in `_WM_INSERT_SETTINGS` (cool to, purge length and speed, default temperature). The macro patch list brings the new `insert_gcode` into extruder0-3.cfg on a Pi that is already installed.
- **Filament runout pauses after 0.5 second, not 2.5 (F-316), `factory/*/config/extruder0-3.cfg`.** The pause starts about 1 second after the sensor sees no filament (it was about 3 seconds), so less plastic is lost. Messages say "pausing in 0.5 seconds".
- **RESUME names the right tool (F-317), `factory/*/config/macros.cfg`.** "RESUME: T3 is not on the carriage, picking it up" showed the number one too low.
- **Offsets rapid: a second start button, "Start, no shift check" (F-319), `rpi-cfg/rpi_calibration.cfg`.** After a nozzle change on T1 (the reference tool) every other tool moves by the same amount, and the 0.2 mm safety check stopped `WM_OFFSETS_RAPID` at T2 every time. The start window now has two buttons with one line each: Start (a tool that moved over 0.2 mm stops the run, its old values stay) and Start, no shift check (`WM_OFFSETS_RAPID CONFIRM=1 XYLIMIT=99`: nothing stops the run and every new offset is saved). The shared start window `_WM_WIN_START` takes two more text lines (`L3`, `L4`) and an optional second start button (`LABEL2`, `GO2`). The What it does window explains both buttons. Tried by the user on the .35.
- **The same two start buttons on Offsets accurate, Full offset calibration and First Run Calibration (F-320), `rpi-cfg/rpi_calibration.cfg`.** Each start window now has Start (a tool that moved over the limit stops the run: 0.2 mm, or 3 mm in First Run Calibration) and "Start, no shift check" (saves every new offset, for a new nozzle), with one line for each button and the "What it does" windows updated. New hidden helpers `_WM_ACC_START` and `_WM_FRC_START` carry the choice into the run. The step-by-step windows of Full offset calibration are unchanged.
- **ACE changes (F-314, F-315, F-317)** are in the panel 1.27.0 (`rpi_ace.cfg`, `rpi_endless.cfg`): the ACE grab heats once to the saved temperature, an empty slot is no "USB link dropped", and loading a tool during a pause no longer raises a false endless spool error.

## 2.40.1

Release number follows the panel 1.26.1. Screen S1.5.1. Built on the pi400 and the screen board .37 first.

- **A screen board that was updated from before 2.40.0 now gets `zr_print.py` (ZR Tools Print view).** A board's update runs the `screen_board.sh` the board already has, and one from before S1.5.0 does not know the new file `zr_print.py`: it copied the other screen files, left this one out, and ZR Tools could not start (`zr_tools.py` imports it). `installer.sh` (`do_update_boards`, new `board_send_new_files`) now puts `zr_print.py` on a board that is behind before the board's own update starts. `scripts/screen_board.sh` `panels_differ` now also compares `zr_print.py`, so a second update (or the Fluidd Update button) repairs a board that is missing it. Three suite checks. A board that already has `zr_print.py` is not changed.

## 2.40.0

Release number follows the panel 1.26.0. Built on the pi400 and the screen board .37 first, then put on the main printer .35 and the screen board .36 by hand and tried there in a real print (tangle pause, Pause and Resume, Z tune, buttons): all passed on the user's word.

- **The print page of the touchscreen is the ZR Tools Print view (F-303, F-306, F-307).** While a print runs (and while it is paused) the screen shows the ZR Tools Print view: file name, state, layer, progress bar, the temperatures in big white writing and three buttons. Pause switches to Resume when the print is paused (and back). Cancel is red. KlipperScreen's own print page stays one tap away. New key `screen_print` in `zr_tools/ks_wm_patches.json` (screen.py), new file `zr_tools/zr_print.py`; `zr_print_view = False` in KlipperScreen.conf goes back to the native page.
- **The Klipper menu is always one tap away (F-309).** The native main menu stays under the ZR page, so the left grid icon (and the back arrow) opens the Klipper menu during a print. While the print is paused the Tune button becomes **Resume tool** (picks the tool up again).
- **ZR Z tune page (F-310).** Tune opens a ZR page for the live Z of the tool on the carriage: steps 0.01, 0.025, 0.05, 0.1, Further (+/- buttons), Set to 0, Speed, Flow and Fan sliders in big buttons, Pause on that page, and the Save all / Do not save window when you leave.
- **Every button lights up when pressed (F-311, user rule).** A pressed button turns green at once and stays lit for a moment. Done in one place (`_fb()` called by the shared button builders), so the tab bar, every page, the chips, the toolhead cards, the ACE cards and the colour tiles all have it.
- **The ABS unload tip soaks the nozzle first (F-291).** `zr_tools.cfg`: ABS recipe has `soak_s: 25`; `_WM_UNLOAD_TIP` holds the nozzle at the full temperature that long before the snap, so a plug that sat cold in the heatbreak is soft all the way up. Other materials do not wait.
- **Purge line beside the real first layer (F-300).** `rpi-cfg/rpi_base.cfg` `_WM_LINE_PURGE` and the driver `wm_print_info.py` (`factory/ultra`, `factory/ultra-s`, checksums updated): the first layer is read from the G-code (lowest and highest X and Y of the extruding moves between the first and second layer marker, arcs, relative moves and G92 E included; status `printer.wm_print_info.layer1`). The purge line goes beside it: front, left, right, behind, inside the bed mesh. No room on the bed: each head with its own line pushes `purge_amount` at the purge location and retracts; without per-head lines the line is skipped. No first layer found and no object outlines: the old behaviour (left edge of the mesh). Tried on four real print files and in a real print on the main printer (passed, user's word). Needs a Klipper restart on an installed Pi: the macro and the driver load together.
- **ACE Pro switch off = no ACE error on Pause and Resume (F-308).** In the panel project's `rpi_ace.cfg` (panel 1.26.0).

## 2.39.8

Release number follows the panel 1.25.8. Built on the pi400, tried there first. F-298 and F-299 were also copied by hand to the main printer and tried there; F-299 was tried on two real Z stalls.

- **The Spoolman add-on gets its service (B-089).** Spoolman's own `install.sh` asks "install as a systemd service? (y/n)". The installer ran it without an answer, so without a terminal the question was skipped: no Spoolman service, nothing on port 7912, Moonraker "spoolman_connected: false", but the installer still printed "Spoolman installed". The step now answers yes the same way the other add-ons do (`official_yes bash ./scripts/install.sh`). Tried on the pi400: Spoolman 0.27.1 runs as an enabled service and Moonraker connects. Spoolman is an add-on you choose; a printer that does not use it is not touched.
- **The backup of the saved variables looks again before it skips (F-298).** `wm_sv_guard.sh backup` skipped twice in one day on the main printer with "live file not healthy": Klipper wipes `saved_variables.cfg` and then writes it, and a backup that lands in that moment sees an unfinished file. The backup now checks up to 3 times, 2 seconds apart (`WM_SV_WAIT` changes the 2 seconds), before it skips. The good copy is never replaced by an unfinished file, and `restore` is unchanged (strict, at once). Two new checks in the suite.
- **The stall sensor shuts down without a Python error (F-299).** `stall_sensor.py` (factory file, `factory/ultra` and `factory/ultra-s`) shut Klipper down on a Z or extruder stall as designed, then failed with a TypeError because it raised the result of `invoke_shutdown()`, which is nothing, and logged a traceback. It now calls the shutdown and returns. Same messages, same rule (3 signals within 0.5 s), same shutdown; one line of dead code removed. Tried on two real Z stalls on the main printer: one clean shutdown, FIRMWARE_RESTART worked after both. Other tracebacks in a stall log come from Klipper's own timers and are not changed here. A driver file under `klippy/extras` is only loaded after a restart of the Klipper service, not by RESTART or FIRMWARE_RESTART.

## 2.39.7

Release number follows the panel 1.25.7. Built on the pi400, tried there first.

- **The update no longer warns about a fan on a Pi pin (B-087).** A fan such as `[temperature_fan raspberry_fan]` with `pin: rpi:gpio17` is correct Klipper, but the config check of the update said "Pin gpio17 is not a valid pin name on mcu rpi". The check (`tools/devbox/devbox.py`) now gives every Pi host MCU the Pi pin names, so that fan passes. Nothing about the printer changed; only the check.
- **The chamber light macro has its own file (B-088).** `WM_CHAMBER_LIGHT` is now in `rpi_light.cfg` (included from `printer.cfg`) and the light step (`--light`) never writes `rpi_pi.cfg` any more, so a section you added to `rpi_pi.cfg` by hand is never touched by it. The first run on an older install moves the macro out of `rpi_pi.cfg` (its light part is removed, a copy of `rpi_pi.cfg` goes to `config/backup/rpi_pi.cfg.wm-before-light-move-STAMP`). If you changed the light part inside `rpi_pi.cfg` by hand, that change is only in the backup.
- **Quick check and tests.** `tools/quick_check.sh` now runs every check in a subshell, so an `exit 1` inside one check no longer ends the script silently. The macro index header of `rpi_calibration.cfg` is refreshed. The first-run-calibration render checks follow F-294/F-295 (the Automatic or Manual question); a new check covers the question itself.
- **Correction for 2.39.6:** its quick check was failing (stale macro index in `rpi_calibration.cfg`, plus the silent exit above). Nothing was wrong on the printers; both are fixed here.

## 2.39.6

Release number follows the panel 1.25.6. Built on the pi400, copied by hand to the main printer and tried there.

- **Feed assist comes back after the ACE loses its power (F-297).** The fix is in the panel file `config/rpi_ace.cfg`, which the update installs; no installer file changed. After a power cut the ACE comes back with feed assist off. The console now says "the USB link to the ACE dropped and came back. Feed assist is on again for T..", and feed assist is switched on again for the tool on the carriage. Details in the panel changelog, 1.25.6.

## 2.39.5

Release number follows the panel 1.25.5. Built on the pi400, copied by hand to the main printer and tried there.

- **A section you add to `rpi_pi.cfg` by hand is no longer deleted (F-296).** The installer writes `rpi_pi.cfg` again whenever it adds the chamber light, the host MCU or the board temperatures (`--light`, `--pi-sensors`, the update). It wrote back only the text inside its own `# ===== part` lines, so a section you had added by hand (for example a `[temperature_fan ...]` for the Pi) was lost, which the README says must not happen. Such a section is now kept as it is, in the part `other`, and is never doubled. Changed: `scripts/wm_rpi_pi.py`; new test `tests/test_rpi_pi_keep.py`.

## 2.39.4

Release number follows the panel 1.25.4. Built on the pi400 (windows checked in Fluidd), tried by hand on the main printer with a full First Run Calibration.

- **First Run Calibration: you choose how the tool setter position is found (F-295).** After the nozzle clean a window asks *Automatic* or *Manual*. Automatic works as before. Manual opens the tool setter position helper: move the nozzle with the buttons, Save, then *Continue* goes on with step 2 (tool offsets) or *Stop calibration* ends it (the saved position stays). New hidden macros `_WM_FRC_SETTER_ASK`, `_WM_FRC_SETTER_CONT`, `_WM_FRC_SETTER_STOP`; `_WM_FIRST_RUN_CAL` takes `SETTER=AUTO|DONE`; `WM_SETTER_PROBE_POSITION` takes `FRC=1`.
- **The "please wait" window of First Run Calibration stays open during step 1 (F-294, B-086).** The five setter macros that run during the automatic search (`_WM_SETTER_FIND`, `_FOUND`, `_SCRATCH_GO`, `_MID`, `_MID_SAVE`) closed that window; they now close a window only when no wait window is open. Changed file: `rpi-cfg/rpi_calibration.cfg`.

## 2.39.3

Release number follows the panel 1.25.3. Built on the pi400 and tried with a held update lock.

- **No second update after Fluidd's automatic update (F-293).** `git pull && ./installer.sh --update` starts two updates: Fluidd's automatic one (the git pull changes the git state) and the one you typed. The lock already made the second wait, but then it ran a full second update and restarted Klipper again. Now, when a plain `--update` had to wait and the other update has just installed this same version, it says so and stops: "Installer X was just installed by the other update, so there is nothing more to do (Klipper is not restarted a second time)". An update with extra options (`--webcam`, `--only-addon`, `--acepro` ...) or a different installed version still runs in full.

## 2.39.2

Release number follows the panel 1.25.2. Two fixes to the update messages. Built on the pi400 and run through a real `./installer.sh --update`.

- **The update says why the Fluidd panel was not updated (F-291).** When `git pull` of `~/wm-ultra-fluidd-acepro-panel` is refused because you changed files in that folder, the installer now names the changed files, says the panel was NOT updated and what to do (`cd ~/wm-ultra-fluidd-acepro-panel && git stash`, then `./installer.sh --update` again). Before, it said "(network?)" and ended with "Update finished". Used in both `--update` and `--update-all`. When the real cause is no internet it says that.
- **The final line is a warning when something needs your attention (F-291).** "Update finished (installer X), but N thing(s) need your attention: read the warnings above." instead of a plain green "Update finished".
- **No false "not the Pi release" warning (F-292).** The release check ran before the screen boards were updated and marked, so a good update ended with the board listed as behind. The screen board step now runs first, then the release check.

## 2.39.1

No change to the installer itself. The release number follows the panel 1.25.1 (shorter console line when the ACE USB is unplugged).

## 2.39.0

Release number follows the panel 1.25.0 (ACE driver fixes). Tested by the user on the real printer (main RPi4) before it was copied here.

- **A hub tangle sensor no longer pauses an unload (F-283).** Klipper counts a running macro as "printing", so when the filament passed a hub sensor at the end of an ACE unload, `pause_on_runout` paused the macro and the unload failed. In `hub.cfg` (all four paths, Ultra and Ultra-S) `pause_on_runout` is now `False` and the `runout_gcode` runs `PAUSE` itself only when a real print is running (`print_stats.state == printing`). The tangle message and the endless spool call stay as they were. An update brings the change into your `hub.cfg` (macro patch list, 4 new entries).
- **Unload tip with the ACE (F-284).** `_WM_UNLOAD_TIP` has a new parameter `KEEP=1`: the heater and the extruder stay on after the tip, so the ACE unload can pull with the extruder (panel 1.25.0). The default (0) is the old behaviour for an unload without the ACE.
- **ABS tip (F-285).** The ABS tip recipe cools 50 C (it was 20) and holds 8 s (it was 4 s), so the tip is hard before the pull; ABS unloads no longer leave a plug in the hotend.

## 2.38.0

Screen S1.4.0. Everything in this release was tested by the user on the real printer (the main RPi4 and the screen board) before it was copied here.

- **Tool gate.** Before a tool is picked up or put back, the new hidden macro `_WM_TOOL_GATE` checks the dock sensors, the hall sensor and the saved tool: a tool that is not in its dock, a dock that is not free, or a carriage that is not clear stops the macro before anything moves or heats (in a print: a window and a pause). `_CHANGE_TOOL` and `PARK_CURRENT_TOOL` now go through the gate (`change_macros.cfg`: `_CHANGE_TOOL_GO`, `_CHANGE_TOOL_RUN`, `_PARK_CURRENT_TOOL_GO`, `_PARK_CURRENT_TOOL_RUN`). The gate also runs early in LOAD_FILAMENT, UNLOAD_FILAMENT, START_PRINT (`_WM_START_GATE`), `_WM_BEDWARP_START`, `WM_SCREWS_CAL`, `WM_OFFSETS_Z_HOT`, `WM_OFFSETS_RAPID`, `_WM_FIRST_RUN_CAL`, `WM_NOZZLE_GROWTH_CAL`, `WM_NOZZLE_FULL_PID`, `_WM_SETTER_GO` and `_WM_ESTEP_POS`. The Load, Unload, Purge, Nozzle clean, Resume tool, E-step and Nozzle PID windows show a tool that is not in its dock as a grey button.
- **Extrude menu (`WM_EXTRUDE_MENU`).** A window to extrude or retract a tool without moving the head: tool, length, speed and temperature, and a Cool button. Extrude works on any tool that is out of its dock (it does not need to be on the carriage), Retract works on any tool. The heater is always set, so a Retract never runs on a nozzle that is cooling down. Feed assist of the ACE is on during an Extrude and off for a Retract. The factory grip check no longer stops this move: the menu sends `WMFORCE=1` and the driver `wm_gcode_compat.py` lets that one move through (a plain `G1 E` is still refused). On KlipperScreen the Toolhead pages have an Extrude menu button and the Extrude / Retract page.
- **Unload menu like the Load menu.** Tick several tools, then Unload selected tools starts at once (no confirm window); a tool that is not in its dock is skipped. `LOAD_FILAMENT` and `UNLOAD_FILAMENT` are hidden in Fluidd (the menus replace them). The Load and Unload buttons are gone from the KlipperScreen Toolhead page.
- **Wipe slow, then fast (Wipe_Slow_Fast).** A Fluidd switch `Wipe_Slow_Fast` (default on, kept after a restart). On: the 4 wipe strokes run slow, fast, slow, fast; off: all fast as before. `WIPE_NOZZLE STYLE=SWITCH` in `fz-wipe-nozzle.cfg` (new variable `slow_speed`); a print never uses it. `fz-wipe-nozzle.cfg` is now merged on an update like the other factory macro files.
- **Wipe while the nozzle cools.** New `_WM_WIPE_COOL EN= TARGET= [SET=] [WAIT=1] [FAN=0]` (helpers `_WM_WC_PASS`, `_WM_WC_01` to `_WM_WC_31`): outside a print the head wipes slow / fast on the pad until the nozzle is at the temperature, then goes on. Used by Load, Unload, Purge, Nozzle clean, Extrude, Hotend PID and the tip forming. Nothing happens during a print or a pause.
- **Material temperatures.** All PLA types and Marble 220 C, PA / Nylon 260 C (KlipperScreen and the shared material table), the PLA tip is formed at 220 C at least.
- **Screen S1.4.0 (KlipperScreen on the screen board).** The top bar shows the four nozzle temperatures at the same time (the tool number is inside the icon, the tool on the carriage has a blue outline); Move: Z up brings the bed closer to the nozzle, every button flashes blue when pressed and the hint line shows what was sent; the System tile **Factory mode** is called **Uninstall KlipperScreen**. The top bar change patches KlipperScreen's `base_panel.py` (`zr_tools/patch_ks_topbar.py`, run by the screen board install and update).
- **Installer.** The update copies the driver `wm_gcode_compat.py` into Klipper's extras (the old one is kept next to it), merges `fz-wipe-nozzle.cfg`, and the macro patch list has the 2.38.0 entries. New checks in the suite (top bar patch, wipe file merge, grip bypass).

## 2.37.3

- **Fluidd: "Update available" and "Update now" follow the one update entry.** The versions line at the bottom of the Toolheads card looked for the old entry names, so it said "Up to date" while Fluidd's update page showed a new version (Fluidd build, panel 1.23.8). No change to the installer itself; the release number follows the panel.

## 2.37.2

- **Clearer message.** The update no longer says that Fluidd's Update button for the Fluidd panel applies the update (that entry is gone since 2.37.1). It now says the panel project's own update path is ready and that the one Update entry is `wm_ultra_vanilla_klipper`. No other change.

## 2.37.1

- **One Update entry.** Fluidd's software update page had two entries, one for this installer and one for the Fluidd panel project. The panel entry only pulled the files: the served Fluidd build was never refreshed (on 2026-11-27 the .35 had panel 1.23.5 but still showed the removed Touchscreen line). The installer now takes `[update_manager wm-ultra-fluidd-acepro-panel]` out of `moonraker.conf` (copy kept, said in the report) and no longer adds it. The update of this installer pulls the panel project and the panel's installer refreshes the served Fluidd by itself when its build is not the build of the release (panel 1.23.6). The Update now button of the Toolheads card is unchanged: it follows the one entry.
- A panel change now needs a new release number in both repositories (it reaches the Update entry of this installer).

## 2.37.0

- **Machine files: add what is missing, fix known bugs, remove old lines.** A new step (`step_machine_fixes`, list `scripts/wm_machine_fixes.json`, module `scripts/wm_machine_fixes.py`) works on `printer.cfg`, `rpi_pi.cfg`, `moonraker.conf`, `KlipperScreen.conf` and `saved_variables.cfg` in every update, in the clean reinstall and through the Fluidd Update button. It adds a missing section or key, fixes a line that has a bug even if you edited it, and removes an old line, with a copy in `printer_data/config/backup` first and a report with the reason for each change. Everything else in those files stays. Each entry is applied once per machine. New command `./installer.sh --machine-files` (with `--dry-run`).
- **Safety limits.** Calibration values in `saved_variables.cfg` and the SAVE_CONFIG block are never changed or removed. A missing, empty or damaged `saved_variables.cfg` is reported and the installer asks before it is replaced (last good copy first; default no, `--yes` also means no). CAN ids, serial paths and a file that cannot be read are skipped.
- **`wm_my_overrides.cfg` is gone.** It was added in 2.35.0 and confused more than it helped. The installer no longer creates it, `--my-overrides` and its doctor check are removed. An update removes an empty file (only the comment header) and its include line with copies in `backup/`; a file with your own lines stays and the update says it is your own file now.

## 2.36.1

- **Dry run no longer reports a failed panel download.** `./installer.sh --dry-run` (menu 8) printed "The Fluidd panel could not be downloaded" and a warning that the web page was not installed, because it skips the download but still treated the missing download as a failure. It now says it would download the newest panel.

## 2.36.0

- **Clean reinstall: `./installer.sh --clean-reinstall`** (also in the menu: Check and fix, item 7). It puts the WonderMaker files back exactly to this version: `macros.cfg`, `change_macros.cfg`, `offset_calibrate.cfg`, `extruder0-3.cfg`, `hub.cfg` and the `rpi_*.cfg` files. A full backup is made first; every file where you had edits is saved in `backup/` and listed at the end. Not reset: `printer.cfg`, `saved_variables.cfg` (your calibration), `rpi_pi.cfg`, `moonraker.conf`, `KlipperScreen.conf`, the CAN ids and `wm_my_overrides.cfg`; your own lines in them stay. Then the normal update steps run (restart, automatic return if Klipper does not come back). `--dry-run` only lists what would change and which files have your edits. By hand the question asks twice and defaults to no.
- **No capital-letter folder name any more.** Renaming an old `~/WM_Ultra_Vanilla_Klipper` no longer leaves a link under the old name. The Fluidd update entry and the update services already follow the new folder.
- `wm_filemerge.py --reset`: replaces a file with the new version, saves your copy in `backup/` and updates the baseline.

## 2.35.0

- **Your own changes file: `wm_my_overrides.cfg`.** It sits in `printer_data/config`, is created with only comments, and its include line is always the last one above the SAVE_CONFIG block of `printer.cfg`. Klipper reads includes in order, so a section written there wins over WonderMaker's file; only the lines you write change. An update never changes it. `./installer.sh --my-overrides` creates it and puts the include back last; `--doctor` checks it.
- **One update at a time.** `./installer.sh --update`, `--update-all` and `--update-boards` take the same lock as Fluidd's Update button. A hand-run update and Fluidd's no longer run together (on 2026-11-26 they did, and the board update said "already exists"). The second one waits (up to 15 minutes) and says why; a board whose update is already running is reported as running, not as an error.
- **Backup before an update.** `tar` exit 1 (a file such as Moonraker's database changed while it was read) is no longer reported as "could not be saved"; a real failure names tar's reason.
- **Release number on a Pi-only release.** When a screen board's screen files are already current but its release mark is behind, the update sets only the mark (nothing restarts), so the release check no longer stays red on a board after a Pi-only release.
- **Backups: the last 5 copies per file** in `printer_data/config/backup` and `~/ultra-backup/config` (was 8).
- **Merge fixes.** When you and WonderMaker both add lines at the same place (for example a macro each at the end of a file), both additions are now kept, yours first; before, only yours stayed and WonderMaker's new macro was lost. A file saved with Windows line endings (CRLF) is compared without them and written back the same way; before, every line counted as changed and no WonderMaker update ever reached it.

## 2.34.0

- **Updates keep your edits (3-way merge).** The macro files and the `rpi_*.cfg` files are merged three ways: what WonderMaker installed last time, the new version, and your file. Your changes stay, ours arrive, and a line you and we both changed is a conflict you are asked about. The old text patch list (it reverted the F-241 dock speed) is retired. The old copy of every merged file goes in the `backup` folder next to it.
- **Automatic return.** If Klipper was ready before an update and does not come back after the restart, your settings are put back by themselves, the update says so and keeps a safety copy. `--no-auto-rollback` turns this off.
- **One release number.** The file `RELEASE` is the same in the installer and the Fluidd panel. `--status` and the end of an update list the Pi, the panel and the screen boards against it.
- **Board in test.** `screen_board.sh --in-test on|off|status` and `installer.sh --board test-on|test-off|test-status` keep an update away from a screen board you are testing.
- **Config check before the restart.** `--check-config` (and every update) asks Klipper in batch mode whether the new config loads. An error is a warning that names the error. The developer tool `tools/devbox/devbox.py check` does the same.
- **Cool nozzle (F-244, `WM_NOZZLE_CLEAN`).** Cool nozzle pulls the filament back 10 mm (was 5 mm).
- Screen S1.3.0 is unchanged (the screen bundle now carries the `RELEASE` file).

## 2.33.0

- **Screen S1.3.0.** On the screen board:
  - **Fewer green banners (F-236).** Only the important messages pop up (print paused, resumed, cancelled, filament problems, idle timeout, anything with error, fail or stopped). Red and orange banners always show. The other messages still go to the notification bell and the log.
  - **Print map (F-237, screen part).** **More > Print map** draws the filament of the file (colour, material) on the left, the four toolheads on the right and curved lines between them: solid when the tool stays on its head, dotted when it is moved to another head. It updates live and shows the map for the next print when nothing is printing. The Fluidd Print map card is not built yet.
  - **Factory software switch (F-238).** **More > System > Factory software** (Until next reboot or Stay after reboot) stops KlipperScreen and starts the factory software; nothing is removed. Ways back: the page `http://BOARD-IP:8099` (one button), a USB stick with an empty file named `WM-KLIPPERSCREEN` plus a restart, or the next reboot (Until next reboot). The rescue window got the button **Use the factory software**. Refused during a print. New files `screen_rescue/wm-screen-mode`, `wm-screen-mode-web.py`, `wm-screen-mode-web.service`, `wm-screen-mode.sudoers` (installed by `scripts/screen_board.sh` with the rescue tool), changed `wm-screen-rescue` and `wm-rescue-window.py`.
  - **Reboot screen (F-239).** **More > System > Reboot screen** asks first, then restarts only the screen board (the Pi and a print on it are not touched). **Not tested by the user yet.**
  - **Reboot the Pi and Shut down the Pi windows (F-240).** Same style of confirm window as Reboot screen (green or red button, Cancel), with what happens and that it is not possible during a print.
  - **ACE buttons (F-243).** The Load and Unload buttons for the ACE (Toolheads page, ACE page) no longer ask on the screen first: the macro opens its own Start window (see below).
- **Dock speed (F-241).** `_UNLOCK_TOOL`, `_CHECK_AND_UNLOCK` and `_LOCK_TOOL` in `change_macros.cfg` go back to the factory speed at the dock (wait before unlock 1 s, back-off after unlock F6000, back-off after lock F9600) and the grab slows down for the last 15 mm in front of the tool (F1000), like the park already did. Both factory files and the macro patch list (4 entries for 2.33.0) carry it, so `--update` brings it to a Pi that has the old fast values and leaves a Pi that already has it alone.
- **What it does windows for five more macros (F-243).** `WM_BED_PID` and `WM_RESUME_TOOL` get a **What it does** button. `WM_NOZZLE_GROWTH` without `VALUE` opens a status window (Use measured value, Turn off, What it does, Close). `ACE_WM_LOAD` and `ACE_WM_UNLOAD` open a Start / What it does / Cancel window when run by hand; the ACE watcher, the unload queue and the Load and Unload menus pass `CONFIRM=1` and run without it. New hidden helpers `_WM_BEDPID_INFO`, `_WM_RTOOL_INFO`, `_WM_GROWTHSET_INFO`, `_WM_ACELOAD_INFO`, `_WM_ACEUNLOAD_INFO`. Files `rpi-cfg/rpi_calibration.cfg`, `rpi-cfg/rpi_base.cfg` (and `rpi_ace.cfg` in the Fluidd panel project).

## 2.32.0

- **The installer folder has no capital letters any more (F-242 installer folder name).** The folder is now `~/wm_ultra_vanilla_klipper` (it was `~/WM_Ultra_Vanilla_Klipper`) and Fluidd's software update list shows the entry as `wm_ultra_vanilla_klipper`, like the panel entry. A new download is cloned into the lower-case folder (the README commands name it). An existing Pi is moved by its next `./installer.sh --update` (or the Fluidd Update button): the folder is renamed, the old name stays as a link so old commands and notes still work, the old update entry is replaced by the new one (a copy of `moonraker.conf` is kept) and the update service points at the new folder. If both folders exist nothing is moved and the installer says so. The GitHub address keeps its spelling (GitHub ignores capital letters in addresses). Screen S1.2.1: the **Update Pi** button finds the update entry under either name, so a screen board works with a Pi that is not moved yet and with one that is.

## 2.31.0

- **Screen S1.2.0 (F-235 Move page).** On the screen board the bottom tab **Filament** is now **Move**: **Home all**, **Home XY**, **Home Z**, **Motors off**, big X/Y arrows, **Z up** and **Z down**, the live coordinates and the step size (0.1, 1, 10 or 50 mm). Tap the coordinates to open **Go to position**: a number pad to type X, Y and Z, then **Go** (the window stays open so you can send another move; **Cancel** leaves it). Moves and homing are refused during a print. Tap a toolhead card on the Toolheads page to open that toolhead's filament page (the Filament tile stays on the More page). Tested on the production printer.

## 2.30.0

- **Offset and calibration windows in the e-step window style (F-230 Full offset calibration, F-231 offset and calibration windows, batches 1 to 5).** `WM_FULL_OFFSET_CAL`, `WM_OFFSETS_RAPID`, `WM_OFFSETS_Z_HOT`, `WM_NOZZLE_GROWTH_CAL`, Bed Leveling, Bed Screws, Vibration Compensation, Hotend PID, Speed test, Bed warp measurement, Extruder Setup, Probe calibrate, Offsets accurate, Change nozzles and the Unload confirm now open the same window as First Run Calibration: a short text, **What it does**, **Start**, **Cancel**, a red **Please wait** window and one result window. Shared helpers `_WM_WIN_START` and `_WM_WIN_INFO`; the purge location of the offset calibrations is untouched. Tested on the production printer.
- **Timelapse settings window (F-232 Timelapse menu).** New `WM_TIMELAPSE` (file `rpi-cfg/rpi_timelapse.cfg`, helper `scripts/wm_timelapse.py`): Quality, Mode and Head parking, **Save and restart** (never restarts during a print), **Cancel**. Installed with the shell command extension when timelapse is on; the doctor checks the helper; removing the shell command extension takes it out too.
- **Screen S1.1.0 (F-233 More page).** On the screen board **More > Timelapse** opens the timelapse window, and **Restart Klipper** and **Firmware restart** are on the main More page (each asks first). The old Test change entry is gone.
- **Wi-Fi bus slowed on a Raspberry Pi 4 Model B (F-196, fix for B-078 the Wi-Fi chip that died after a print).** `dtparam=sdio_overclock=25` is added to `/boot/firmware/config.txt` once (a copy is kept). Applies only to a Raspberry Pi 4 Model B that uses Wi-Fi; takes effect at the next reboot.
- **Fluidd panel 1.21.0** adds the macro category **Timelapse** (cyan) for `WM_TIMELAPSE`.

- **No touchscreen and no NetworkManager entries any more (F-234, installer: Add-ons and Uninstall clean-up).** The Add-ons menu and the Uninstall menu no longer list "Touchscreen (KlipperScreen)" or "NetworkManager". The options `--network-manager`, `--screen-backend` and `--screen-remove` are removed, and so are the NetworkManager install step and its question. The touchscreen runs on the screen board, so the Pi never installs KlipperScreen (since 2.27.0). Kept on purpose: an old KlipperScreen on a Pi is still removed by the update by itself (settings file copied first), and Uninstall, Erase everything still switches back a Pi that an older installer switched to NetworkManager. Tests and README updated.

## 2.29.1

- **Shake&Tune shows as valid in Fluidd's update manager.** The installer left the Shake&Tune folder detached at its pinned version, and Moonraker listed it as INVALID ("Failed to detect git branch", "Detached HEAD detected"). The folder is now put on branch `main` at the same commit (no file changes), for a new install and for an install you already have (the next `--update` repairs it).

## 2.29.0

- **Shake&Tune is installed by default.** A new install adds Klippain Shake&Tune without asking (`./installer.sh --shaketune off` skips it); an existing install keeps its saved choice. Its five commands are in their own Fluidd macro category **Shake&Tune** (brown, with the Fluidd panel 1.20.0).
- **First Run Calibration (F-227, F-228): new order and the Bed PID window style.** `WM_FIRST_RUN_CAL` order: nozzle clean by hand, tool setter position, tool offsets (rapid), hot Z offsets, input shaper, bed PID, bed leveling, nozzle PID, nozzle heat growth, with a home between the steps, and at the end heaters off, tool parked, motors off. Offsets rapid no longer opens a second nozzle clean. Windows: start (what it does, Start, Cancel), a red please wait window with the step ("Step 5 of 8"), then the result. New hidden `_WM_FRC_SAVED` (What it does) and the shared window macros `_WM_WIN`, `_WM_WIN_WAIT`, `_WM_WIN_DONE`, `_WM_WIN_STOP`, `_WM_WIN_WATCH(_RUN)` (a step that dies shows a stopped window and turns the heaters off). The first `prompt_end` of `_WM_CAL_PRECHECK`, `WM_OFFSETS_Z_HOT`, `WM_NOZZLE_GROWTH_CAL`, `WM_NOZZLE_FULL_PID`, `_WM_SETTER_AUTO` and `_WM_SETTER_GO` is skipped while the wait window is up.
- **Motors off after nozzle clean, rapid, hot Z and growth (F-225).** Each ends with the heaters off, the tool parked and the motors off (`M84`); the next step homes fresh. `_WM_NCLEAN_CONTINUE` does it for a nozzle clean started from a calibration.
- **Full offset calibration (F-226): no tool setter position check in step 1.** Step 1 is the nozzle clean, then Offsets rapid (it homes first), then the result.
- **Tests:** the board menu check "Update now with no KlipperScreen" no longer depends on the screen version left behind by the check before it (`WM_TEST_NO_KS=1` now also ignores an old screen version).

## 2.28.0

- **The screen board has its own version, S1.0.0.** New files `SCREEN_VERSION` (`S1.0.0`) and `SCREEN_NEEDS_PI` (the oldest Pi version the screen needs, `2.28.0`) sit next to `VERSION`. The screen numbers are a separate series from the Pi (Pi 2.28.x, screen S1.x), so they cannot be mixed up. The board keeps its version in `~/wm-screen-backup/screen_version` and `~/KlipperScreen/panels/zr_screen_version.txt`; the screen bundle carries both new files.
- **`./installer.sh --update` also updates the screen boards that are behind.** Boards you added with `--board add` are compared by screen version (the S is cut off only for the comparison). A board that is current is left alone, a board is never touched during a print, and a board that needs a newer Pi than the one installed is skipped with a warning. `--update-all` and the automatic `wm-pi-update` service no longer run a second boards step.
- **Screen update:** `zr_logic.py` reads the screen version (`S1.0.0`) from GitHub `main/SCREEN_VERSION`. A board that only has an old Pi-style marker (2.x) counts as behind and gets one real update with a restart. A Pi-only release now says "Already up to date" on the board.
- **Screen More / System shows the main Pi's values and the three versions.** On the screen board the page used to read the temperature, the power state and can0 of the board itself (no can0, no `vcgencmd`), so it showed "Power: unknown" and "can0: down or missing". It now reads them from the Pi through Moonraker (`Power: ok` and the Pi's own temperature; the can0 line is gone, it is not needed) and adds a line `Pi 2.28.0 · Screen S1.0.0 · Panel 1.16.3`. The installer saves the three versions in Moonraker's database (namespace `wondermaker`, key `versions`) at the end of an install and of `--update`.
- **Screen S1.0.0** is the first screen version: the ZR Tools screens, the KlipperScreen patches and the F-223 recipe pages as in Pi 2.27.0.

## 2.27.0

- **KlipperScreen only on the screen board (F-215, installer: KlipperScreen only on the screen board).** The Pi installer no longer installs KlipperScreen on the Pi. The install asks "Set up the touchscreen board now?" (board address and user; the board password is used once to put this Pi's ssh key on the board and is never stored), and `./installer.sh --screen-board user@host` does the same later: the board downloads the small screen-board bundle and installs KlipperScreen with the ZR Tools, the board user gets sudo without a password, the board restarts. If the board is off or not reachable the printer works without a screen. `--screen on` now installs the ZR Tools macros (same as `--screen macros`) and says so. The Update removes a KlipperScreen that is still on the Pi by itself, without a question, after copying its settings file to `wm-rpi-backup/`.

- **`--screen-board`: the dry run is really dry.** `--dry-run --screen-board` no longer adds the board (no login, no password question, no time zone change); it only says what it would do.
- **`--screen-board`: no false "did not finish" (B-083).** The board restarts at the end of its install, which closes the connection; the installer now counts that as finished and waits for the screen to come back.
- **A board install keeps your KlipperScreen.conf (B-084).** Installing on a board that already has KlipperScreen keeps your own menu entries, `[main]` settings and the settings saved from the screen; only the Pi address is updated and missing ZR Tools entries are added (a copy of the old file goes to `config/backup`). A first install now also writes the ZR Tools button of the print menu.

- **Unload: no more long hair on the filament tip, recipe by material (F-223).** `_WM_UNLOAD_TIP` (zr_tools.cfg) now snaps the filament back 28 mm, moves the tip back and forth three times while the nozzle cools, and pulls it out fast (60 mm/s). The numbers come from a table in `_WM_LOAD_SETTINGS`, chosen by the material saved for the toolhead with Edit filament: PLA family (snap at 58 mm/s, cools 30 C), PETG and ABS (snap at 100 mm/s, cools 20 C). Every other material, and a toolhead with no material saved, uses the PETG recipe (`tip_default`). The cooling never goes below `min_extrude_temp` + 5 C. Tested on PLA, PETG and ABS; other materials use the default untested.

## 2.26.0

- **Check of the ZR changes inside KlipperScreen (screen board doctor).** `scripts/screen_board.sh --doctor` now checks every change the installer makes in KlipperScreen's own files (`zr_tools/ks_wm_patches.json`: sensor strip, live Z adjust, popup windows and pictures, the Choose toolheads page, and so on). It says "all ZR changes inside KlipperScreen are in", or names the file and key that is missing (a KlipperScreen update removed it) or different (another KlipperScreen version or your own edit), and offers to put the missing ones back and restart KlipperScreen. It only looks; nothing changes unless you accept the fix. New `patch_ks_wm.py --check KEY FILE` (exit 0 in, 10 missing, 11 different).
- **Tests:** the E-step render test now reads the config the way Klipper does (a line is cut at the first `#`), has old=0 cases for CONFIRM, STEP and SET, and the suite check fails on any render error. New `tests/test_ks_patch_check.py`.

## 2.25.2

- **E-step (F-221):** `_WM_ESTEP_CONFIRM` (the Save and restart question) no longer divides by zero when it is opened outside a calibration (same guard as `_WM_ESTEP_S3`).

## 2.25.1

- **Fix (B-2.25.0 E-step window did not load):** the 2.25.0 guard in `_WM_ESTEP_S3` carried a Jinja comment `{# ... #}`; Klipper cuts a config line at the first `#`, so Klipper stopped with "Error loading template _WM_ESTEP_S3". The comment is gone from `rpi_nozzle.cfg`, and a suite check now refuses any `{#` in `rpi-cfg/`. If your Klipper shows that error after the 2.25.0 Update, run the Update again.

## 2.25.0

- **Your own values are protected during an update (F-222).** The update remembers your saved variables, `rotation_distance` lines, the SAVE_CONFIG block and `crowsnest.conf` before it starts and checks them again before Klipper restarts. A value an update step changed is put back and listed; otherwise it prints "Your settings: untouched". New helper `scripts/wm_protect.py`, test `tests/test_protect.py`.
- **E-step fixes (F-222b):** `_WM_ESTEP_S3` no longer divides by zero when it is opened outside a calibration (it shows "does not fit"); `wm_estep.py` keeps its `printer.cfg` backups in `config/backup/`, not next to `printer.cfg`.
- **`--rollback`:** goes back to how your settings were before the last update (restores the newest "before-update" backup, safety copy first).

## 2.24.0

- **New: `WM_ESTEP_CAL`, e-step (rotation_distance) calibration of one tool (F-221).** Windows in Fluidd and KlipperScreen: pick the tool, heat, insert 100 mm (head sensor checked), mark at 120 mm, slow 100 mm extrusion, measure with step buttons, save into `printer.cfg` (old value kept as a comment, backup first) and restart. New: macros at the end of `rpi-cfg/rpi_nozzle.cfg`, helper `scripts/wm_estep.py` (installed to `~/printer_data/wm-tools/`, checked by `--doctor`), four pictures `zr_tools/wm_images/estep-*.png`, an "E-step calibration" button under Tool offsets in the KlipperScreen Calibration panel, tests `tests/test_wm_estep.py` and `tests/estep_render.py`. Fluidd pictures and the Fluidd notes are in `docs/estep/`.
- **KlipperScreen shows one picture big.** A popup with exactly one picture shows it as wide as the screen allows (at most 60 percent of the screen height); two to four pictures stay small as before (the three setter pictures do not change).
- **Head sensor watcher stays out of the e-step calibration** (`WM_HEAD_SENSOR_WATCH` in `rpi_base.cfg` counts it as busy), so pushing filament in by hand does not start the automatic load.

## 2.23.2

- **One standard writing for every KlipperScreen popup (F-219, F-220).** Every popup text is Large and bold (warnings yellow). It is a stock-KlipperScreen patch (`prompts2` in `zr_tools/ks_wm_patches.json`) applied by the Pi install and by the screen board installer, so the Pi and the screen board match.
- **Offsets "stopped again" window (F-219).** When the same wrong result comes twice at a tool, the window shows old, new and moved values and the buttons "Use the new value" (recommended: run Offsets rapid again), "Keep the old value" and Cancel (`rpi_calibration.cfg`, `rpi_nozzle.cfg`).
- **Rapid offsets (F-211, F-217, F-218):** manual nozzle clean first, no nozzle heating, every nozzle waits until it is under 80 C before it is measured; the first-run and Z-calibration flows clean first (F-212, F-213); purge without an extra swap (F-216); Nozzle PID screen button moved to the nozzle page (F-214).
- **`WM_LIVE_Z_ZERO` is now the hidden macro `_WM_LIVE_Z_ZERO`.** The KlipperScreen fine tune patch renames it on a board that has the old name (`from`/`to` entries in the patch list).
- **Backup folder (F-157, F-158, F-159):** the installer and `wm_ultra_backup.py` keep config backups in `printer_data/config/backup`.
- **Streamer question (F-191):** new option `--cam-mode` (and a question at install) to choose camera-streamer or ustreamer for the Pi webcam (`wm_crowsnest.py`).
- Tests: new `tests/test_f220.py`, `tests/test_cfg_index.py`; calibration render tests follow the new rapid flow; the popup text of "no longer valid" no longer holds a `;`.

## 2.23.1

- **B-081: a tool change to a head that another slicer tool also uses no longer waits for a cooldown.** With the tool map (Resume with T*, endless spool swap) two slicer tools can print with the same head. The slicer cools the tool it leaves (`M104 S140 Tx`), and that cooled the head the next tool change was about to use: it then waited for the head to cool and heated it again. The `M104` macro (`macros.cfg`, both models) now skips a standby temperature (1 to 169 C, below the target) while a print runs when more than one slicer tool maps to that head, and says "Cooldown of slicer tool Tx skipped: head y also prints another slicer tool". `M104 S0`, print temperatures, a paused print and a head used by one tool only work as before. `./installer.sh --update` adds it to an installed Pi (macro patch list: 1 entry for 2.23.1). Tested on a real print by the user.

## 2.23.0

- **Start purge (F-190, F-206).** At the start of a print every toolhead the print uses draws its own purge line. New Fluidd switch `Purge_Line_Every_Toolhead` (ON = every used head, OFF = only the first tool). The old F-160 purge block is dropped; F-190 replaces it.
- **Purge while paused (F-203) and a confirmation page before "Resume with T*" (F-204).** `rpi_base.cfg` (`WM_PURGE_MENU`, `_WM_PURGE`, `_WM_PURGE_DONE`, `_WM_RTOOL_CONFIRM`) and `zr_tools.py`.
- **Hot Z offset calibration waits for the bed (F-205).** `WM_OFFSETS_Z_HOT` waits after the bed is hot, before touching it, with the same bed warp wait as a print start (switch `Bed_Warp_Stabilisation`).
- **KlipperScreen Tools page (F-195, F-197).** The bottom tab is now "Tools" (category buttons); Filament layout and Climate page with ACE off; centred banner.
- **Choose toolheads page (F-208, B-080).** Starting a print from the file list or the job page opens the toolhead choice page first, with a remembered tool map and "More" labels. New stock KlipperScreen patches in `zr_tools/ks_wm_patches.json` (`gcodes` key, a 7th `job_status` hunk), applied by the screen board script.
- **Z trim window (F-162).** The trim window shows a plain-text top line `TRIM IS x.xx MM` (`rpi_calibration.cfg`).
- **More logs for troubleshooting (F-210).** Everything is in Fluidd > Configuration > Other Files and in `./installer.sh --support-bundle`.
  - New `wm-system.log`: when Klipper, Moonraker, KlipperScreen, crowsnest, nginx and the network services started, stopped, failed or restarted, with their journal warnings.
  - `wm-events.log` gets a `STATE` line at every pause, resume and cancel: tool, G-code position, head position, offsets, heaters, print state. A print that is misplaced after a resume can now be checked in numbers.
  - `wm-ace.log` now rotates at 1 MB and keeps two old files (`.1`, `.2`).
  - The support bundle also holds `wm-system.log`, `wm-ace.log.2` and the last 800 lines of `moonraker.log`, `KlipperScreen.log` and `crowsnest.log`.
- **New hidden macro `_WM_LOG_STATE`** (macros.cfg, both models) writes the `STATE` line. `PAUSE`, `RESUME` and `CANCEL_PRINT` call it at their start and end; nothing else in them changed. It only reads values (guarded for a missing heater), so it cannot stop a pause. `./installer.sh --update` adds it to an installed Pi (macro patch list: 7 entries for 2.23.0).
- The Fluidd console shows the new lines (`WMLOG ...`) after each pause, resume and cancel.

## 2.22.1

- **Update: no more "changed" lines for fixes that a later version takes back.** `scripts/wm_macro_patches.py`. The heat-at-wipe lines added to `change_macros.cfg`/`macros.cfg` in 2.13.0 were removed again in 2.22.0; on a Pi already at 2.22.0 the update applied the first and then the second, reported "changed macros.cfg #1 (2.13.0)" and "#8 (2.22.0)" and exited with 10 every time, though the file did not change. A file that ends up the same is now reported as unchanged.
- **Tests:** the installer test mode no longer looks at the machine's real `klipper`/`klipper-mcu` services (`--remove` and `--doctor`), so the suite also passes on a Pi that runs Klipper; the macro patch list test uses the 2.22.0 base commit; tests updated to the 2.22.0 macros (purge length from `_WM_RTOOL`, start purge macro in `rpi_base.cfg`); the panel test is skipped when the panel repository is not on the machine (`WM_PANEL_REPO`).
- No change for a real Pi apart from the update message above.

## 2.22.0

- **KlipperScreen ACE page redone (F-193, F-194).** Bigger spools, four big buttons, and three page buttons (Dryer, Endless spool, Feed/Retract) that each open their own page: a larger endless circle with larger tool numbers, a Feed/Retract page with Stop, a dryer page with bigger temperature and time. Nothing scrolls on the 800x480 screen. The Filament page has a Load menu and a coloured Feed assist button. `zr_tools.py`, `zr_views.py`, `zr_logic.py` and the screen board bundle are updated.
- **Hidden secondary macros (F-167).** `_WM_ENDLESS_SET/_FIXED/_PLAN/_CONTINUE`, `_WM_STATS_RESET`, `_WM_LOAD_STOP`, `_WM_UNLOAD_STOP`, `_ACE_WM_RETRACT`, `_ACE_WM_ASSIST` and `_WM_Z_TRIM` start with an underscore. The Fluidd build and KlipperScreen call them by these names.
- **Macro fixes and tests from the F-187 to F-192 series** in `rpi_base.cfg`, `rpi_calibration.cfg`, `rpi_nozzle.cfg`, `zr_tools.cfg` and the factory `macros.cfg`, `change_macros.cfg`, `extruder0-3.cfg`, `fz-wipe-nozzle.cfg` of Ultra and Ultra S. `scripts/wm_macro_patches.json` has 28 new entries for 2.22.0.
- **Docs:** `docs/MACROS.md` and `docs/FLUIDD.md` follow the renames.
- Goes with the panel repository 1.17.0 (Fluidd build with the new macro names).

## 2.21.1

- **`rpi_auto_speed.cfg` is joined into `rpi_nozzle.cfg` (2.21.1).** One file less: the speed test (`WM_AUTO_SPEED`, `WM_AUTO_SPEED_VALIDATE`) needs the same shell command extension as the nozzle macros, so it lives in the file that has the same install condition (not in `rpi_calibration.cfg`, which every printer gets, and not in the panel's `rpi_ace.cfg`, which only an ACE printer gets). The update moves an old `rpi_auto_speed.cfg` to ~/ultra-backup/config/<date>/rpi-join-*, takes its include line out of printer.cfg and installs the new `rpi_nozzle.cfg`. The macro names do not change. The module check (`auto_speed.py`) now applies to `rpi_nozzle.cfg`. New test for the move.
- **The KlipperScreen "Updating" page closes by itself when an update is done (F-151).** After Update in Fluidd the screen showed an Updating page that stayed open until Finish was pressed, and a stale reference stopped the next update from opening a page at all. The page now closes about 5 seconds after the update is complete and Klipper is ready again (after 3 minutes at the latest). New `zr_tools/patch_ks_update.py`, called by the screen board install and update (idempotent, keeps `base_panel.py.wm-orig`). New test `tests/test_ks_update.py`.
- **The chamber light watcher no longer restarts Klipper in the middle of a macro (F-155).** `wm-light.path` runs `./installer.sh --light --yes` whenever the screen board uploads `rpi_chamber_light.json`, and that step restarted Klipper every time, also during loads and unloads with a hot nozzle: two tool boards shut down (T1 mid-load, T0 during an unload). Now Klipper restarts only when `printer.cfg`, `rpi_pi.cfg` or `rpi_light.cfg` changed, and never while a macro runs, a print is active or a heater target is above 0 (new helper `klipper_busy`; the log says so and the macro starts with the next restart). 3 new tests.
- **`scripts/wm_macro_patches.json` regenerated.** It was out of date since the F-150 edits of 2.21.0 (`tools/make_macro_patches.py`).
- **Documents of the Pi in `docs/`.** `MACROS.md` (every macro, checked against the files and the ACE driver, read line by line), `MOONRAKER.md`, `FLUIDD.md` and `DIFFERENCES.md` (what differs from upstream Klipper, Moonraker and Fluidd). Reading only; nothing in the installer reads them.

## 2.21.0

First Run Calibration in a new order, fewer homings, real macro names, the nozzle heats at the wipe position, and a clearer end window (F-143 to F-150).

- **First Run Calibration no longer contains Extruder Setup (F-142) and has a new order (F-143).** 7 stages: tool setter position (found and saved by itself), tool offsets (rapid, saved), hot Z offsets (saved), input shaper, bed PID, bed leveling, nozzle PID. The first three save as they finish (no restart); the other four are saved together by the one Save and Restart window at the very end. The setter stage is new: `_WM_SETTER_AUTO` runs the quick search and the block middle measurement of the tool setter helper without windows (mode `cal = 2`) and saves `probe_position`; a failed search, a nozzle that meets something or incomplete middles raise an error and stop the calibration (`_WM_SETTER_AUTO_CHECK`). Stage 2 runs `WM_OFFSETS_RAPID CONFIRM=1 XYLIMIT=3`: the saved offsets of a new install come from the repo (another printer), so the normal 0.20 mm check would stop the first run; only a gross error (3 mm) stops it there. Normal runs keep 0.20 mm. The CAN ids of the tool heads are set by the installer's Extruder Setup (`WM_EXTRUDER_SETUP` when you need it again). The old second stage after a firmware restart (`_WM_FIRST_RUN_CAL_REST`, `variable_full`) is gone.
- **Fewer homings in First Run Calibration (F-145).** `WM_OFFSETS_Z_HOT`, `WM_VIBRATION_COMP` and `WM_BED_LEVELING` homed all axes every time they started, so a First Run did three extra full homings. Each now homes only when X, Y and Z are not all homed (as `WM_OFFSETS_RAPID`, `WM_BED_PID` and `WM_NOZZLE_TEMP_CAL` already did). Run alone on a cold printer they still home first. 3 new tests.
- **Every `variable_` line of the `rpi_*` files has a comment (F-146).** 87 variables in `rpi_base.cfg`, `rpi_calibration.cfg` and `rpi_nozzle.cfg` and the 4 of `rpi_fan_guard.cfg` (Ultra and Ultra-S) now say what they hold and in which unit. Comments only, no value changed.
- **`WM_NOZZLE_TEMP_CAL` is now `WM_NOZZLE_FULL_PID` and tunes at the wipe position (F-147).** Each head is picked up and the PID is run at the wipe position (it was the middle of the bed). Then the nozzle heats back to the PID target, is wiped, cools to 140 C and is wiped a second time. The wait below 80 C between heads is gone (the 140 C wipe replaces it). The old name is removed everywhere (First Run Calibration stage 7, windows, Nozzle Change text, screen label, `--pid-cfg` message). 2 new tests (order of the steps, no move to X150).
- **The nozzle now heats at the wipe position (F-150).** New helper `_WM_GO_WIPE` (moves the head to the saved wipe position, does nothing when it is already there). `RESUME` (and so endless spool), `G29`, `NOZZLE_PREPARE`, `_WM_NOZZLE_PREPARE` and `POP` heat there; the three that purge on the bed go back to the purge spot after the heat. `LOAD_FILAMENT` and `UNLOAD_FILAMENT` pick the head up if it is not on the carriage, heat at the wipe position, wipe after the load or unload and park (they also home first when needed, and they now switch off the stepper of the head they used). `_WM_ACE_GRAB` heats at the wipe position when its head is on the carriage, and `ACE_WM_LOAD` (panel repo) moves the head there before the filament starts to feed. Every macro falls back to the old behaviour when the helper is missing. New render checks for all of them.
- **Nozzle heat growth measurement (`WM_NOZZLE_GROWTH_CAL`) homes only if the printer is not homed (F-149).** It was the one macro of the Full Offset Calibration that always ran `G28`. New render checks for both cases.
- **First Run Calibration: the end window shows the result of every test, and a queued start call can no longer replace it (F-148).** First found on a real run: a second `WM_FIRST_RUN_CAL` (clicked while the calibration ran) was queued and ran right after the end, so the start window took the place of Save and Restart. Now `WM_FIRST_RUN_CAL` ignores a call that arrives within 10 s of the end window, and `_WM_FIRST_RUN_CAL_DONE` lists: setter position, tool offsets, hot Z offsets (already saved), then input shaper (type and Hz for X and Y), bed PID (old to new Kp Ki Kd), bed mesh (just "Bed mesh") and nozzle PID per head (old to new), which are saved by Save and Restart. The start window text for stage 7 now says wipe position. 4 new tests.

- Tests: 25 new checks.

## 2.20.1

Found by the first fresh-SD install test (F-141): the end of the install told the truth too early, the Fluidd categories were not set up, and the doctor did not check them.

- **Extruder Setup in the installer now writes the ids it found (F-141).** The ids were read from Fluidd's button line, which ends in `|primary`, so the last id was `ac...|primary`; the writer refused it, the installer restarted the firmware anyway and said "in dock order now" while nothing was written. Now only 12-digit ids are read, and after the apply the files are read back: when they do not hold the new ids it says so, warns and keeps Extruder Setup pending. 2 new tests use the real button line.
- **The Fluidd macro categories are set up after Klipper is ready** (new place at the very end of the install). Before, they ran while Klipper was still stopped, so the macro names were unknown ("Moonraker did not answer (Not Found)") and the install said "open Fluidd once". Fluidd does not have to be opened first: the sorter creates Fluidd's macro settings itself. The panel's `--fluidd-categories` now waits up to 60 s for Klipper (panel 1.16.1).
- **The doctor checks the Fluidd categories** and offers to sort the macros. New doctor checks: saved_variables safeguard (timer and current script), ModemManager rule, `wm_canmatch.py` present, Klipper state, ACE Pro on USB, load cell on firmware V2 (offers the load cell menu).
- **Klipper's first state is no longer reported as an error.** The throw-away connections of the board matching leave the main board in a shutdown state; the start now does one firmware restart before it reports, and the last warning is dropped when Klipper is ready at the end (it said "error" although the printer was fine).
- **`wm_sv_guard.sh` uses a temp file of its own and runs one at a time** (a lock). The install and the 10-minute timer both wrote `saved_variables.cfg.wm-good.tmp` and one failed with "File exists".
- **New udev rule `99-wm-no-modemmanager.rules`:** ModemManager probed the ACE Pro (USB 28e9:018a) every 3.5 s while no Klipper held its port (258 reconnects in 10 minutes on the test Pi). The rule tells it to leave the ACE Pro, the MKS CAN adapter and Klipper boards (1d50) alone.
- **The backup folder is swept a second time at the very end** of the install: the board matching and the Wi-Fi step write backups after the first sweep, and the doctor then reported "some backups are outside ~/ultra-backup" right after a fresh install.
- **The chamber light is set up by itself (no doctor needed).** The screen board announces its light (`rpi_chamber_light.json`) some minutes after the install, when its own service has started, so the install found nothing. The installer now adds `wm-light.path`: it watches that file and runs `./installer.sh --light --yes` when it appears or changes (log `~/wm-light.log`). The doctor checks that it runs; the uninstall removes it.
- **First Run Calibration no longer contains Extruder Setup (F-142).** It has 6 stages (bed leveling, rapid offsets, hot Z offsets, vibration compensation, bed and hotend PID, nozzle temperature) and asks for Save and Restart once, at the very end. The CAN ids of the tool heads are set by the installer's Extruder Setup (`WM_EXTRUDER_SETUP` when you need it again). The old second stage after a firmware restart (`_WM_FIRST_RUN_CAL_REST`, `variable_full`) is gone.
- Tests: 16 new checks.

## 2.20.0

The installer finds the CAN ids of every board by itself, and Extruder Setup is required after it.

- **CAN boards are matched by the firmware name each board reports (F-140).** `scripts/wm_canmatch.py` (new) asks the bus which ids answer (five scans, because the load cell answers only now and then), connects to each id with a throw-away Klipper and reads the firmware name from its log: `KLP_MCU_` main board, `KLP_HUB_` hub, `KLP_EXT_` extruder board, `KLP_CELL_` load cell (factory firmware and V2 both), `KLP_THR_` tool head. The first start (when an id in the config is not on the bus, placeholders always are) and `--can-ids` now write the main board, hub, extruder board and load cell ids and the four tool head ids in id order, with no stored id and no factory screen. If a board is missing, two look the same, or a board answers only from its bootloader, nothing is written and the problem board is named. A copy of every changed file goes to `~/wm-rpi-backup/uuid-<time>/`.
- **Extruder Setup is required after that, and cannot be skipped (new `--extruder-setup`).** The four tool heads report the same firmware name, so their order is not known. Right after Klipper starts the installer shows a warning (look at the printer, all four tool heads in their docks, heaters off and cold, nothing in the way) and you can only press Enter; then it runs the screen's Extruder Setup (`_WM_MATCH_RUN`), waits for the result, and writes the dock order itself (`_WM_MATCH_APPLY`) when the tools did not come out in id order. It also restarts the firmware once when the main board is "shutdown" from the throw-away connections. A run that stops writes nothing and says why. Until it is done, `--doctor` and the end of the install say so (marker file `~/printer_data/.wm-extruder-setup-pending`). Unattended runs (`--yes`, Fluidd's Update) never move the printer: they say it is still to do.
- **The load cell lookup (`cell_uuid`) reads only real `*.cfg` files**, not the copies named `*.cfg.wm-before-...` next to them (a copy with the old placeholder was found first on the dev Pi and the CELL scripts used the wrong id).
- Tests: 20 new checks (matching, missing/duplicate/bootloader-only boards, copies outside the config folder, first start, forced Extruder Setup, doctor).

## 2.19.1

The Wi-Fi watchdog is removed.

- **The Wi-Fi watchdog (`wm-wifi-watchdog`, 2.11.0 to 2.19.0, F-061/F-136) is gone.** On 2026-11-18 the Wi-Fi chip of the dev Raspberry Pi 4 dropped off its bus twice (07:22 and 10:23) and neither the Wi-Fi restart nor the driver reload could bring it back; only a reboot or power cycle did. `installer.sh`: `step_wifi` now only turns Wi-Fi power saving off on the NetworkManager connection (as before); at every install, update and `--wifi` an old watchdog is stopped and deleted (`wifi_wd_remove`); the doctor says so when one is still there. Deleted `scripts/wm-wifi-watchdog` and `config/wm-wifi-watchdog.service`. README: the troubleshooting row says that only a reboot or power cycle (or a network cable) helps. Tests changed.
- Docs and comments: the dev Pi is a Raspberry Pi 4 (Wi-Fi chip BCM43455), not a Pi 400.

## 2.19.0

The screen board shows the factory camera and has the new ZR Tools screens; the Wi-Fi watchdog, webcam restart and panel backups fixes are in too.

- **The factory camera on the screen board is shown in Fluidd as Camera (item 37, F-138).** The board looks for a camera in its USB (`scripts/screen_board.sh`, new `step_screen_camera`, option `--camera`, also run by the install and the update): with one it writes its `crowsnest.conf` (720p, 30 fps, port 8080, `no_proxy: true`; your own file is kept, crowsnest's default file is replaced with a copy) and enables crowsnest, without one crowsnest stays off. The board service `wm-chamber-light-http` announces the address in `rpi_screen_camera.json` next to the chamber light. On the Pi the webcam questions start with "Is the factory camera plugged into the factory screen board?" (default yes, `--screen-camera yes|no`, saved as `SCREEN_CAM`): yes points nginx `/webcam/` at the board (`scripts/wm_crowsnest.py upstream`), Fluidd lists it as **Camera**, and the Pi's own cameras start at `[cam 2]` (port 8081, Camera 2 to 4; 0 to 3 cameras, 0 builds no webcam service). README: new section "The factory camera on the screen board", the wire (USB-A to MX1.25) is only for a Pi without the factory screen board.
- **ZR Tools on the screen board (F-137).** ZR Tools opens by itself on top of the main menu at the start and after every Klipper restart; the Back button goes to the previous page (from the ZR Tools main page to the KlipperScreen main menu); an offline page with Menu/System buttons when Klipper or Moonraker is down and ZR Tools in the Menu of the Connecting screen; ACE and endless spool switches, the nozzle growth switch (no flicker: a tapped value is held up to 5 s until Klipper reports it), the spool tap to edit; the Unload menu as ZR pages; every confirm question and every macro window (`prompts.py`: Start/Yes blue 78 px, Cancel dark, no pink buttons, text on a card, the window fits the screen) in one design; the message banner sits at the very top of the screen; bigger tiles on More, Timelapse and System; the Z trim and Tool setter pages in the same style. KlipperScreen changes: `zr_tools/ks_wm_patches.json` keys `prompts` and `screen` (a `done` entry marks a file that has them), `patch_ks_wm.py` understands it.

- **Wi-Fi watchdog can now recover a hung Wi-Fi chip (F-136).** `scripts/wm-wifi-watchdog`. On 2026-11-18 the radio command timed out and the driver reload failed with `Module brcmfmac is in use` (NetworkManager and wpa_supplicant held wlan0), so the Pi stayed off the network until a power cycle. The radio commands are now time-limited; the driver reload stops NetworkManager and wpa_supplicant first, removes `brcmfmac_wcc` and `brcmfmac`, unbinds and rebinds the SDIO host, and always starts NetworkManager again. New `sudo wm-wifi-watchdog --reload-now` runs the reload once. Tested on the dev Pi, a Raspberry Pi 4 (Wi-Fi back in about 10 s); a real chip hang could not be forced.

- **Webcams: Moonraker restarts as soon as a new `[webcam Camera N]` section is written (F-135).** `installer.sh`, new `moonraker_reload_webcams`. On the dev Pi `crowsnest.conf` had two cameras and `moonraker.conf` had `[webcam Camera 2]`, but Fluidd listed one because Moonraker had started before the section was written. Moonraker is now restarted right after the write (when its service exists; not in a dry run). Test added (it also passes on the old code, so it guards the restart but does not reproduce the miss).

- **The screen board installer puts the board user into the sudo group automatically (item 35).** `scripts/screen_board.sh`, new `step_sudo_group`, called before the existing sudo-without-a-password step. Same behaviour as the load cell V2 installer: if the board user is not in the `sudo` group it is added (`usermod -aG sudo`), without a question; it takes effect at the next login. Nothing is done when the user is already in the group, on a dry run it only says what it would do. The existing question about sudo without a password (and `--no-sudo-rule`) is unchanged. New tests in `tests/run_tests.sh`; the ACE panel installer 1.16.0 does the same.

- **Panel backups (item 36b).** The ACE panel installer 1.16.0 writes its undo folders, the saved original Fluidd, its Fluidd copies and its macro lists straight into `~/ultra-backup` (`installer/acepro-panel`, `fluidd-page`, `fluidd-macros`) and moves its old folders there once. The backup helper never prunes `installer/acepro-panel` (new test), and **Remove > ACE Pro** looks for its saved copies there first (the old `~/acepro-backup` as fallback). README section "One folder for every backup" updated.

## 2.18.1

- README: the false-touch text and the `samples_tolerance` troubleshooting row now say that most false touches are a broken read of the load cell board and point to firmware V2 (section 4.1b); the tolerance in the text is now 0.05 (it said 0.1).

## 2.18.0

- **Load cell board firmware V2 in the install (item 45).** A full install now ends with a check of the load cell board (CELL): when the board is not on the newest patched firmware of the project [wm-load-cell-mcu](https://github.com/ducati1198/wm-load-cell-mcu), the installer downloads that project into `~/wm-load-cell-mcu` and runs its flash script (it shows the plan and asks once; a factory bootloader is replaced in software first). A board that already runs V2 is left alone. Never in an update, never without an answer (`--yes` and Fluidd's Update button only note it), skipped with `--no-load-cell`. New `./installer.sh --load-cell` and **Advanced → Load cell board** open the project's menu (flash V2, factory firmware, restore the original bootloader, check the bootloader, update). New functions `step_load_cell`, `do_load_cell`, `cell_get`; 9 new tests.

## 2.17.1

A better tip for the unload and a guard for its cooling. Tested on a ZR Ultra-S (T2 and T3, with and without the ACE Pro).

- **ZR Tools: the filament tip is formed with a cooling step (F-119, B-069, B-070).** `zr_tools/zr_tools.cfg`, `_WM_UNLOAD_TIP` and `_WM_LOAD_SETTINGS`. The old tip had a long string and a thick blob, and one tip stuck in the tool. After the snap the heater now goes `cool_drop` (30 C) lower and the macro waits for that temperature, then `cool_s` (4 s) more, so the tip hardens before the slow pull; the pull is 45 mm at `pull_speed` 20 mm/s (was 10), and `tip_push_mm` is 0 (was 3). The cooling target is never lower than `min_extrude_temp` of the extruder plus 5 C (180 C on this printer): below `min_extrude_temp` Klipper refuses the pull and the unload stops with the filament held. Used by `ZR_RETRACT`, `ZR_UNLOAD` and the ACE unload of panel 1.15.0. Tested: ACE unload of T2 twice, `ZR_RETRACT` and `ZR_LOAD` of T2 with the ACE off; tip judged good.
- The zr_tools.cfg of the Pi is replaced as before (an edited copy is kept as `zr_tools.cfg.zrbak_*`), so your own values of the tip settings are saved there.

## 2.17.0

Tool offset calibration made safer and faster, the zr_tools pair without the Purge button, and two installer fixes.

- **Macro patch list: a line changed in three versions no longer breaks the older entries (B-066).** `scripts/wm_macro_patches.py`. An older fix whose lines a later version changed again counted as done only when every later fix was in; the later fix of the touch tolerance (0.1 to 0.05) made the fix of 2.14.0 count as missing and its older neighbour with it, so a second update run reported lines "different on this Pi". Fixes are now checked newest first. An older fix whose lines were changed again counts as done only when a later fix that rewrote those same lines is really in the file, so lines you changed yourself are still left alone and reported (exit 11). Found by the "second run changes nothing" test.

- **Undo no longer overwrites the restored Fluidd (B-064).** `installer.sh`. `./installer.sh --undo` restored `~/fluidd` and then the Fluidd backup copied over it again; the restore now keeps what the undo brought back. Test added.

- **Offset calibration: hot Z is kept, X and Y are checked, touches are tighter (F-114, F-116, F-117; items 39, 40, 41).** `rpi-cfg/rpi_calibration.cfg`, `factory/*/config/offset_calibrate.cfg`. `WM_OFFSETS_RAPID` and `WM_OFFSETS_ACCURATE` now home only when the printer is not homed and set all extruders to 140 C at the start. The saved flag `wm_hot_z_done` (set by `WM_OFFSETS_Z_HOT` when its run passes) makes both keep the saved hot Z of T1 to T3 and save only X and Y; without the flag the Z of the run is saved as before. New hidden helper `_WM_OFFSET_CHECK` runs after each tool: when the new X or Y differs more than `xy_limit` (0.2 mm, one setting in each macro, `XYLIMIT=n` in rapid) from the saved one, it puts the old values of that tool back, turns the heaters and fan off and stops with a message. The factory touch tolerance `samples_tolerance` of `[tools_calibrate]` is 0.05 mm (was 0.1), tested with the CELL firmware V2: 240 touches, 0 retries. The tool setter helper touches the block ends 1.0 mm below the block top (`mid_drop`, `mid_wadd`, `mid_tol` in `_WM_SETTER`) so the cone of the nozzle meets the block and the nozzle cannot climb it (B-065); the block middles take one touch per end and a length check, with the right block middle from the front end and the known length when needed. Tests: `tests/rpi_cfg_render.py` (preheat, homing, flag, limit, restore) and the tolerance check in `tests/run_tests.sh`. The macro patch list is made at version time (`tools/make_macro_patches.py`).

- **ZR Tools: the Purge button and `ZR_PURGE` are gone (F-104); Load and Unload without an ACE are new (F-106, B-054).** `zr_tools/zr_tools.cfg`, `zr_tools/zr_tools.py`, `INSTALL.md`. `ZR_LOAD T=n` picks up the tool and heats it at the wipe area to its saved filament temperature; you then insert the filament and the head sensor starts WonderMaker's own load, so there is one purge, not two. Filament already in: it pushes `load_push_mm`, wipes and parks. `ZR_RETRACT` and `ZR_UNLOAD` pick up the tool, form the tip at the wipe area with the shared `_WM_UNLOAD_TIP` (also used by the ACE unload in the panel's `rpi_ace.cfg`), wipe, park. Settings in `_WM_LOAD_SETTINGS`. On the touchscreen's tool page the Purge button is removed: with an ACE the Feed assist button spans the two left columns under Load and Unload, without an ACE Load and Unload are two rows tall; the confirm texts say what happens. Tests: `tests/rpi_cfg_render.py` (ZR_LOAD render checks, no ZR_PURGE), a check in `tests/run_tests.sh`. Screen bundle rebuilt.

## 2.16.0

Troubleshooting logs and a black box, one folder for every backup, the print start purge and the files tested on the printer since 2.15.0. Tested on a ZR Ultra-S; the install from zero and the update from 2.15.0 were run on a Raspberry Pi 4 without a printer.

- **The Pi's tested files come into the repository (Pi-only work of F-096 to F-107).** `rpi-cfg/rpi_base.cfg` now also holds homing, `z_rise`, the idle timeout, the bed warp wait and the print start purge `_WM_START_PURGE`; the separate `rpi_homing.cfg` and `rpi_bed_soak.cfg` are gone. An update moves the old files and their include lines out (copies in `~/ultra-backup/config/<date>/rpi-join-*`). `rpi_calibration.cfg` and `rpi_auto_speed.cfg` are the tested versions.
- **Factory files, both models.** New Klipper driver `wm_print_info.py` (the slicer's tool list and temperatures of the file, used by the print start purge; `[wm_print_info]` in `printer.cfg`, copied into Klipper's extras by the update). Updated `air.py`, `collision_detect.py`, `feed_slot.py`, `stall_sensor.py`, `tools_calibrate_core.py`, `macros.cfg` (`START_PRINT` calls `_WM_START_PURGE` when it exists, else the old left-edge purge; the probe count message); `printer.cfg`: 9 x 9 probe points, bed mesh tension 0.2, fade 1 to 10 mm. Checksum lists regenerated. The macro patch list brings the config changes to a Pi that is already installed (only where the lines are still the factory text).
- Held back until the screen board can be read again: `zr_tools/zr_tools.cfg` and `zr_tools.py` (Purge button removed with the macro, the better Load), as one pair.
- **Troubleshooting logs in Fluidd (`scripts/wm_log_digest.py`, `config/wm-log-digest.service`, `./installer.sh --logs`).** `klippy.log` is mostly a copy of the config written at every start, so real events are buried. A small service (it only reads) now writes `wm-events.log` (one line per event), `wm-config-check.log` (config problems after every start: missing or doubled includes, config below SAVE_CONFIG, a section defined twice, the unsupported Jinja tag `do`, `;` `#` `*` in RESPOND text, files nobody includes) and `wm-ace.log` (the ACE Pro driver lines, console messages and the USB serial port appearing or disappearing) into `~/printer_data/logs`, where Fluidd shows them under Configuration > Other Files, plus a copy of the black box. Limits: events 1 MB x 3 and 120 lines a minute, ace 500 KB x 2 and 200 lines a minute. Installed in every install and update, checked by the doctor, stopped by `--uninstall`.
- **Black box (`scripts/wm-blackbox`, `config/wm-blackbox.service`, `config/50-wm-persistent.conf`).** One line every 10 seconds to `/var/log/wm-blackbox/blackbox.log` (power flags, temperature, core voltage, load, memory, USB and disk kernel messages), forced onto the disk, and a note at the next start whether the last stop was clean. `wm-blackbox report` shows the last crash. The system log is kept on the disk (200 MB) so a crash leaves a trace. Installed with the logs.
- **Support bundle (`--support-bundle`) holds more.** The new logs, `klippy-real.log` (the last 1500 klippy lines without the config copy and the Stats lines), `console-last-300.txt`, `printer-state.txt` (Klipper state, print state, config warnings, ACE status), `files-and-versions.txt` (date, size and checksum of every config file, program versions), and the new services in the system report. A `README.txt` in the bundle says where to look first. All scrubbed as before.
- **One folder for every backup: `~/ultra-backup` (`scripts/wm_ultra_backup.py`, `./installer.sh --ultra-backup`, item 36).** Sorted by type (`settings`, `config`, `fluidd-page`, `fluidd-macros`, `installer`, `drivers`, `other`) with the date inside; the newest copy of each config file stays next to it; limited to 400 MB (oldest go first) and nothing is written below 2 GB free; `INDEX.txt` records every move. `~/wm-backups` is now `~/ultra-backup/settings` (the backup, restore and clean-up pages follow); the installer's migration copies go to `~/ultra-backup/config/<date>/`. The old places are moved at the next install or update. The safeguard copy `saved_variables.cfg.wm-good` `printer.cfg.wm-model-bak`, the installer records and the newest folder of each undo store (`~/wm-rpi-backup/old-*`, `~/acepro-backup/wm-*`, `~/fluidd_backup_*`) are never moved, so `--undo` keeps working. Tests: `tests/test_ultra_backup.py` and a section in `tests/run_tests.sh`.
- **The Fluidd console keeps 1000 lines again (`[data_store] gcode_store_size`).** 2.x set 5000; the value is now 1000 (the Moonraker default, written down so it is visible). A value you set yourself is kept.
- **Webcam: "Set up the cameras again" asks again (B-060).** The answers saved by the first install (for example 1 camera) hid the questions, so a second camera was never written. The menu entry and `--webcam-setup` now ask again, and the number of cameras found is the default. Test added.
- Tests: `tests/test_log_digest.py` (rules, limits, rotation, config check) and a section in `tests/run_tests.sh` (install, second run, dry run, replace an old script, doctor, uninstall wiring, bundle contents and scrubbing).

## 2.15.0

- **Touchscreen: the steps of Tool Setter Position on their own page (`zr_tools/wm_setter.py`).** The adjust window had 24 step buttons in six rows without a label (KlipperScreen puts all text of a window on top) and jumped back up after every step. On the touchscreen it is now a page built like the Move page: X left, X right, Y back, Y front, Z up, Z down, one row to choose the step (0.05, 0.1, 0.5, 1 mm), the numbers now / saved / moved, and Find automatically, Save, Back to saved, Close. It opens by itself after Start, closes when the helper closes, and calls the same macros, so the limits are the same. The start window with the pictures, the Find result and the Save windows are unchanged. Fluidd is unchanged.
- **Touchscreen: Z trim on one page (`zr_tools/wm_ztrim.py`).** One screen in place of two windows: T0 to T3 with their saved trim (tap one to choose it), two big buttons Closer to the bed and Further from the bed, the step (0.01, 0.02, 0.05, 0.1 mm), Set this one to 0, Set all to 0 (asks first), Close. Same macros and the same 0.30 mm limit.
- **How:** three new changes to KlipperScreen's `prompts.py` in `ks_wm_patches.json`: a window whose buttons call `_WM_SETTER_STEP`, `_WM_Z_TRIM_WIN` or `_WM_Z_TRIM_STEP` is not shown, its page opens (or is refreshed) with the window's data. When the page cannot load, the window opens as before. No macro changed. `screen_board.sh` copies the two pages at install, update and repair.

## 2.14.0

- **Tool setter position helper (`WM_SETTER_PROBE_POSITION`, `rpi-cfg/rpi_calibration.cfg`; Fluidd category RPI Calibration, touchscreen Calibrate > Tool setter position).** The offset calibration starts every touch from one saved position next to the tool setter (the two small blocks at the back right of the bed): `probe_position` in `saved_variables.cfg`, X, Y, Z and two offsets. Until now it was set by eye and typed by hand. The helper puts the T0 nozzle there (the last part down with the touch sensor on, so it stops when it meets something) and opens a window with pictures of the right position.
  - **Find automatically** (T0 only, about 5 minutes) does it all: it touches the top of the back block from above and sets the height to that top minus 0.5 mm (the middle of the 1 mm straight nozzle tip), touches both blocks on both faces for X and Y, and touches the two ends of each block for the middle of their 6 mm width. One window shows what was found. **Save with middles** writes X = middle of the back block, Y = middle of the right block and the two offsets that keep the calibration touching there; **Save found** keeps the factory offsets. The line before is kept as `probe_position_backup` (**Restore old**), and **Test with T0** runs the real calibration touch from the new position.
  - When the quick search fails (no block top, a face not touched, or a touched width that is not about 2.75 mm) a window says why and asks before the **wide search**, which starts 10 mm to the left and in front of the saved position and sweeps slowly until it meets the blocks. The toolhead needs that room next to the dock.
  - Step buttons (1, 0.5, 0.1, 0.05 mm) adjust by hand, within 10 mm of the saved X and Y and not lower than 3 mm under the saved Z.
- **New module `wm_tool_touch.py` (`[wm_tool_touch]`, command `TOOL_CALIBRATE_TOUCH`)**: one touch of the tool setter in one direction with a travel limit, back to the start, result in `printer.wm_tool_touch.touch`. WonderMaker's `tools_calibrate` driver is not changed. The update copies the module before `rpi_calibration.cfg`.
- **False touches of the tool setter.** Its load cell sometimes reports a touch without contact (broken sensor reads, about 1 in 90, always the same few values; measured on a ZR Ultra-S with load cell firmware `KLP_CELL_WM_ZRU_20251223`). The helper's touches run with a low acceleration after a short rest, must agree two or three times within 0.1 to 0.3 mm and are repeated when they do not, and a touch without travel is thrown away. The block top is only taken from two spots that agree (the two touches of a spot within 0.05 mm, two of the five spots within 0.3 mm): one false touch in the air above the block is dropped instead of setting the height. The factory offset calibration (`[tools_calibrate]` in `offset_calibrate.cfg`, both models, and through the macro patches) now needs its three touches within **0.1 mm** (was 0.5) and tries **6** times (was 3), so Offsets rapid and accurate redo a false touch instead of using it.
- **Pictures in a window.** A macro can show pictures with `RESPOND TYPE=command MSG="action:prompt_image name [name ...]"`. The touchscreen shows `KlipperScreen/wm_images/<name>.png` side by side (KlipperScreen patch list, `prompts`); Fluidd shows them with the ACE Pro panel 1.13.0. A screen without the change ignores the line.

## 2.13.0

The hub sensors are tangle sensors, and the touchscreen comes back by itself. Goes with wm-ultra-fluidd-acepro-panel 1.12.0.

- **The four hub sensors (`path_0`..`path_3`) are filament tangle sensors, not filament sensors** (`hub.cfg`, both models, and through the macro patches on a Pi that is already installed). They fire when the filament is pulled tight: a tangle on the spool, or a finished spool whose end is fixed to the spool. They still pause the print; the message now says so ("Filament tangle on T0 (tool 1): the filament is pulled tight. The print is paused. Free the filament, then resume.") instead of "Filament runout on path 0". Each one also tells the endless spool of the Fluidd panel which toolhead tangled (`_WM_ENDLESS_TANGLE`, only when that macro is installed), so an identical toolhead can take over.
- **A nozzle that has to heat during a print waits at the wipe position** (`rpi-cfg/rpi_base.cfg`: `_WM_HEAT_AT_WIPE`, `_WM_HEAT_BACK`, called by `M109` in `macros.cfg` and `_WAIT_TOOL_TEMPERATURE` in `change_macros.cfg`, both models, and through the macro patches). Before, it heated wherever it stood: at the park position after a pause, and after a tool change **on the part**, because the printer returns to the print position and lowers Z before it waits for the temperature. Now the nozzle on the carriage lifts 2 mm, goes to the wipe position, heats there and goes back to the spot it left, so what drips while heating falls at the wipe area. Only in a print (its start and a pause too), only when the nozzle is more than 5 C under its target, only with X Y Z homed; a toolhead heating in its dock does not move, and loading filament outside a print is unchanged.
- **Touchscreen: KlipperScreen keeps trying to reach the Pi** (screen board, `screen.py` through `patch_ks_wm.py`). It stopped after 4 failed tries and stayed on "Connecting to ..." until somebody tapped Retry, also when the Pi was back a minute later (seen twice after a Wi-Fi hang of the Pi). Now it starts a new round of tries 30 seconds after it stopped, again and again, until the Pi answers.

## 2.12.0

For the endless spool of the Fluidd panel (wm-ultra-fluidd-acepro-panel 1.11.0), and a clearer Doctor.

- **The saved tool mapping is reset when a print ends or is cancelled** (`PRINT_END`, `CANCEL_PRINT` in `macros.cfg`, both models, and through the macro patches on a Pi that is already installed). They already put `box_modify_t0`..`t3` back to 0 1 2 3; the saved copies `box_modify_tN_backup`, which `RESUME` reads, kept their last values. After an endless spool swap (tool 0 printed by toolhead 1) a pause during the heating of the next print, followed by a resume, would have given tool 0 the wrong toolhead.
- **`RESUME` purges 20 mm** at the wipe position before the print continues (WonderMaker: 10 mm). This is every resume, also the one after an endless spool swap, where it is the only purge.
- **Doctor: each Pi config file is named by what it does.** A missing or not included `rpi_homing.cfg` was reported as "calibration macros ... WM_BED_LEVELING". Now every file of `rpi-cfg/` has its own name and its own consequence; for `rpi_homing.cfg`: G28 without the 5 mm bed drop, and tool changes, the nozzle wipe and ACE loads stop with "Unknown command z_rise".
- Checked, nothing to fix: `z_rise` is defined once (`rpi_homing.cfg`), loaded, and found by all 19 callers; the factory `printer.cfg` files have none on purpose.

## 2.11.0

Bed warp wait before the bed mesh, `ADAPTIVE=1` as a number, the Wi-Fi hang, and a lighter touchscreen. Goes with wm-ultra-fluidd-acepro-panel 1.10.0. Tested on a ZR Ultra-S and a TM-T1 screen board.

- **Bed warp wait (`rpi-cfg/rpi_bed_soak.cfg`, `START_PRINT` in `factory/<model>/config/macros.cfg`).** After the bed reached its temperature, before the wipe and the bed mesh, the print waits so the bed plate stops bending: 2 s per degree (110 s at 55 C), a warm bed only for the missing degrees, with a line every 15 s. Switch `Bed_Warp_Stabilisation` (on by default, kept after a restart), window `WM_BED_SOAK_MENU`, Bed warp button on the touchscreen's ZR Tools page. `WM_BED_WARP_MEASURE` measures how the bed moves while it heats and saves the wait for that temperature by itself (the saving is new and not yet run on a printer). Tested in a print: 110 s at 55 C, then the mesh. An update adds the two `START_PRINT` lines to an installed `macros.cfg` through the macro patch list (README 4.8).
- **Main board fan is called MCU Fan (`printer.cfg`, both models and all variants).** `[controller_fan motherboard_fan]` is now `[controller_fan MCU_fan]`, so Fluidd shows "MCU Fan". Nothing else uses the name. At an update the printer.cfg merge renames the section (only its header line), so values you changed in it stay and the fan is never there twice (two sections on pin PA8 would stop Klipper).
- **`START_PRINT ADAPTIVE=1` (B-008, `macros.cfg`).** Klipper passes `ADAPTIVE=1` as the text "1", and the factory macro compared it with the number 1, which is never true: a start line with `ADAPTIVE=1` and no mesh corners always got the full 7 x 7 bed mesh. It is compared as a number now, so Klipper's adaptive mesh runs. Prints whose start line sends the mesh corners (the OrcaSlicer setup of README 4.2) are not affected. Tested: 3 x 3 adaptive mesh around the object.

- **No temperature graph on the screen board's main menu and Temperature page (`zr_tools/ks_wm_patches.json`, keys `main_menu` and `temperature`).** The graph drew up to 1200 points per line for every heater in Python on a board without a GPU, and took a whole core once its 20 minutes were full: KlipperScreen 96 percent, X 16 percent. Without it: 13 and 2 percent. The temperatures are still shown as numbers, and Cooldown, the presets and the number pad are unchanged.
- **A KlipperScreen stop or restart no longer opens the rescue window (`scripts/screen_board.sh`).** `xinit` answers a stop with exit code 1, so systemd counted every restart as a crash and opened the rescue window, and the next start then hit the rescue window's own X server ("Server is already active"). `/usr/local/sbin/wm-ks-start` now ends `xinit` on a stop and exits 0 (a real crash keeps its code; 3 crashes in 2 minutes still open the rescue window), and `KlipperScreen.service` is ordered after `wm-screen-rescue.service`. Boards installed before get both at the next update (copies `*.wm-before-stopfix-<time>`), and every restart of the script clears a failed state and starts KlipperScreen again when needed.
- **The Pi's Wi-Fi hang (`scripts/wm-wifi-watchdog`, `config/wm-wifi-watchdog.service`, `./installer.sh --wifi`).** Seen on a Raspberry Pi 4 (Wi-Fi chip BCM43455): the Wi-Fi chip (brcmfmac over SDIO) stopped answering ("CMD53 sg block write failed -110") while the Pi, Klipper and Moonraker kept running, so Fluidd, SSH and the touchscreen lost the printer until a power cycle (the black box showed the Pi alive the whole time). On a Pi whose network is Wi-Fi through NetworkManager, every install and update now turns Wi-Fi power saving off on the active connection (a copy of the connection file is kept) and installs a watchdog that pings the router every 30 s: 3 misses turn the Wi-Fi off and on, still nothing 2 minutes later reloads the Wi-Fi driver. It never reboots the Pi and never touches Klipper; its steps are in `journalctl -t wm-wifi-watchdog`. A Pi on a cable is left alone. The doctor checks it, uninstalling stops the watchdog.
- **Touchscreen status for Fluidd (`zr_tools/wm-chamber-light-http`).** The board's light service answers `GET /status` (version, newest version on GitHub read at most every 6 hours, board CPU, KlipperScreen CPU, free memory, KlipperScreen state) and uploads the same every minute as `wm_screen_status.json` into the Pi's config folder. The Toolheads card of the Fluidd panel (wm-ultra-fluidd-acepro-panel 1.10.0) shows it, with an "update" chip when the board is behind.

## 2.10.0

Fewer files in the config folder. Nothing in the macros changed: the same sections, only in fewer files. Tested on a ZR Ultra-S (Klipper restarts, every macro and switch loaded, G28, host MCU, temperatures, chamber light).

- **`rpi-cfg/rpi_base.cfg`** holds the small always-on helpers that were separate files: `rpi_virtual_pins.cfg` (first, so the switch pins exist before anything uses them), `rpi_safety.cfg`, `rpi_print_end.cfg`, `rpi_tool_leds.cfg`, `rpi_head_sensors.cfg`, `rpi_unload.cfg`, and the `SET_GCODE_OFFSET` wrapper (from `rpi_pi.cfg`). Each part starts with its old file name.
- **`rpi-cfg/rpi_calibration.cfg`** now also holds the Z offset tools (was `rpi_zoffset.cfg`).
- **`rpi-cfg/rpi_homing.cfg`** (new): `homing_override`, `Z_HOMING`, `z_rise`, `_z_rise_run` and `idle_timeout`, moved out of the factory `printer.cfg` (both models, all 8 variants). `printer.cfg` keeps the hardware settings.
- **`rpi_pi.cfg` is written by the installer** (`scripts/wm_rpi_pi.py`) from the parts this Pi uses: `host-mcu` (`[mcu rpi]`), `pi-temp` (`config/rpi_pi_temp.cfg`), `board-temps`, `light` (`WM_CHAMBER_LIGHT`). These were `rpi_mcu.cfg`, `rpi_pi.cfg`, `rpi_mcu_temps.cfg` and `rpi_light.cfg`. The `--pi-sensors` step still restarts Klipper after adding a part and puts everything back when Klipper does not come up.
- **Update from 2.9.0 or older:** the old files leave `printer.cfg` and are kept in `~/wm-backups/rpi-join-<time>` and `~/wm-backups/rpi-pi-<time>`; the homing sections leave `printer.cfg` through the printer.cfg merge (it asks first). The doctor reports `rpi_pi.cfg` and homing sections that are still in `printer.cfg`.
- A lost `[include]` line of an `rpi_` file is added again below `rpi_base.cfg` (before, at the top: a lost `rpi_calibration.cfg` line would have come back above the switch pins and Klipper would not start).
- In the config folder: 20 `rpi_` files on the test printer became 11 (the ACE panel's four files are unchanged).
- Not changed on purpose: WonderMaker's own files (`extruder0-3.cfg`, `wm_zru_*.cfg`, ...): each `extruderN.cfg` is one toolhead and the include lines choose how many toolheads a printer has; tools and WonderMaker's scripts use them by name.

## 2.9.0

The fixes and tools made on the dev Pi since 2.8.0 that were tested on a ZR Ultra-S. Held back for a later version (built, not yet tested in a print): the bed warp wait before the mesh (Bed Warp Stabilisation) and `START_PRINT ADAPTIVE=1` read as a number.

**New**

- **Live Z adjust per tool (`rpi_zoffset.cfg`, `_OFFSET_SET` in `change_macros.cfg`, `SET_GCODE_OFFSET` in `rpi_pi.cfg`).** Z+ / Z- during a print changes only the tool on the carriage, and each tool gets its own adjust back at every tool change (before, a tool change reset it). Every print starts at 0. After the print (also after a cancel) the window `WM_LIVE_Z_MENU` offers **Save all** (added to the Z trim of each tool) or **Do not save**. `Z_OFFSET_APPLY_PROBE` and `Z_OFFSET_APPLY_ENDSTOP` (Fluidd's and the touchscreen's save buttons) open that window instead of baking the tool offset, trim and heat growth into the probe. `WM_LIVE_Z_ZERO` zeroes only the live adjust. The heat growth follows a nozzle temperature that goes up during the print. Tested in a print with 4 tools and 12 tool changes.
- **One Z trim per tool.** The trim for all tools is gone (two values that add up were easy to set by mistake). A trim for all tools left from 2.8.0 is added to each tool's trim once at the first start (`_WM_Z_TRIM_MIGRATE`); the print height does not change. `WM_Z_TRIM` needs `T=`.
- **Head filament sensors of the docked tools back on, and a load queue (`rpi-cfg/rpi_head_sensors.cfg`).** The tool change switched the sensors of the docked tools off and nothing switched them on again, so filament pushed into a docked tool by hand did not load. `WM_HEAD_SENSOR_WATCH` switches them on whenever no print runs or is paused and Klipper is idle. A filament pushed in while Klipper was busy (another tool loading) was dropped by Klipper; it is now queued and loaded afterwards, in order. Each `insert_gcode` (`extruder0-3.cfg`) marks its load with `_WM_HEAD_MARK` (only when that macro exists).
- **Speed test with a Save window (`rpi-cfg/rpi_auto_speed.cfg`, `scripts/wm_speed_limits.py`).** `WM_AUTO_SPEED` (klipper_auto_speed by Anonoei, MIT, shipped in `factory/<model>/klipper/klippy/extras/`) finds the highest acceleration and speed without lost steps, inside a zone that keeps clear of the tool docks. It needs a calibrated input shaper: without one it offers **Calibrate input shaper** first and comes back after the restart (tested: speed 390 without the shaper, 700 with it). The result window has **Check first**, **Save** (writes `max_accel` and `max_velocity` into `printer.cfg` with a copy, never above the input shaper's limit, then offers a Klipper restart) and **Do not save**. Needs the gcode shell command extension; removing the extension takes it out too.
- **Touchscreen (screen board and KlipperScreen on the Pi):** a **Sensors** page and a sensor strip with friendly labels, buttons for the Z calibration macros on Calibrate and the Unload menu on More, the live Z adjust on the print and Fine Tuning pages with a **Save Z Trim** button after a print, windows that show every text line and close at once, and the sensors read again after the start. KlipperScreen's own files are changed by `zr_tools/patch_ks_wm.py` (list `zr_tools/ks_wm_patches.json`, a copy `<file>.wm-orig` first).
- **The Pi finds its screen board (B-034).** The Pi never asked for the screen board's address; the board announces it to the Pi for the chamber light (`rpi_chamber_light.json`). `./installer.sh --board add` without an address now takes that board, and the Pi install and update offer to add it when it is not added yet (asks the board's ssh password once).
- **Screen board time zone (B-033).** The board comes set to China time. The board install asks for the time zone while it is still on China time (`--tz NAME` answers it ahead), `screen_board.sh --set-tz NAME` sets it alone, and the Pi gives every board it knows its own time zone at `--board add` and at every board update; the doctor reports a board on another zone.

**Faster**

- X and Y home at 80 mm/s (was 50). `z_rise` does nothing during a print (it asked the endstops at every dock move). The wait before the tool unlocks is 0.3 s (was 1 s) and the carriage backs off the dock at 12000 mm/min. Z speeds stay (a faster Z tripped the Z stall detection). Tested in prints.

**Fixed**

- **Idle timeout during a pause (`printer.cfg`).** It turned off the heaters of a paused print. Now during a pause only the nozzles go off; bed, chamber and motors stay so RESUME works. Outside a pause it turns off all heaters and the motors (before: only the nozzles).
- **`G28 X Z`, `G28 Y Z` and `G28 X Y Z` homed nothing (`printer.cfg`, `homing_override`).** They now home the axes named.
- **Touchscreen windows** showed only their last text line, and a Dismiss or button press waited until a busy Klipper had finished. Sensors showed off after a Klipper restart.
- **Cleanup:** dead macros removed: `_SAVE_SPEED`, `_RESTORE_SPEED`, `_OFFSET_RESET` (`change_macros.cfg`), `_START_PROBE`, `_RGB_CLOSE` (`macros.cfg`), `_CALIBRATE_MOVE_OVER_PROBE` (`offset_calibrate.cfg`), `_GANTRY_TRIGGER` (`load_cell.cfg`), `WIPE_NOZZLE_SIMPLE` (`fz-wipe-nozzle.cfg`). Nothing called them. On a Pi that is already installed the last two stay (harmless); the others go with the macro fixes step.

**Update on a Pi that is already installed**

- The `printer.cfg` changes (homing, `z_rise`, `homing_override`, idle timeout) come with the printer.cfg merge of the update (`./installer.sh --cfg-merge`), which asks first. `max_velocity` and `max_accel` are not touched.
- The macro fixes step also handles a fix whose lines a later version changed again (it no longer reports those as "different on this Pi"), and `tools/make_macro_patches.py` handles a block removed at the end of a file.
- The speed test module and `wm_speed_limits.py` are copied by the update; `rpi_head_sensors.cfg` and `rpi_auto_speed.cfg` are added to `printer.cfg` like the other rpi-cfg files.
- Tests: new checks for all of the above.

## 2.8.0

Z offset tools with a guided calibration, an unload menu, pause guards, the chamber light through Moonraker, and the fixes found on the dev Pi since 2.7.10. Everything was used on a ZR Ultra-S unless a line says otherwise.

**New**

- **Z offset tools (`rpi-cfg/rpi_zoffset.cfg`, README 4.3).**
  - `WM_OFFSETS_Z_HOT`: the Z offset of every tool measured the way a print takes its reference: bed 60 C, nozzle 140 C, wiped, touches at the bed centre, T0 first and last. Only Z is replaced. Nothing is saved when the two T0 results are more than 0.02 mm apart.
  - `WM_NOZZLE_GROWTH_CAL`: one-time measurement of how much a nozzle grows with heat (touch at 250 C, 140 C, 250 C). The correction is applied at every tool change above 140 C. On / off switch **Nozzle Heat Growth** in Fluidd, Outputs.
  - `WM_Z_TRIM` and the window `WM_Z_TRIM_MENU`: a saved first layer adjustment for all tools and per tool, kept across tool changes and restarts.
  - `WM_FULL_OFFSET_CAL`: a window that runs the three steps one after the other (X and Y with `WM_OFFSETS_ACCURATE`, hot Z, heat growth) and explains the first layer test print and the trims.
  - `_OFFSET_SET` (`change_macros.cfg`) adds the trims and the heat growth to the saved tool offset. All are 0 until you set them.
  - `START_PRINT` wipes T0 once more right before the bed mesh.
  - One touch that is not counted before the counted touches, and a console line every 30 s while a nozzle or the bed heats or cools (`_WM_WAIT_TEMP`). These two were only checked offline, not in a run on the printer.
- **`first-layer-stl/`:** flat test squares, one per tool head with its number cut out, and a 5 patch bed test. Also `Trim_Test_80x80.3mf`, a ready-made OrcaSlicer project: four squares of 80 x 80 mm, 0.2 mm high, one per tool head (square 1 = T0 to square 4 = T3), PLA 220 C, bed 55 C. Open, slice, print, then correct with `WM_Z_TRIM_MENU`.
- **`WM_FULL_CALIBRATION` is now `WM_FIRST_RUN_CAL`** (window title First Run Calibration, also on the touchscreen's Calibration page). It has 7 stages: the new stage 4 runs `WM_OFFSETS_Z_HOT` right after the rapid offsets, because those measure Z cold. The new stage was only checked offline.
- **Unload menu `WM_UNLOAD_MENU` (`rpi-cfg/rpi_unload.cfg`):** one tool or all tools, with or without an ACE Pro, confirm window, saved temperature, empty tools skipped, refused during a print or pause. `WM_UNLOAD_STOP` drops the rest.
- **Own virtual pin driver `wm_virtual_pins.py`** (`rpi-cfg/rpi_virtual_pins.cfg`, pins named `wm_pin:`), so Fluidd switches work with or without the ACE driver. Based on Pedro Lamas's virtual_pins (GPLv3).
- **Chamber light through Moonraker.** The light is the power device `chamber_light` (`scripts/wm_light_conf.py` writes it into `moonraker.conf` from the address the screen board announces, and corrects it when the board gets a new address). New macro `WM_CHAMBER_LIGHT` (`config/rpi_light.cfg`), and a print turns the light on at its start. The two Light buttons of the touchscreen now switch that device instead of calling the root helper, so Fluidd and the screen always agree; a board patched by an older version is brought up to date by its Update. New command `./installer.sh --light`; an install, `--update` and the Doctor do it too. The light service and the root helper on the board stay.
- **Start-up safety check (`rpi-cfg/rpi_safety.cfg`):** the grip check is switched on again when an interrupted filament insert left it off.
- **One good copy of `saved_variables.cfg`** (2.7.11, never published on its own): see below.

**Fixed**

- **`PAUSE` twice, `RESUME` without a pause (`macros.cfg`, `rpi_print_end.cfg`).** A second `PAUSE` during a pause ran the whole pause again and lost the tool map of the print. It now does nothing and says so. `RESUME` outside a pause says "Nothing to resume". The tool map is kept for the resume.
- **`ZR_RETRACT` skipped the tool pick-up when the tool was in its dock (`zr_tools.cfg`).** It compared the active extruder name, which stays the same after a tool is docked. Not yet tried on a printer without an ACE Pro.
- **A filament runout outside a print no longer starts the pause countdown** (`extruder0.cfg` to `extruder3.cfg`).
- **`TEST_W4` removed** (`offset_calibrate.cfg`), nothing used it.
- `_WM_UNLOAD_GO` is hidden (it was `WM_UNLOAD_GO`); the menu runs it.

**Update on a Pi that is already installed**

- **New step "Fixes inside WonderMaker's macro files" (`scripts/wm_macro_patches.py`).** An update never replaced `macros.cfg`, `change_macros.cfg`, `offset_calibrate.cfg` and `extruder0-3.cfg`, so fixes inside them only reached new installs. The update now makes each fix as a small text change: old lines found are replaced, a fix that is already in is left, and lines you changed yourself are left alone and listed. A copy of every changed file is kept. The list is `scripts/wm_macro_patches.json`, built by `tools/make_macro_patches.py`.
- The new `rpi-cfg` files are copied and included by the update. `rpi_virtual_pins.cfg` is included above `rpi_zoffset.cfg`, and the driver is copied first.
- Update the screen board too (its Update button, or `./installer.sh --update-boards`): it gets the First run calibration button and the Light buttons that go through Moonraker. Update the Fluidd panel to 1.8.0 for its chamber light button.

**Tests:** new checks for the macro patches, the chamber light (`moonraker.conf` section, both screen patches and their upgrade), the Z offset macros and the hot Z stage.


## 2.7.11

Safeguard for `saved_variables.cfg` against a power cut. Tested on the dev Pi.

- **One good copy of `saved_variables.cfg` is kept and put back when the file comes up empty.** Klipper and the ACE driver rewrite that file by wiping it first; a power cut in that moment left it empty, and Klipper then started with no tool offsets, calibration or ACE data (and stopped with "Unable to save variable"). New `scripts/wm_sv_guard.sh` (installed to `~/printer_data/scripts`): `backup` saves the live file as `saved_variables.cfg.wm-good` only when it is healthy (over 1000 bytes with `t0_position` and `box_modify_t0`); `restore` puts the good copy back when the live file is not healthy and keeps the bad one as `.wm-bad-<time>`. `klipper.service` runs `restore` before Klipper starts and `backup` after it stops; the new `wm-sv-guard.timer` runs `backup` every 10 minutes. Log: `~/printer_data/logs/wm_sv_guard.log`. Installed by install, update and repair (`step_svguard`), removed by `--uninstall`.

## 2.7.10

Cleanup from the 2026-11-14 code audit (both models). Nothing changes on a print; tested on the dev Pi.

- **`_raise_z` (`change_macros.cfg`): removed a branch that never ran.** It tested `printer.query_endstops.last_query.z`, a name that only WonderMaker's Klipper has, and would have called `SET_KINEMATIC_POSITION` (marking Z homed at an unknown position). The 2 mm raise during prints (first branch) is unchanged.
- **`TEST_ROUND` removed** (`change_macros.cfg`). It called `CALIBRATE_TOOL_OFFSETS`, which does not exist, and nothing used it.
- **Five dead duplicate macros removed from `offset_calibrate.cfg`:** `_OFFSET_RESET`, `_OFFSET_SET`, `_SAVE_TOOL_POSITION`, `CALIBRATE_TOOL_POSITION`, `SAVE_T_POSITON`. `change_macros.cfg` is included after it, so its copies were the ones that ran (the same order as on the factory screen board).
- **`_OFFSET_RESET` now prints "OFFSET_RESET" in the console**, like the removed copy did (`_OFFSET_SET` already printed its message).

## 2.7.9

- **`M191` now reads `BED_TEMP=` correctly, so the bed heats.** On an M command Klipper hands `BED_TEMP=65` to the macro as the text `=65`, which the macro read as 0 and skipped `M140`. The `=` is now removed first (`macros.cfg`, both models). Tested on the Pi: the print's start line `M191 S50 BED_TEMP=65` now sets the bed.
- **README: new section "Heating the chamber from OrcaSlicer"** with the start G-code line, what `M191` does, its variables and the 65 C limit.

## 2.7.8

- **`M191` heats the bed even when the slicer sends no `BED_TEMP=`.** Orca writes its own `M191 S<chamber>` line when the start G-code has no `M191`, and that line has no `BED_TEMP=`, so the bed assist did nothing. New variable `bed_assist_temp` (default 100 C, 0 = off) is used then. To use the first-layer bed temperature instead, put `M191 S[chamber_temperature] BED_TEMP=[bed_temperature_initial_layer_single]` above `START_PRINT` in Orca's Machine start G-code.

## 2.7.7

- **`M191` (wait for the chamber temperature) improved** in `macros.cfg` of both models. Orca's `M191 S[chamber_temperature] BED_TEMP=[bed_temperature_initial_layer_single]` now also starts the part fan (50 %) and the auxiliary fan (100 %) to circulate the air, warms the nozzle on the carriage to 150 C, and uses the bed to help heating when `BED_TEMP` is given; the fans and the nozzle are switched off again when the chamber is at its target. A target above 65 C is refused (the same limit as `ZR_CHAMBER`). The speeds, the preheat temperature and the limit are variables at the top of the macro (0 = off). `M141` is unchanged.

## 2.7.6

- **More filament materials** in the ZR Tools list (`zr_logic.py`, shared with the Fluidd panel through `tmt1.ini`): PLA+, PLA-CF, PETG-CF, PA, PA-CF, PC, ABS-CF, PA-GF, PC-ABS, PP and BVOH, added at the end so no saved index moves. The factory touchscreen may not know the new ones.

## 2.7.5

- **`ZR_PURGE` lowers the bed first.** `z_rise` now runs at the start of `ZR_PURGE` (`zr_tools.cfg`). Before, the move to the purge position (X-13 Y80) happened with no drop when X and Y were already homed, because the drop only ran inside the homing.

## 2.7.4

- **The Z drop before X/Y moves works on upstream Klipper.** The factory `z_rise` checked `printer.query_endstops.last_query.z`, a name only WonderMaker's own Klipper uses (it shortens `stepper_z` to `z`). On upstream Klipper the endstop is `stepper_z`, so `z_rise` never did anything and the bed was not lowered before homing or tool changes. `printer.cfg` (all variants) now has a fixed `z_rise` (with a helper `_z_rise_run`): it lowers the bed 5 mm when Z is below 5 mm and the Z endstop is not triggered, never while a print runs or is paused, and in the not-homed case it marks only Z as homed for that one move and clears it again.
- **`z_rise` runs first in the macros that move X or Y by themselves:** `_UNLOCK_TOOL`, `_LOCK_TOOL` (every tool swap and park), `WIPE_NOZZLE`, `WIPE_NOZZLE_SIMPLE`, `EXTRUDE_FILAMENT`, `RETRACT_FILAMENT` and `filament_insert_gcode`. Homing already calls it through `homing_override`. Both models and the four printer variants. `--cfg-merge` brings the change to a Pi that is already installed.

## 2.7.3

- **`SET_GCODE_OFFSET` wrapper in `rpi_pi.cfg`** (moved from the ACE panel's `rpi_ace.cfg`). While Z is not homed it sets the offsets without the move (`MOVE=1` becomes `MOVE=0`), so WonderMaker's tool change no longer stops with "Must home axis first" on upstream Klipper. With Z homed it passes everything through unchanged. The built-in command is kept as `_WM_SET_GCODE_OFFSET`.

## 2.7.2

- **Tool head LEDs use the factory macros.** `WM_TOOL_LEDS` (`rpi_tool_leds.cfg`) calls `_RGB_CURRENT` (green, tool on the carriage with filament), `_RGB_LOAD` (blue, filament in another tool head) and `_RGB_UNLOAD` (red, no filament), the same colours as the factory screen. It still checks every 2 s but only calls a macro when a tool's state changes (kept in `_WM_LED_STATE`), so the automatic filament load is not blocked.

## 2.7.1

- **Tool head LEDs no longer stop the automatic filament load.** `WM_TOOL_LEDS` (`rpi_tool_leds.cfg`, runs every 2 s) now sends the LED colour with `SYNC=0`. Before, each colour update woke the toolhead and put Klipper's idle timeout into "Printing", and upstream Klipper ignores a filament-inserted event in that state, so WonderMaker's own load (heat, push, wipe, park) never started when you pushed filament in or after an ACE load.

## 2.7.0

- **Update everything from one place.** Fluidd's Update button for the **Fluidd panel (ACE Pro project)** now applies the update on the Pi, like the installer's own Update button: backup, install, Klipper restart (`wm-panel-update.path` watches the panel folder, `scripts/pi_update.sh --panel` applies it; refused during a print; log `~/wm-pi-update.log`). Before, it only downloaded the files.
- **Screen boards updated from the Pi.** `./installer.sh --board add t13dp@<board-ip>` asks for the board's password once and sets up an ssh key; `--board list|remove` manage the list. `./installer.sh --update-boards` runs each board's own Update (the same root script the Update button on its screen runs), and the Pi's Update now does it after the installer update. Only boards you add are ever touched.
- **`./installer.sh --update-all`** downloads and applies the installer, the Fluidd panel and then the boards. `--check-updates` now also lists the panel and the boards (installed and latest).
- **Doctor** checks all three against GitHub and offers "update everything now" for what is behind (it skips quietly when the Pi has no internet).
- **Update Pi button on the screen:** lists what is new (installer, Fluidd panel) and has two choices, "Not now" and "Update now".

## 2.6.0

- **The config files this installer puts on the Pi are now called rpi_ instead of wm_.** `rpi_calibration.cfg`, `rpi_nozzle.cfg`, `rpi_pi.cfg`, `rpi_print_end.cfg`, `rpi_tool_leds.cfg`, `rpi_fan_guard.cfg`, `rpi_chamber_light.json`, `rpi_mcu_temps.cfg`, `rpi_mcu.cfg` (was `wm_rpi_mcu.cfg`), and the ACE Pro files `rpi_ace_driver.cfg`, `rpi_ace.cfg`, `rpi_endless.cfg`, `rpi_stats.cfg`, `rpi-ultra-install.conf` (ACE panel project 1.6.0). Macro names (`WM_BED_LEVELING`, `_WM_NOZZLE_TYPE`, `ACE_WM_ASSIST` ...), variable names and the helper script `wm_nozzle.py` keep their names.
- **`./installer.sh --update` renames an existing Pi once.** Copies of the old files and of every config file it edits go to `~/wm-backups/rename-<time>/`, the files are renamed, the `[include ...]` lines in `printer.cfg` (and in other config files) are changed, and the uninstall list is updated. Your own edits in these files are kept. If an old and a new file both exist, the new one is kept. Doctor tells you when the old names are still there. Klipper reads the new names at its next restart (the update restarts it).
- **Chamber light:** the screen board service now uploads `rpi_chamber_light.json`, and the Fluidd panel (ACE project 1.6.0) reads it. Update the Pi, Fluidd panel and screen board together; until the board is updated the Chamber light button stays hidden.

## 2.5.3

- **RESUME now says "Print resumed" in the console** and, when an ACE Pro is present, hands feed assist back to the automatic watcher after the print restarts (the manual choice is set to "no choice"). This was already on the dev Pi and is now in both factory `macros.cfg` files (Ultra and Ultra-S).

## 2.5.2

- **Feed assist button moved next to Purge** on the toolhead Filament page (ACE Pro only). The bottom row is now Purge, Feed assist, Cool, all the same size. The button is purple with a green "ON" badge when feed assist is on, and dark grey with a red "OFF" badge when it is off, so you can see the state at a glance.

## 2.5.1

- **New "Update Pi" button on the screen** (More page, also on the Pi's own KlipperScreen). It does what Fluidd's Update button does: asks Moonraker whether GitHub has a newer installer, shows the installed and latest version, asks to confirm, then downloads it; `wm-pi-update.service` applies it (backup, configs, add-ons, restart of Klipper and Moonraker, log `~/wm-pi-update.log`). It is refused during a print, and it explains when the installer folder on the Pi has local changes. The screen board's old "Update" button is now named "Update screen".

## 2.5.0

- **Console messages for the important steps.** Wipe nozzle (which tool goes to the wipe area, and when it is done), resume ("Resuming the print", "Print resumed"), tool change ("Changing tool: T? to T?"), parking a tool in its dock, and load, unload, extrude and retract filament now print a line in the console.
- **RESUME primes the nozzle.** Before the wipe, the tool goes to the wipe spot and purges 10 mm at 300 mm/min (ACE feed assist is on for that tool when an ACE is connected). There is no retract after it yet; it will be tuned after real resume tests.
- **Tool changes keep the slicer's speed.** T0-T3 give the print its feedrate back, so moves after a tool change no longer crawl at the dock or wipe speed.
- **Faster wipe, 200 mm/s** (variable `wipe_speed` in WIPE_NOZZLE, was 50 mm/s). The wipe saves and restores the G-code state.
- **Cooldown waits do not reheat.** The cooldown at the end of NOZZLE_PREPARE and POP waits only until the nozzle is below 102.5 C (104.5 C in POP) instead of heating back up after an undershoot, and it uses the physical heater of the slot.
- **7 mm clearance for idle moves.** New macro `_WM_CAL_CLEARANCE` raises the head to at least 7 mm above the bed before idle calibration, idle wipes and idle tool changes. It is skipped during a print or pause, and when X, Y and Z are not homed.
- **Startup purge on the left edge** (X0, Y100 to Y150, 20 mm) instead of the front edge, which could reach the front panel.
- **Maximum acceleration is 5000 mm/s2** (was 20000) in the factory printer.cfg.
- Ideas from the Wondermaker+ project (anselor) were checked against this setup; only the items above were taken.

## 2.4.0

- **Timelapse really works.** The installer now adds the `[timelapse]` section to `moonraker.conf` (before, Moonraker never loaded the timelapse part, so every layer printed "Timelapse: disabled, take frame ignored" and no video was made). The question now reads "Install and activate timelapse".
- **The console shows why the printer paused or stopped.** The four filament path sensors now print "Filament runout on path N (tool N). The print is paused." (before, Klipper paused without a word). PAUSE, CANCEL_PRINT and PRINT_END print one line each.
- **The Fluidd console keeps 5000 lines** (`[data_store] gcode_store_size`, was 1000, about an hour of a print) so messages are not pushed out by temperature lines. A value you set yourself is kept.
- **Extruder `max_error` is 120** (Klipper's default) in the factory extruder files. The tool head LEDs follow the number of tool heads, and the dock sensor check stays on while a nozzle is unlocked in the Change nozzles macro.
- **KlipperScreen: Feed assist on/off button** on each tool's Filament page when an ACE is connected. It works during a print and a pause.

## 2.3.1

- **Fluidd install is safer.** The new web page is unpacked next to the old one and checked; it replaces the old one only when complete. A damaged download leaves the old Fluidd untouched and says so. Only one copy of the old Fluidd is kept.
- **A failed Fluidd install is no longer recorded as done**, so the next `--update` tries again.
- **`--update` now shows the warnings** it collected (they were hidden before).

## 2.3.0

- **New macro `WM_SCREWS_CAL`: bed screws.** It homes, heats the bed to 55 C and a nozzle to 140 C (like the bed leveling; T0 is picked up if another tool is on the carriage), wipes the nozzle and runs Klipper's `SCREWS_TILT_CALCULATE` on the four screws of `[screws_tilt_adjust]`, then turns the heaters off. The console shows how far to turn each screw (00:15 = a quarter turn); run it again until every screw says 00:00. It asks first in a Start / Cancel window, refuses during a print or with heaters on, prints "step 1 of 4" to "step 4 of 4", saves nothing and is listed in `WM_CAL_HELP`. Fluidd puts it in the Raspberry Pi category (blue) with the other `WM_*` macros.

## 2.2.1

- **The Klipper, Moonraker and Fluidd versions note is removed.** Fluidd never shows the `info_tags` of an update entry, so the note could not be seen. The installer's entry in Fluidd keeps its plain description, which now says that the Update button applies the update (the `wm-pi-update` watcher of 2.2.0 stays).

## 2.2.0

- **Fluidd's Update button applies the installer update.** Moonraker only runs `git pull` on the installer folder. A small systemd watcher (`wm-pi-update.path`, started by the install and by `--update`) notices the new commit and runs `./installer.sh --update --yes` for you (`scripts/pi_update.sh`), outside Moonraker so its restart does not stop it. It does nothing when the installed version already is the new one, when a print is running or paused (Moonraker also refuses to update during a print), or when your user has no passwordless sudo (then run `./installer.sh --update` in SSH). Log: `~/wm-pi-update.log`. The units are removed by the uninstall.

## 2.1.1

- **Step messages in the single-stage calibration macros.** `WM_BED_LEVELING`, `WM_VIBRATION_COMP` and `WM_BED_PID` now say which step they are on ("step 1 of 3: homing", "step 2 of 3: probing 49 points ...", "step 3 of 3: saving"), so a long wait is no longer silent.

## 2.1.0

- **Webcams (crowsnest) are set up for you.** The install asks how many cameras (1 to 4), the picture size (480p, 720p, 1080p or `WIDTHxHEIGHT`) and `max_fps`; or give `--cameras N --cam-resolution ... --cam-fps N`. The camera ports are found automatically (USB by-id names, ribbon cameras through libcamera). Pi 4 / CM4 use camera-streamer, the other models ustreamer (a ribbon camera: camera-streamer, or spyglass on a Pi 5), editable per camera in `crowsnest.conf`.
- **`crowsnest.conf` is rewritten for crowsnest v5** (the old template had v4 options that v5 ignores) and starts with an explanation of every option and a link to the crowsnest manual. An existing `crowsnest.conf` is never overwritten: the new explained copy is saved as `crowsnest.conf.new`.
- **Fluidd lists the cameras** as Camera, Camera 2, Camera 3 (and 4): the `[webcam ...]` sections are added to `moonraker.conf`, above anything else, and ones you made yourself are left alone.
- **`./installer.sh --webcam-setup`** repeats the camera questions later (copy of the old file kept, service restarted).

## 2.0.12

- **Update: the screen's version is the version of the screen's files, not of the installer folder.** After a `git pull` the installer folder is already new, so `--update` compared GitHub with the folder, said "Already up to date" and then stamped the version marks as new while the panel files were still the old ones. Now `Installed` comes from `zr_version.txt` next to the panels (then `~/wm-screen-backup/version`), and when the numbers match but the panel files differ from the newest ones, the update refreshes them anyway. `--post-update` no longer stamps the version marks unless the panel files really are that version's.

## 2.0.11

- **Update never goes back to an older version.** Right after a new version is published, GitHub's raw file cache can still serve the previous small screen bundle for about 5 minutes, while the version file already says the new number. The menu then offered "Update now" with "Newest: 2.0.9" while 2.0.10 was installed, which would have been a downgrade. `--update` now stops with "the download is OLDER than the one installed" and changes nothing, and every GitHub read of the updater and of the screen's Update button carries a cache buster so it fetches the current copy.

## 2.0.10

- **`--update` on an up-to-date board now repairs what is missing.** A board that already had the newest files could still lack the Update and Factory mode permissions, the passwordless sudo rule or the version marks (an update started by an older script never added them), and `--update` only said "Already up to date" and asked for the password again later. Now it runs `--post-update` in that case. If you decline the sudo rule once, an up-to-date `--update` does not ask again (`--post-update` does).

## 2.0.9

- **Update button: it showed "new version" when the screen already had the latest.** The screen read its version from a file that only a 2.0.8 install wrote, so an update run by an older script left it "unknown" and every check offered an update. Now every install and update writes the version next to the panels (`zr_version.txt`) and to `~/wm-screen-backup/version`, and the screen reads its own panel version first. The dialog shows **Installed** and **Latest** in every case (up to date, new version, GitHub unreachable).
- **Update button: it did nothing when the sudoers rule was missing**, and said nothing. It now reports why it could not start, with the command to fix it. An update started by an older script used to leave the old sudoers line, so the new button could not run; an update now runs the new script's `--post-update` at its end, which refreshes the root copy of the script, the sudoers lines and the version marks.
- **New `--post-update`**: (re)applies the permissions the Update and Factory mode buttons need. Run it once over SSH on a board whose Update button says the permission is missing.

## 2.0.8

- **Screen board install: the board user gets sudo without a password.** The install asks once (default yes, `--yes` accepts) and writes `/etc/sudoers.d/wm-user-nopasswd` (checked with `visudo`). After that the install, the Update button and later updates never stop at a password prompt. Anyone who can log in as that user then has full control of the board, so Factory mode and `--factory-restore` remove the rule again. `--no-sudo-rule` skips it.
- **KlipperScreen: Update button** (ZR Tools > More > Update, screen board only). It reads the newest version from GitHub (one small file), says "Up to date" or offers the new version, then updates the installer folder and the screen files from the small screen bundle and restarts KlipperScreen and Klipper. It refuses during a print. It runs through the root copy of the script and one extra sudoers line (`--update --yes --detach`), as a separate systemd unit with a log in `~/wm-screen-backup/update.log`, and gives the files back to the board user. The screen remembers its version in `~/wm-screen-backup/version` and the installer folder in `~/wm-screen-backup/installer_dir`, so the button works even when the script is run as a lone copy. **A board installed before 2.0.8 needs one `bash scripts/screen_board.sh --update` over SSH first**, which adds the sudoers line and the button.
- **KlipperScreen: the Light button is always on the print screen** (while printing and paused). It used to be added only when the root light helper existed, so a missing helper hid it without a word. Now tapping it says "The chamber light helper is not installed." when the helper is missing. A print screen patched by an older version is corrected on the next update.

## 2.0.7

- **Screen board: small download.** The board needs only about 90 KB (`screen_board_bundle/wm-screen-board.tar.gz`), not the whole 500 MB repository. The README has a one-line command for it, and `--update` on the board uses it too (it falls back to the full download if the small file is not available). `scripts/make_screen_bundle.sh` rebuilds it and the test suite checks that it is current.
- **Screen board: Factory mode button fixed.** The copy of `screen_board.sh` in `/usr/local/sbin/wm-factory-restore` (used by the on-screen button, the rescue window and the USB flag) stopped at once with "lib_free_space.sh is missing". The helper is now installed next to every copy, and a missing helper no longer blocks a restore. A board installed before this keeps the old copy until `--update` or a reinstall.
- **KlipperScreen: Unlock gripper has its own icon**, drawn like the Lock gripper icon in the colour of each theme (`zr_tools/make_unlock_icon.py`). KlipperScreen ships no unlock icon in any theme.

## 2.0.6

- **Full Calibration starts with the Extruder Setup** (stage 1 of 6). It picks up T0 to T3 and checks that each tool head has the CAN id of its dock. If every tool came out of its own dock it goes straight on with the other five stages; if the ids must change it asks, restarts the firmware, and you start the Full Calibration again. The window explains this and the hang-the-extruders instruction.
- **Hidden helper macros.** `_WM_CAL_STOP`, `_WM_NOZZLE_TYPE` and `_WM_NOZZLE_CHANGE_END` start with `_` now, so Fluidd's macro list no longer shows them; the windows still have their buttons (Stop heaters, Nozzle Type, Done). `WM_NOZZLE_CHANGE` no longer offers the Extruder Setup, and its windows now say that Done leads to the Nozzle Type window.
- **`WM_ZOFFSET_UP` and `WM_ZOFFSET_DOWN` are removed.** Nothing used them (no macro, no ZR Tools button).
- **`WM_CAL_HELP` lists the current macros**, including the Full Calibration stages, the Extruder Setup and the hidden helpers.

## 2.0.5

- **README: using OrcaSlicer.** A new section 4.2 says to use OrcaSlicer and to write the Machine G-code fields without a `;` in front (`START_PRINT ...`, `PRINT_END`, `TIMELAPSE_TAKE_FRAME`, `PAUSE`), with the exact lines and three screenshots, and a step in the quick start. A line that starts with `;` is a comment, so Klipper would skip it.
- **README: CAN ids of the other boards** (section 4.1): the hub, extruder board, T0 to T3 and the load cell start with placeholder ids; power-cycle the printer, then `./installer.sh --can-ids` (or `--can-ids set T0 <id>`), and FIRMWARE_RESTART if the main board kept the shutdown state.
- **First start no longer says "All checks passed" while boards still have placeholder CAN ids.** It fails that check with the commands to fix it, and the "not on the bus" hint now also mentions boards that still hold an id from an earlier Klipper session.
- **The Fluidd macro categories are only reported as set up when Moonraker's database holds them.** Fluidd creates its settings the first time it is opened, so a fresh install can have nothing to store them in yet; the installer then tells you to open Fluidd once and run `--fluidd-categories`.
- **The host MCU is built from the bundled Klipper (v0.13.0-827), not the older v0.12.0 download.** `mcu rpi` now reports the same version as the host, so Klipper no longer sees a version mismatch, and Moonraker shows the Klipper version instead of `?` (the bundle now carries `klippy/.version`). `--update` rebuilds a host MCU that was made from another version, and copies the version file to a Pi that lacks it.

## 2.0.4

- **The services are started last.** Before, Klipper was enabled and started and only then the board temperature sensors and the host MCU were added (two more Klipper restarts, and both were taken out again when Klipper was not ready yet). Now an install adds them first and starts the services at the very end, once. `./installer.sh --pi-sensors` on its own still needs a running Klipper.
- **The Fluidd macro categories are set up after Moonraker starts.** They could not be set at the ACE Pro step ("Moonraker did not answer"); the installer repeats them once Moonraker runs.
- **First start asks the CAN bus up to 3 times.** The first query right after `can0` came up could be empty and the check said "nothing answers on the CAN bus" although the main board was there.

## 2.0.3

- **Fix: the 5 compiled WonderMaker modules were missing from GitHub.** The bundled Klipper has its own `.gitignore` with `*.so`, so git left `cs1237`, `hx711`, `heater_air_core`, `heater_feng` and `xy_offset_calibrator_core` out of the commits. A fresh install stopped with "Checksum of the factory files does not match". They are now in the repository (checked against `modules.sha256`), and a test fails if a file listed in the checksum files is not tracked by git.

## 2.0.2

- **`--update` now refreshes the Pi-side WonderMaker modules** (`wm_*.py` in `~/klipper/klippy/extras`, for example the 2.0.1 warning fix in `wm_mcu_tweaks`). Before, a Pi installed with an earlier version kept its old copies, because the update never copies the bundled Klipper again. Each file is checked against the repository's checksum list; only changed files are copied; other files in `extras` are never touched. Klipper is restarted at the end of the update, which loads them.

## 2.0.1

- **No more "MCU has deprecated code" warnings in Fluidd.** WonderMaker's MCU firmware is older than the bundled Klipper and lacks two optional features (`get_canbus_status`, `STEPPER_STEP_BOTH_EDGE`), so Klipper filed one warning per board. `wm_mcu_tweaks` now skips those two (option `hide_mcu_deprecated`, default on; set it to `False` under `[wm_mcu_tweaks]` to see them again). Every other Klipper warning still shows. Needs a Klipper service restart to load (a plain RESTART does not reload Python files).
- Tested on the dev Pi: 0 warnings after the restart, Klipper ready. Not yet tested with a fresh install.

## 2.0.0

First release of **wm_ultra_vanilla_klipper**. It starts from the wm-ultra-rpi installer (same options, same questions, same steps, same KlipperScreen on the Pi and on the screen board) and replaces WonderMaker's modified Klipper and Moonraker with the upstream ones.

- **Upstream Klipper and Moonraker, pinned and bundled.** `factory/<model>/klipper` is Klipper v0.13.0-827-g29d4ec2d6 (Klipper3d) and `factory/<model>/moonraker` is Moonraker v0.11.0-4-gb559b9a (Arksine), both as source copies with `lib/`. The installer deploys them like before (checksums first). Updates come from this repository.
- **WonderMaker's modules added to upstream Klipper**, as files in `klippy/extras/`: the 5 compiled modules (`cs1237`, `hx711`, `heater_air_core`, `heater_feng`, `xy_offset_calibrator_core`, unchanged, same checksums) and the Python modules the printer needs (`heater_air`, `probe_air`, `tools_calibrate`, `xy_offset_calibrator`, `echelon_stepper`, `custom_hall`, `lis2dw`, `stall_sensor`, ...).
- **Pi-side modules for upstream Klipper:** `wm_adaptive_mesh` (adaptive bed mesh without `SAVE_CONFIG_NO_RESTART`, so Fluidd no longer asks to save and restart after START_PRINT), `wm_mcu_tweaks` (probe "triggered prior to movement" fix), `wm_pin_pulse`, `wm_stepper_diag`, `wm_gcode_compat`, `wm_ready_compat`.
- **Printer settings from a running vanilla Pi.** The macros, `printer.cfg`, `moonraker.conf`, `tmt1.ini`, `wm_chamber_light.json` and `wm_fan_guard.cfg` come from the Pi that runs this setup. `wm_fan_guard.cfg` (pauses the print when a fan that is on reports 0 RPM for 30 seconds) only watches the part fan on an Ultra, so an Ultra (with `[include zru-s.cfg]` commented out) is not affected by the Ultra-S fans.
- **Clean start.** No bed mesh, PID results, input shaper, probe offset or tool offsets are shipped. `printer.cfg` has `z_offset:0` and the hotend and bed PID values in its body, and an empty `SAVE_CONFIG` block. `saved_variables.cfg` has tool offsets 0.
- **CAN ids:** main board, hub and extruder board have placeholders (`000000000000`, `000000000001`, `000000000002`); T0 to T3 and the load cell are empty and filled by the installer, as before. Set the real ones with `./installer.sh --first-start` or `./installer.sh --can-ids`.
- **Python:** Klipper and Moonraker run in the system Python 3.11. `config/*-requirements.txt` are the exact package lists of the tested Pi.
- **Existing WonderMaker installs are refused with a clear message** (a Pi installed with wm-ultra-rpi, or one with WonderMaker's own Klipper). Use a fresh SD card.
- **Fluidd** still comes from the `wm-ultra-fluidd-acepro-panel` repository. **ACE Pro** is not installed automatically (asked, default no, add it later with `--update --acepro on`).
- **Left out of the installer for now:** the Moonraker `metadata.py` and Klipper `configfile.py` patches for WonderMaker's forks, and the `System_x.y.z` file (`~/iso_version.txt`). `tools/wm-release`, `--modules` and `--from-stage` stay in the repository but the installer does not advertise them.
- **MCU firmware** is WonderMaker's, unchanged (the installer never flashes anything). Upstream Klipper prints "deprecated code" warnings for it. They are harmless.
- Version numbers start again at 2.0.0 (wm-ultra-rpi stays at 1.23.x).
