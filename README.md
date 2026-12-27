<div align="center">

# WonderMaker ZR Ultra / Ultra-S: Raspberry Pi with vanilla Klipper

**Replace the screen/host board with a Raspberry Pi running upstream (vanilla) Klipper and Moonraker, WonderMaker's modules and Fluidd.**

**Related projects:** the Fluidd Toolheads card and the ACE Pro driver are part of this repository since 2.48.0 (folder `panel/`, formerly [wm-ultra-fluidd-acepro-panel](https://github.com/ducati1198/wm-ultra-fluidd-acepro-panel), which stays online but is no longer used by this installer) · the [OrcaSlicer plugin](https://github.com/ducati1198/wm-orca-slicer-plugin) (its own repository) · [acepro-any-klipper](https://github.com/ducati1198/acepro-any-klipper) (ACE Pro on any Klipper printer)

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE) ![Status: running on a ZR Ultra-S](https://img.shields.io/badge/status-running%20on%20a%20ZR%20Ultra--S-green)

</div>

> **The ACE Pro is not an MMU.** The WonderMaker has four toolheads that do the switching, so the ACE Pro here is used **only to load and unload the filament and to dry it**.

> **Status:** the settings and modules in this repository come from a WonderMaker ZR Ultra-S that runs this setup. **The installer has been run on a fresh Debian 12 (Bookworm) SD card on a ZR Ultra-S**: the install finishes, Klipper reaches *ready* with all boards connected and no warnings, and the ACE Pro driver connects. Use at your own risk, see the [full disclaimer](#disclaimer-use-at-your-own-risk).

## Contents

- [Quick start](#quick-start) · [Everyday cheat sheet](#everyday-cheat-sheet) · [Calibration checklist](#calibration-checklist-what-to-run-in-which-order) · [How it works](#how-it-works) · [If something goes wrong](#if-something-goes-wrong)

Details:

1. [Disclaimer](#disclaimer-use-at-your-own-risk) · [What you get](#what-you-get)
2. [Hardware](#2-hardware)
3. [Install](#3-install) (including [the installer menu](#the-installer-menu) and the [command table](#34-command-table))
4. [When the main board is connected](#4-when-the-main-board-is-connected) (including the [CAN ids of the other boards](#41-can-ids-of-the-other-boards), the [Z offset and first layer calibration](#43-z-offset-and-first-layer-calibration), the [slicer setup: OrcaSlicer and the Machine G-code](#42-slicer-use-orcaslicer-and-set-the-machine-g-code), the [load queue of the docked tools](#45-filament-sensors-of-the-docked-tools-and-the-load-queue), the [speed test](#46-speed-test-auto-speed-with-a-save-window) and [faster homing, idle timeout](#47-faster-homing-and-tool-changes-idle-timeout))
5. [Fluidd (web panel and ZR Tools)](#5-fluidd-web-panel-and-zr-tools) (including the [OrcaSlicer plugin](#install-the-orcaslicer-plugin-optional-works-without-an-ace-pro))
6. [The touchscreen: ZR Tools on KlipperScreen](#6-the-touchscreen-zr-tools-on-klipperscreen)
7. [Set up the WonderMaker screen board (the touchscreen)](#7-set-up-the-wondermaker-screen-board-the-touchscreen)
8. [Go back / uninstall](#8-go-back--uninstall)
9. [Troubleshooting](#9-troubleshooting)
10. [Repository layout](#10-repository-layout)
11. [Credits and license](#11-credits-and-license)

More, in groups (these sections come after section 11 in the file):

- **Keeping it up to date:** [One update at a time](#one-update-at-a-time-2350) (a hand-run update and Fluidd's never run together) · [How an update treats your files](#how-an-update-treats-your-files-2340) (3-way merge, your own macros, automatic return, one release number, a board in test, install in one command) · [Update from Fluidd](#update-from-fluidd) · [Backup before every update](#backup-before-every-update) · [Status page and Network and system](#status-page-and-network-and-system)
- **Optional add-ons:** [Anycubic ACE Pro](#anycubic-ace-pro-optional-add-on) · [Spoolman](#spoolman-optional-add-on) · [Klippain Shake&Tune](#klippain-shaketune-add-on-on-by-default) · [Remote access: Obico, OctoApp, OctoEverywhere](#remote-access-add-ons-obico-octoapp-octoeverywhere-optional) · [OrcaSlicer plugin](#install-the-orcaslicer-plugin-optional-works-without-an-ace-pro) (own repository)
- **Cameras, timelapse, shell command:** [Webcams (crowsnest)](#webcams-crowsnest) · [Support file button](#support-file-button-wm_support_bundle) · [Timelapse settings window](#timelapse-settings-window-wm_timelapse) (`WM_TIMELAPSE`) · [Klipper gcode shell command](#klipper-gcode-shell-command-installed-automatically)
- **Tools and documents:** [Tools: new WonderMaker releases](#tools-new-wondermaker-releases-toolswm-release) (`tools/wm-release`) · [The menu](#the-menu) · Documents of the Pi: [MACROS](docs/MACROS.md) · [FLUIDD](docs/FLUIDD.md) · [MOONRAKER](docs/MOONRAKER.md) · [DIFFERENCES](docs/DIFFERENCES.md) · [What changed in each version](CHANGELOG.md)

## Quick start

The idea: a Raspberry Pi takes over the job of the WonderMaker screen/host board (it runs Klipper, Moonraker and the web page). Unlike the wm-ultra-rpi project, which runs WonderMaker's modified Klipper and Moonraker, this one runs the **upstream Klipper and Moonraker**, pinned to the tested versions and kept in this repository, with WonderMaker's modules added. Everything is in this repository; after the install the Pi does not need anything else.

1. **Hardware first, printer off.** Connect the USB cable from the Pi's USB-A port to the red 4-pin connector of the main board. Only DM, DP and G are connected, never the red 24 V wire ([wiring](docs/WIRING.md), [2.1](#21-what-you-need)). If you use the touchscreen, the screen board needs its own 24 V ([section 7](#7-set-up-the-wondermaker-screen-board-the-touchscreen)). *You should see:* the cable plugged in at both ends and nothing else changed.
2. **Write the SD card** with Raspberry Pi Imager: *Raspberry Pi OS (Legacy, 64-bit) Lite* (Debian 12 Bookworm), username **`t13dp`**, SSH on, your Wi-Fi or a cable. Put it in the Pi, then power the printer and the Pi. Details in [2.1](#21-what-you-need).
3. **Log in as `t13dp` and run the installer.** The main board is already connected, so the installer can check it and start Klipper at the end. It opens a menu: choose **1) Install or reinstall** (or run `./installer.sh --install` to skip the menu). It asks which printer you have and a few plain questions (add-ons, screen, webcam):

   ```bash
   sudo apt-get update && sudo apt-get install -y git
   git clone https://github.com/ducati1198/WM_Ultra_Vanilla_Klipper.git wm_ultra_vanilla_klipper && cd wm_ultra_vanilla_klipper
   chmod +x installer.sh && ./installer.sh
   ```

   The menu (press **2** for Update to see its second page):

   ![Installer menu](docs/img/menu-pi-main.png)
   ![Update page](docs/img/menu-pi-update.png)

   *You should see:* a list of steps with a green tick each, then a self-test, then "next steps". It builds software, so let it finish. If the main board was not connected during the install, the install still finishes; connect it later and run `./installer.sh --first-start`, which checks the connection first and only then starts Klipper.
4. **Open `http://<pi address>/` in a browser.** *You should see Fluidd with the Toolheads card.* If Fluidd shows `ZRU-B001: Screen–Mainboard communication error`, the main board is not connected or powered yet (step 1).

   ![Fluidd Toolheads card](docs/img/fluidd-toolheads-card.png)
5. **Set up the slicer:** use **OrcaSlicer** and write the Machine G-code lines of your printer profile **without a `;` in front** (`START_PRINT ...`, `PRINT_END`, `TIMELAPSE_TAKE_FRAME`, `PAUSE`). A line that starts with `;` is a comment, so Klipper would skip it and the print would start without heating, homing and the bed mesh. The exact lines, with pictures, are in [4.2](#42-slicer-use-orcaslicer-and-set-the-machine-g-code).

The touchscreen is part of the install (the install asks for the screen board, [section 7](#7-set-up-the-wondermaker-screen-board-the-touchscreen)). Optional later: [add the ACE Pro panel and the OrcaSlicer plugin](#5-fluidd-web-panel-and-zr-tools).

## Everyday cheat sheet

Run these in `~/wm_ultra_vanilla_klipper` on the Pi.

| I want to... | Run | What happens to my data |
|---|---|---|
| **Check** that everything is fine | `./installer.sh --doctor` | Nothing changes unless you accept a fix |
| **Fix everything** at once | `./installer.sh --doctor --fix-all` | Asks once, then applies every safe fix |
| Do any of this from a **menu** | `./installer.sh` (opens the menu, also on an empty Pi) or `./installer.sh --menu` | Same as the options below; nothing changes until you pick something and confirm |
| See what is new first (installer, Fluidd panel, screen boards) | `./installer.sh --check-updates` | Nothing is changed |
| **Update everything** (installer, Fluidd panel, the screen boards you added) | `./installer.sh --update-all` | Backup first; refused during a print; see [Updating everything](#updating-everything) |
| **Update** to the latest version | `./installer.sh --get-latest && ./installer.sh --update` (works with or without git) | Kept: `printer_data`, calibration, settings |
| Take a **new WonderMaker System release** (from their website, no screen board) | `python3 tools/wm-release/wm_release.py` then **1** → `web` | Plan first; your changes kept; backup before you type `APPLY`. See [Tools](#tools-new-wondermaker-releases-toolswm-release) |
| **Repair** a broken service, nginx or can0 rule | `./installer.sh --repair` | Kept |
| **Back up** my settings | `./installer.sh --backup` | Saved to `~/ultra-backup/settings/` as a private `.tgz`. Copy it off the Pi. |
| **Restore** a backup | `./installer.sh --restore FILE` | A safety copy is made first |
| **Roll back** the last update | `./installer.sh --rollback` | Restores the newest backup an update saved before it started (safety copy first) |
| `./installer.sh --check-config` | loads `~/printer_data/config` with Klipper batch mode (no printer, nothing restarted) and reports the first config error; exit 0 when it loads, 1 on a config error, 2 when the check could not run. An update does this before it restarts Klipper |
| `./installer.sh --update --no-auto-rollback` | an update that does NOT put your settings back by itself when Klipper does not come back after the restart |
| `./installer.sh --board test-on\|test-off\|test-status user@address` | marks a screen board IN TEST (updates leave it alone), clears the mark, or shows it. On the board: `bash scripts/screen_board.sh --in-test on\|off\|status` |
| **Undo** the last install | `./installer.sh --undo` | Folders the installer moved aside come back (`~/wm-rpi-backup/`) |
| **Uninstall** | `./installer.sh --uninstall` | Removes the services, nginx files and can0 rule it added. Your folders in `~` stay. |
| **Preview** any of the above | add `--dry-run` | Nothing changes |
| See the **log** of the last run | `./installer.sh --show-log` | Prints where the log is (`~/wm-install-logs/`) and its last 40 lines |
| **Ask for help** | `./installer.sh --support-bundle` | One `.tgz` with passwords, tokens, Wi-Fi and private IPs removed |

The full command list is in [3.4](#34-command-table). The installer flashes a board only when you answer yes: the one firmware it can flash is the **load cell board's firmware** (V3, [4.1b](#41b-load-cell-board-firmware)); it writes to the original screen board only when you set the touchscreen up ([section 7](#7-set-up-the-wondermaker-screen-board-the-touchscreen)).

## How it works

![How it works](docs/img/how-it-works.svg)

1. The **main board stays in the printer**. It carries the USB-CAN bridge, and the toolheads and filament hub stay on its CAN bus.
2. The **Pi takes over from the screen/host board**: it runs upstream Klipper and Moonraker with WonderMaker's modules, so the printer behaves as before.
3. **Fluidd** (the web page, Fluidd 1.39.0 with the WonderMaker Toolheads card since 2.50.11) is served by nginx on the Pi. Open it from a phone or computer on your network.
4. The installer **sets up Klipper, Moonraker and the printer settings from the files in this repository** (no old board needed). After that the Pi does not need the repository, except to update.
5. The **touchscreen** (KlipperScreen with the ZR Tools pages, on the original WonderMaker screen board; the installer sets it up) shows the same ZR Tools pages as the original touchscreen.

## Vanilla Klipper: what is different

- **Klipper and Moonraker are the upstream ones**, not WonderMaker's modified copies, and they are pinned in this repository (Klipper v0.13.0-827-g29d4ec2d6, Moonraker v0.11.0-4-gb559b9a). Upstream is what WonderMaker's code was forked from, so the printer's own modules are added to it (the 5 compiled ones, unchanged, and the Python ones).
- **A clean start.** The files in this repository carry no bed mesh, PID results, input shaper, probe offset or tool offsets: a new install calibrates itself (`WM_BED_LEVELING`, `WM_FIRST_RUN_CAL`, the Z offset of each tool with `WM_FULL_OFFSET_CAL`; see the macros in `rpi-cfg/rpi_calibration.cfg`). The probe `z_offset` in `printer.cfg` starts at `0`.
- **MCU firmware is WonderMaker's.** The boards keep their firmware. The only flash the installer offers is the load cell board's firmware (V3), and only after you answer yes ([4.1b](#41b-load-cell-board-firmware)). Upstream Klipper would print "deprecated code" warnings for it (Fluidd would show them); `wm_mcu_tweaks` hides those two (set `hide_mcu_deprecated: False` under `[wm_mcu_tweaks]` to show them). They are harmless: the printer works.
- **Fan guard:** `rpi_fan_guard.cfg` replaces WonderMaker's patched fan check with plain Klipper macros: if the part cooling fan (and, on the Ultra-S, the auxiliary fan) is on but reports 0 RPM for 30 seconds, it shows an error and pauses the print. On an Ultra, `[include zru-s.cfg]` is commented out and the guard only watches the part fan. It never checks the fans in `zru-s.cfg` (chamber fans, air filter). Set `variable_enabled: 0` to switch it off.
- **Python:** Klipper and Moonraker both run in Bookworm's own Python 3.11. The load cell driver (`cs1237.py`) is readable plain Python, so no separate Python is installed.
- **A Pi that already runs WonderMaker's Klipper (or an install made with wm-ultra-rpi) is not converted.** The installer stops with a message before changing anything. Use a fresh SD card.
- **ACE Pro is not installed automatically.** The installer asks (default no); add it later with `./installer.sh --update --acepro on`.

## If something goes wrong

| What you see | What to do |
|---|---|
| Fluidd shows `ZRU-B001: Screen–Mainboard communication error` | Expected while the main board is not connected or powered (section 4). |
| Fluidd macros are in one long row | `./installer.sh --fluidd-categories` (since 2.50.5; it waits up to 90 s for Klipper), or `./installer.sh --doctor` and accept the fix. On a new install without the main board they are set by `./installer.sh --first-start` (Klipper must be ready; Fluidd does not have to be opened first). |
| Fluidd page shows 403 | `./installer.sh --doctor` and accept the home-folder fix. |
| Fluidd shows "PolKit warnings detected" | Open the menu (or run `./installer.sh --repair`): it installs PackageKit and Moonraker's PolicyKit rule. `--doctor` also fixes it |
| Screen board: KlipperScreen will not start | A rescue window opens by itself after 3 failed starts. No screen? USB stick with an empty file `WM-FACTORY`, reboot (section 7). |
| Fluidd and SSH lost the printer, but the printer itself seems fine (on Wi-Fi) | The Pi's Wi-Fi chip can hang while the Pi keeps running, and only a restart brings it back. When no print is running, switch the Pi off and on (a network cable avoids the problem). See [Troubleshooting](#9-troubleshooting). |
| Touchscreen stays on "Connecting to ..." after the Pi was gone | Since 2.13.0 it tries again by itself every 30 seconds until the Pi answers. On an older screen board version: tap **Retry**, or update the board. |
| Not sure what is wrong | `./installer.sh --doctor`: it explains each problem and offers a fix. |
| Set up (or redo) the touchscreen on the screen board from the Pi | `./installer.sh --screen-board t13dp@<board-ip>` | Asks the board's password once (a key is put on the board, the password is not stored), then installs KlipperScreen with the ZR Tools on the board. KlipperScreen is no longer installed on the Pi itself (2.27.0). |
| After a KlipperScreen update the ZR changes (E-step picture, popup writing, Choose toolheads page) are gone | On the screen board run `bash scripts/screen_board.sh --doctor` (2.26.0): it checks every ZR change inside KlipperScreen's own files, says which one is missing or different, and offers to put the missing ones back. |
| Asking someone for help | `./installer.sh --support-bundle` and send the `.tgz`. It holds the troubleshooting logs described in [Logs for troubleshooting](#logs-for-troubleshooting). |
| Something happened and you want to see what | Fluidd > Configuration > Other Files > `wm-events.log` (one line per event), `wm-config-check.log` (config problems), `wm-ace.log` (ACE Pro), `wm-system.log` (services that stopped or restarted). After a freeze or power dip: `wm-blackbox report` on the Pi, or `wm-blackbox.log` in the same Fluidd folder. |

More in [Troubleshooting](#9-troubleshooting).

## Calibration checklist: what to run, in which order

A new install carries no bed mesh, PID, input shaper or tool offsets, so every printer calibrates itself once. Find all of these in Fluidd under the macro category **RPI Calibration**, or on the touchscreen under ZR Tools > **Calibrate**. Every window explains itself and has Cancel.

| Step | What it is for | Run | Time | Details |
|---|---|---|---|---|
| **1. One click for all of it** | Does steps 2 to 8 below in this order, with a window for every step | `WM_FIRST_RUN_CAL` (First Run Calibration) | long (the PID runs take a while) | [4.3](#43-z-offset-and-first-layer-calibration) |
| 2. Tool setter position | Where the nozzle touches the two small metal blocks at the back right. *Automatic* finds it (T0), *Manual* lets you move the nozzle with buttons | `WM_SETTER_PROBE_POSITION` | about 5 min | [4.3](#43-z-offset-and-first-layer-calibration) |
| 3. Tool offsets | Every tool prints at the same place as T0 (rapid) | `WM_OFFSETS_RAPID`, or the full run `WM_FULL_OFFSET_CAL` | long | [4.3](#43-z-offset-and-first-layer-calibration) |
| 4. Hot Z offsets | The height of each nozzle when hot | `WM_OFFSETS_Z_HOT` | long | [4.3](#43-z-offset-and-first-layer-calibration) |
| 5. Input shaper | Less ringing at speed. It is loud | in First Run Calibration | several min | [Klippain Shake&Tune](#klippain-shaketune-add-on-on-by-default) |
| 6. Bed PID | Steady bed temperature | `WM_BED_PID` | several min | RPI Calibration |
| Ultra-S: chamber PID | Steady chamber temperature (since 2.49.0). Windows like Bed PID: 40, 50 or 60 C, then Save and restart or Do not save. Door and lid closed. Also on the touchscreen (Calibration & Tools > Machine > Chamber PID) | `WM_CHAMBER_PID` | 20 to 40 min | RPI Calibration |
| 7. Bed leveling (mesh) | Maps the bed. Run it again when the bed is moved | `WM_BED_LEVELING` | few min | [4.8](#48-bed-warp-wait-before-the-bed-mesh-2110) |
| 8. Nozzle heat growth, then nozzle PID | How much each nozzle grows when hot, then a steady nozzle temperature | `WM_NOZZLE_GROWTH_CAL`, `WM_NOZZLE_FULL_PID` | long | [4.3](#43-z-offset-and-first-layer-calibration) |
| After: first layer by eye | Fine tune each tool while the first layer prints | `WM_Z_TRIM_MENU` and Live Z during a print | during a print | [4.3](#43-z-offset-and-first-layer-calibration) |
| After: E-step (extrusion amount) | Checks one tool's `rotation_distance` with a 100 mm mark test | `WM_ESTEP_CAL` | about 10 min | [4.9](#49-e-step-calibration-wm_estep_cal-2240) |
| Later: speed | Finds the fastest settings your printer takes | `WM_AUTO_SPEED` (Speed test) | long | [4.6](#46-speed-test-auto-speed-with-a-save-window) |

Before any of them: a **clean bed and clean nozzle tips**, filament in every toolhead for the offset step, and all toolheads in their docks. Already calibrated on another install? Bring your values over with [`--import-settings`](#32b-bring-your-own-calibration-over---import-settings).

---

## Disclaimer (use at your own risk)

This is a community project, not made or supported by WonderMaker. It is provided "as is", without warranty. **It has been tested on one printer: a WonderMaker ZR Ultra-S with a Raspberry Pi (Bookworm) running the install, `--doctor`, Fluidd, Moonraker, Klipper, the ACE Pro, printing and the calibration macros, with KlipperScreen on the WonderMaker screen board (section 7), and with the OrcaSlicer plugin.** Your printer or firmware may differ. Please report what works and what does not.

The installer flashes only the load cell board's firmware (V3), and only after you answer yes, and it never starts Klipper unless you ask for it. You still work on a printer with mains power and heaters: you are responsible for what you connect and run.

## What you get

| | |
|---|---|
| A Pi that takes over from the screen/host board | Raspberry Pi 4 or 5 (64-bit) with Raspberry Pi OS Bookworm |
| Upstream Klipper and Moonraker, pinned and bundled | Klipper v0.13.0-827-g29d4ec2d6 and Moonraker v0.11.0-4-gb559b9a, plus WonderMaker's modules and the printer settings (`printer.cfg`, macros) |
| Python 3.11 (Bookworm's own) | Klipper and Moonraker both run in it; nothing extra is downloaded |
| Exact package versions of the tested Pi's `klippy-env` and `moonraker-env` | pinned lists in `config/` |
| Webcams and timelapse | crowsnest and Moonraker timelapse, the versions WonderMaker ships. The factory camera works from the screen board too (shown in Fluidd as **Camera**, 720p at 30 fps) |
| Fluidd with a **Toolheads** panel | four toolheads, chamber, air filter, doors, print with colours, filament mapping |
| Safe without the printer | Moonraker and Fluidd work right away. Without the main board Klipper starts but only reports "cannot connect" (nothing moves); `--no-start` leaves it off until `--first-start` |
| ACE page on the touchscreen | Big spools, four large buttons (Load, Unload, Feed, Retract) and one page each for the dryer, the endless spool and Feed/Retract with a Stop button; a Load menu on the Filament page (2.22.0) |
| Purge, filament colours and start purge (2.23.0) | Purge while a print is paused, a confirmation page before Resume with a new tool, the Filament page with spool colours, a purge after a spool swap and a purge line for every toolhead the print uses |
| Touchscreen | KlipperScreen with a **ZR Tools** page, on the WonderMaker screen board; the install sets it up (tested on the WonderMaker screen board) |

![Before and after](docs/img/overview.svg)

## 2. Hardware

### 2.1 What you need

- A Raspberry Pi 4 or 5 (64-bit), its official power supply, an SD card of 16 GB or more.
- **Raspberry Pi OS Lite (64-bit), Debian 12 "Bookworm"**, written with Raspberry Pi Imager. Newer Raspberry Pi OS releases are based on Debian 13 "Trixie" and are **not tested**: in the Imager choose **Raspberry Pi OS (other) → Raspberry Pi OS (Legacy, 64-bit) Lite**, which is the Bookworm release. Not the 32-bit image and not the Trixie one. (The Desktop version also works, but Lite is all you need: you use Fluidd in a browser.) In the imager's settings set the **username to `t13dp`** (WonderMaker's software has `/home/t13dp` built in), enable SSH, and set your Wi-Fi or use a cable.
- The printer's **main board** (WM-ZR-D V1.2): it carries the Klipper USB-CAN bridge (USB id `1d50:606f`), and the toolheads and filament hub stay on its CAN bus.
- A **USB-A to JST-XH 2.54 mm 4-pin cable**, bought or made, from the Pi's USB-A port to the red 4-pin connector of the main board. A ready-made one must be **re-pinned** to the board's order (DM, DP, G; leave VIN empty). **VIN is 24 V: cut or do not connect the red wire, never feed it to the Pi.** See [docs/WIRING.md](docs/WIRING.md).

  ![USB 2.0 to JST-XH 4-pin cable for the main board](docs/img/cable-usb-a-to-jst-xh-mcu.jpg)
- **The factory screen board** (the WonderMaker board with the touchscreen, [section 7](#7-set-up-the-wondermaker-screen-board-the-touchscreen)) stays in the printer: it is the touchscreen. **It needs its own 24 V power.** Until now its cable went to the main board's USB connector and the main board powered it. With the Pi connected to the main board instead, that cable is disconnected, so the screen board must be powered from the printer's power supply (PSU):
  - **Buy** a 4-wire **JST 2.54 mm (JST-XH) cable with a female plug**, for example [this one on AliExpress](https://a.aliexpress.com/_m0nXez5) (black cable with red, black, white and green or yellow wires).
  - **Keep the female side** (it plugs onto the screen board) and **cut off the male side**. Strip the end of the **red** and the **black** wire.
  - **Red = 24 V positive, black = ground (negative).** Connect **red to the PSU's V+ (+24 V) terminal** and **black to its V- (0 V) terminal**, the DC output side. The other two wires (white and green or yellow) are not used: cut them short and cover each end with tape or heat shrink so they can never touch anything.
  - The female end goes onto the **4-pin socket of the screen board** where the old cable from the main board was plugged in.

  ![Screen board power cable: female plug kept, male side cut, red to V+, black to V-](docs/img/screen-power-cable.svg)

  The wires run straight through the cable, so the order is the same on both plugs, pin 1 to pin 4: **red, black, yellow, green**.

  ![The cable: female and male plug lined up, red black yellow green](docs/img/screen-power-cable-order.svg)

  > ## ⚠️ WARNING: CHECK THE WIRE COLOURS ON THE FEMALE PLUG BEFORE YOU PLUG IT IN
  >
  > **The RED wire and the BLACK wire must sit on the right pins of the screen board's socket: red on the pin that carries +24 V, black on the pin that carries ground (the same two pins the red and black wires of the original cable used).** Hold the plug against the socket and check, wire by wire, that red and black line up with those two pins **before** you push it on. The seller's wire order is not always the same as the board's.
  >
  > **If the colours do not match:** do **not** plug it in. **Unpin the wires from the female plug** (lift the small latch of each metal pin with a thin needle or a small flat screwdriver and pull the wire out backwards) and **push each wire into the correct pin socket of the plug** so red is on the +24 V pin and black on the ground pin. Then check again, with the printer unplugged, before you power it on.
  >
  > A reversed or shifted plug sends 24 V to the wrong pin and **burns the screen board**. A burnt board cannot be undone.

  > **WARNING: never connect these wires to the 115 V / 220 V (mains) side of the PSU** (the L, N and ground screw terminals where the power cord comes in). Use only the **V+ and V-** terminals of the 24 V DC output. Work with the printer **unplugged**, check the colours and the polarity twice, and only then power on. Reversed polarity or mains voltage destroys the screen board and can hurt you.

- **Optional: the factory camera plugged straight into the Pi.** You do not need this if you use the screen board: the factory camera stays plugged into the screen board and the installer streams it from there to Fluidd (the stream is called **Camera**, see [Webcams](#the-factory-camera-on-the-screen-board-2190)). Only if you want the camera on a USB port of the Pi instead (or you have no screen board), you need a **USB-A to MX1.25 (1.25 mm pitch) 4-pin camera cable, at least 1 m (3 ft) long**. Wire colours: red 5 V, white Data-, green Data+, black GND. Details: [docs/WIRING.md](docs/WIRING.md#optional-camera-cable-usb-a-to-mx125-4-pin).

  ![Optional: USB-A to MX1.25 4-pin camera cable](docs/img/cable-usb-a-to-mx125-camera.jpg)
- Nothing else: Klipper, Moonraker and the printer settings are in this repository (see 3.1).

**Raspberry Pi mount (printed part):** `hardware/rpi-mount/RPI_WM_Ultra_4mm.stl` holds the Raspberry Pi 4 on the printer (Raspberry Pi 4 hole pattern 49 x 58 mm, M2.5 screws). Print it flat in PETG or ABS, no supports. See [hardware/rpi-mount](hardware/rpi-mount/README.md).

### 2.2 How it is connected

![Wiring](docs/img/wiring.svg)

![Red connector of the main board](docs/img/wiring-photo-connector.jpg)

**Careful:** the red connector's VIN pin carries 24 V. Only DM, DP and G go to the Pi's USB-A plug.

The screen/host board's job (screen, Wi-Fi, running Klipper) moves to the Pi. Step by step with photos: [docs/WIRING.md](docs/WIRING.md). The main board, CAN bus, toolheads and hub are untouched. Details and checks: [docs/HARDWARE.md](docs/HARDWARE.md).

### 2.3 What is not covered

The original touchscreen of the Ultra-S is not replaced one-to-one: it keeps running on the factory screen board with the ZR Tools pages ([section 7](#7-set-up-the-wondermaker-screen-board-the-touchscreen)). You can also use Fluidd in a browser.

## 3. Install

Log in to the Pi as `t13dp` and:

```bash
sudo apt-get update
sudo apt-get install -y git
cd ~
git clone https://github.com/ducati1198/WM_Ultra_Vanilla_Klipper.git wm_ultra_vanilla_klipper
cd wm_ultra_vanilla_klipper
chmod +x installer.sh
./installer.sh
```

> **"destination path 'wm_ultra_vanilla_klipper' already exists"?** You already downloaded it once. Do not clone again. Update the folder instead:
>
> ```bash
> cd ~/wm_ultra_vanilla_klipper
> ./installer.sh --get-latest
> ```
>
> That only gets the newest files from GitHub and changes nothing else. To also apply the update to the printer, run `./installer.sh --update` afterwards (optional).

> **Installed before version 2.32.0?** The folder used to be called `~/WM_Ultra_Vanilla_Klipper`. The next `./installer.sh --update` (or the Update button in Fluidd) renames it to `~/wm_ultra_vanilla_klipper`, leaves no capital-letter name behind (commands that say the old name now need the new one), and replaces the Fluidd update entry with the lower-case one. If both folders exist nothing is moved and the installer tells you to keep one.

### The installer menu

`./installer.sh` opens this menu (also on an empty Pi). Nothing changes until you pick an entry and confirm. To skip the menu, run `./installer.sh --install`.

![Installer menu](docs/img/menu-pi-main.png)

**2 Update** has two entries: *See what is new* (reads GitHub, changes nothing) and *Update now* (works without git).

![Update page](docs/img/menu-pi-update.png)

**3 Add-ons**: touchscreen, webcam, timelapse, shell command, Shake&Tune, Spoolman, Anycubic ACE Pro, Obico, OctoApp, OctoEverywhere, and ZR Tools macros (for the screen board). Each shows whether it is installed.

![Add-ons page](docs/img/menu-pi-addons.png)

**4 Check and fix**: Doctor, Repair, Hardware test, Quick check, Status, Fix everything.

![Check and fix page](docs/img/menu-pi-check.png)

**5 Backup and restore**: back up your settings, restore one, or undo the last install.

![Backup and restore page](docs/img/menu-pi-backup.png)

**6 Uninstall** ends with *Free up disk space*: it lists leftover downloads in `/tmp`, the pip and apt caches, old log history and the installer's git history, each with its size and a warning. You pick the numbers, it shows **This will ERASE** and asks before it deletes. Your printer data, gcode files and backups are never listed.

**7 Advanced**: first start, start or stop Klipper, support bundle, last log, network and system, load cell board.

![Advanced page](docs/img/menu-pi-advanced.png)

![Installer steps](docs/img/install-flow.svg)

### 3.1 The questions

The installer first asks **which printer you have** (ZR Ultra or ZR Ultra-S; or give `--model ultra|ultra-s`). It always installs from the files in this repository. To bring your own calibration over from the old board afterwards, see `--import-settings` (section 3.3).

**The software comes from the files inside this repository** (`--from-github`, the default; the old board is not needed). The repo carries upstream Klipper (Klipper3d, v0.13.0-827-g29d4ec2d6, with `lib/`) and upstream Moonraker (Arksine, v0.11.0-4-gb559b9a), both GPL v3, license included, and the printer settings, with SHA256 checksums that are verified first. Klipper and Moonraker are source copies without git history: updates to them come from this repository (`./installer.sh --get-latest && ./installer.sh --update`), not from Fluidd's update button. There is a folder for each model: [`factory/ultra/`](factory/ultra) and [`factory/ultra-s/`](factory/ultra-s). See [factory/README.md](factory/README.md).

   The load cell driver **`cs1237.py`** is plain, readable Python (it replaces the factory compiled driver and sends the same commands to the CELL board; it reads the chip settings twice so a wrong read is caught). The factory compiled files (`cs1237`, `hx711`, `heater_air_core`, `heater_feng`, `xy_offset_calibrator_core`) and two unused wrappers are kept in the folder [old driver](old%20driver/README.md) and are not installed.

### 3.2 What it does

| Step | What and why |
|---|---|
| Checks | user is `t13dp`, 64-bit ARM, enough disk space |
| Model | asks Ultra or Ultra-S and sets `printer.cfg` for it (the Ultra-S includes `zru-s.cfg`: chamber heater, air filter fan, door sensors). This applies to every source; your old `printer.cfg` is saved as `printer.cfg.wm-model-bak` if it had to change |
| Pi's own config | copies [`rpi-cfg/`](rpi-cfg) (calibration macros for Fluidd that do what the screen app's Maintenance menu does) into `~/printer_data/config` and adds an `[include]` line to `printer.cfg` (a copy of the old one is kept). Not WonderMaker's files: a WonderMaker update never changes them |
| printer.cfg merge | `~/printer_data/wm-baseline/` keeps the factory `printer.cfg` the Pi was set up from. On `--update`, when the repository's factory file is newer, the difference is merged into your `printer.cfg` (preview, ask, copy kept) |
| PID settings | moves the chamber heater's `control` and `pid_*` lines from `zru-s.cfg` into `printer.cfg` and gives every hotend `control: pid`, so a PID tuning can be saved with SAVE_CONFIG (your values are kept; copies of the changed files are made) |
| Packages | nginx, can-utils, build tools, libraries (apt) |
| Groups | `moonraker-admin`, plus `dialout` and `plugdev` |
| Python 3.11 | checked (Bookworm brings it); the installer stops with a clear message if it is missing |
| Unpack | `klipper`, `moonraker`, `printer_data`, `fluidd`, printer settings into `~`. Anything already there is moved to `~/wm-rpi-backup/old-<time>/`. A Pi that already runs WonderMaker's own Klipper (or a wm-ultra-rpi install) is refused before anything changes: use a fresh SD card |
| Environments | `klippy-env` and `moonraker-env` built from `config/klippy-requirements.txt` and `config/moonraker-requirements.txt` (exact versions of the tested Pi; both in the system Python 3.11). The environments themselves are not stored in git: they are machine-built folders, so they are rebuilt on the Pi |
| Module check | tries to import WonderMaker's Python modules (`cs1237`, `tools_calibrate`, `echelon_stepper`, `custom_hall`) and tells you if one fails |
| Services | `moonraker.service` enabled; `klipper.service` installed but **disabled and stopped** while the install runs (the last step enables and starts it, see 3.3) |
| PolicyKit | installs PackageKit and Moonraker's PolicyKit rule (its own script), so Fluidd can start, stop and restart Klipper, crowsnest and KlipperScreen. Without it Fluidd shows "PolKit warnings detected" |
| nginx | Fluidd on port 80 with the websocket, API and webcam routes. Also lets nginx pass through your home folder (`chmod o+x ~`, Debian 12 makes it private, which gives a 403) |
| CAN rule | brings `can0` up at 1 Mbit when the main board appears |
| Fluidd panel | optional, see 5. Since 2.48.0 the panel build is **part of this repository** (`panel/fluidd/`, checked against its checksum), so a printer always gets the panel of the release it updates to, with no separate download. `--update` installs it when the build changed |
| Timelapse | `ffmpeg` and `moonraker-timelapse` at a pinned commit (see `config/pins/addons.txt`), downloaded from mainsail-crew on GitHub and checked |
| Klipper gcode shell command (installed automatically; `--shell-command off` skips it) | `config/gcode_shell_command.py`, copied into `~/klipper/klippy/extras/`. It is the module by Arksine (GPLv3, the same one KIAUH installs) and is kept in this repository, so no download is needed |
| Obico, OctoApp, OctoEverywhere (optional add-ons, not asked during the install; menu → Add-ons) | the makers' own projects, cloned from GitHub into `~/moonraker-obico`, `~/octoapp`, `~/octoeverywhere` and installed with their own installers, pointed at this Pi's Moonraker. See "Remote access add-ons" below |
| Webcams | `crowsnest` at a pinned commit (see `config/pins/addons.txt`), installed unattended. The install asks if the factory camera is plugged into the factory screen board (when the board announced one), then how many cameras the Pi has, the picture size and the speed, and writes `~/printer_data/config/crowsnest.conf` with every option explained. See "Webcams" below |

### 3.2b Bring your own calibration over: `--import-settings`

`./installer.sh --import-settings OLD_BOARD_IP` copies your calibration from the old WonderMaker board to the Pi, after the install. The old board is only read (two files with `cat` over SSH; default login `t13dp` / `TM88888`), nothing is written to it.

- **Copied:** the `SAVE_CONFIG` block at the end of the old `printer.cfg` (PID, input shaper, bed meshes, probe `z_offset`, ...) and, from `saved_variables.cfg`, only the calibration keys (tool offsets, centres, positions, pressure advance, flow). Keys the Pi does not have are not added.
- **Never copied:** `[mcu ...]` sections (the Pi has its own `canbus_uuid`) and state keys such as the current tool or fail flags.
- **Commented out:** options in the Pi's `printer.cfg` that the imported block overrides, so Klipper's next `SAVE_CONFIG` does not complain about duplicates.
- It prints a summary first and asks before writing. Backups: `printer.cfg.wm-before-import-STAMP` and `saved_variables.cfg.wm-before-import-STAMP`. Script: `scripts/wm_import_settings.py`.
- The values belong to the old board's version; if the Pi runs another WonderMaker version, check the first print.

### 3.3 Safety checks

- It flashes a board only after you answer yes (the load cell board's firmware V3, [4.1b](#41b-load-cell-board-firmware)) and writes to the screen board only when you set the touchscreen up.
- At the very end the installer **enables and starts Klipper, Moonraker, nginx and crowsnest**, so everything comes back after a reboot. It first runs the checks (USB bridge, can0, CAN devices, config, modules); a failed check is reported, and Klipper then shows the problem until you fix it. `--no-start` starts nothing; `--first-start` later does the checks and stops without starting if one fails.
- Nothing runs on a schedule and nothing is backed up unless you ask (`--backup`).
- A running print stops `--update`, `--repair`, `--restore`, `--undo` and `--first-start` (override with `--force`).
- It replaces the Fluidd folder only after the zip's checksum matches, keeps your `config.json`, and saves the old Fluidd.
- `--dry-run` goes through everything and changes nothing.

### 3.4 Command table

| Command | What it does |
|---|---|
| `./installer.sh` | install (asks first) |
| `./installer.sh --import-settings IP` | copy your calibration (SAVE_CONFIG block, calibration saved variables) from the old board, read-only |
| `./installer.sh --from-github --model ultra` | use the files in this repo (the default) |
| `./installer.sh --check` | report problems, change nothing |
| `./installer.sh --dry-run` | show the plan and what would change. The plan lists every optional program (panel, webcam, timelapse, shell command, touchscreen, Obico, OctoApp, OctoEverywhere) as yes or no |
| `./installer.sh --shell-command on` | with `--update` or a first install: installs or skips the Klipper gcode shell command extension (it is installed by default; `off` stops updating it and the file stays) |
| `./installer.sh --obico on` / `--octoapp on` / `--octoeverywhere on` | with `--update` or a first install: adds that remote-access add-on (see below) |
| `./installer.sh --first-start` | checks with the main board connected, fixes `canbus_uuid` (asks, keeps a copy), then enables and starts Klipper and the other services, and sets up the Fluidd macro categories (since 2.50.5) |
| `./installer.sh --fluidd-categories` | sets up the Fluidd macro categories; waits up to 90 s for Klipper to be ready (since 2.50.5) |
| `./installer.sh --hw-test` | read-only live test: USB bridge, can0, CAN devices, camera picture, services |
| `./installer.sh --doctor` | finds problems, explains them, offers a fix for each (asks first). It checks the services, the config, the CAN ids, the ACE Pro, the load cell firmware, the saved_variables safeguard, ModemManager, the backups and the Fluidd macro categories |
| `./installer.sh --repair` | puts back services, nginx files, can0 rule, groups; your data is untouched |
| `./installer.sh --free-space` | lists what is safe to erase (sizes and a warning for each), erases only what you pick and confirm. The install offers it when the SD card is nearly full (about 2500 MB needed) |
| `./installer.sh --machine-files` | adds what is missing, fixes known bugs and removes old lines in `printer.cfg`, `rpi_pi.cfg`, `moonraker.conf`, `KlipperScreen.conf` and `saved_variables.cfg`, with a copy in `backup/` first and a list of what changed. Calibration values and the SAVE_CONFIG block are never changed. Add `--dry-run` to only list. An update and the Fluidd Update button do the same. Also removes an empty `wm_my_overrides.cfg` of version 2.35.0/2.36.0 |
| `./installer.sh --cfg-merge` | when this repository holds a newer WonderMaker version, brings the changes in its factory `printer.cfg` (and new `saved_variables.cfg` keys) into the Pi's `printer.cfg` with a 3-way merge: old factory file, new factory file, yours. WonderMaker's new settings are added; your own lines, sections, `[include]` lines and the SAVE_CONFIG block stay; a setting you both changed differently is asked one by one. A copy is kept as `printer.cfg.wm-before-cfgmerge-<time>`. `--update` does this too. The release tool does the same for a release from the board or from WonderMaker's site |
| `./installer.sh --can-ids` | asks the boards on the CAN bus for their ids and shows which ids in the config answer (main board, hub, extruder board, T0-T3, load cell). A board whose id does not answer is offered the unknown id on the bus (a copy of the file is saved first); with several unknown ids it asks which one. Klipper is stopped for the scan and started again. `./installer.sh --can-ids set T2 ac8b57e80210` sets one id by hand. The same check runs at first start, in the Doctor and in Fix everything. | The same command now also **finds the boards by the firmware name each one reports** and writes the ids (see [4.1](#41-can-ids-of-the-other-boards)).
| `./installer.sh --extruder-setup` | Extruder Setup: shows the warning (all four tool heads in their docks), then the printer picks up T0 to T3 and the tool head CAN ids are written in dock order. Required after the ids were found by firmware name; the installer starts it by itself at the first start |
| `./installer.sh --pid-cfg` | checks that the PID settings of the hotends, the bed and (Ultra-S, since 2.49.0) the chamber heater are in `printer.cfg`, where Klipper's `SAVE_CONFIG` can store a PID result, and fixes them: on an Ultra-S from before 2.49.0 the chamber's `control` and `pid_*` lines move from `zru-s.cfg` into a `[heater_generic chamber]` of `printer.cfg`, above the SAVE_CONFIG block (your values kept). A copy of every changed file is kept as `<file>.wm-before-pidcfg-<time>`. The install, `--update` and the Doctor do this too |
| `./installer.sh --pi-sensors` | once Klipper is running: adds the chip temperature of every printer board and connects Klipper to the host MCU (`[mcu rpi]`, the Klipper-Mcu service). Klipper restarts; if it does not come back the change is undone. Details: [docs/HOST_MCU.md](docs/HOST_MCU.md). Also done at the end of an install and an update. |
| `./installer.sh --wifi` | Pi on Wi-Fi with NetworkManager: turns Wi-Fi power saving off on the active connection and removes the old `wm-wifi-watchdog` (2.11.0 to 2.19.0) if it is still installed. A Pi on a cable is left alone. Also done in every install and update; the doctor checks it. |
| `./installer.sh --logs` | the troubleshooting logs and the black box: installs the small `wm-log-digest` service (it writes `wm-events.log`, `wm-config-check.log`, `wm-ace.log`, `wm-system.log` and a copy of the black box into `~/printer_data/logs`, shown in Fluidd under Configuration > Other Files) and `wm-blackbox` (one line every 10 seconds about the Pi's power, temperature, load and USB messages, so a crash leaves a trace). Also done in every install and update; the doctor checks both. See [Logs for troubleshooting](#logs-for-troubleshooting) |
| `./installer.sh --ultra-backup` | moves every backup into `~/ultra-backup`, sorted by type (`config`, `fluidd-page`, `fluidd-macros`, `settings`, `installer`, `drivers`, `other`), keeps the newest copy of each config file next to it, enforces the 400 MB limit and shows the sizes. Runs by itself at every install and update. |
| `./installer.sh --load-cell` | the load cell board (CELL, under the heated bed): downloads or updates the project [wm-load-cell-mcu](https://github.com/ducati1198/wm-load-cell-mcu) into `~/wm-load-cell-mcu` and opens its menu (flash the newest firmware, flash the factory firmware, restore the original, check the bootloader, update). `--no-load-cell` on an install skips the check described in section 4.1b. |
| `./installer.sh --light` | sets up the chamber light as the Moonraker power device `chamber_light` (the Fluidd card, the touchscreen buttons and `WM_CHAMBER_LIGHT` then always agree, and a print turns the light on at its start). Needs an installed screen board; an install and `--update` do it too. Klipper is restarted only when `printer.cfg`, `rpi_pi.cfg` or `rpi_light.cfg` really changed, and never while a macro runs, a print is active or a heater is on (since 2.21.1) |
| `./installer.sh --rpi-cfg` | installs or repairs the Pi's own config files from [`rpi-cfg/`](rpi-cfg) (the calibration macros `WM_BED_LEVELING`, `WM_FIRST_RUN_CAL`, the Z offset tools `WM_FULL_OFFSET_CAL` and `WM_Z_TRIM_MENU`, the unload menu `WM_UNLOAD_MENU`, ... and their include line in `printer.cfg`), then restarts Klipper (not during a print). The install, `--update` and the Doctor do this too |
| `./installer.sh --zr-tools` | checks the ZR Tools macros on this Pi (for the screen board); says "already installed" or installs what is missing, then restarts Klipper (not during a print) |
| `./installer.sh --clean-reinstall` | puts the WonderMaker macro files and `rpi_*.cfg` files back to this version after a full backup. Files with your edits are saved in `backup/` and listed. `printer.cfg`, calibration, `rpi_pi.cfg`, `moonraker.conf`, `KlipperScreen.conf` and CAN ids are not reset (the machine-file step only adds what is missing and fixes known bugs). Add `--dry-run` to only list. Also in the menu under Check and fix |
| `./installer.sh --check-updates` | read-only: lists what is new on GitHub since your copy, the Fluidd panel and the screen boards added with `--board`, and says how to update |
| `./installer.sh --update-all` | pulls the installer and the Fluidd panel, runs `--update --yes`, then updates the screen boards (not during a print) |
| `./installer.sh --update-boards` | updates only the screen boards you added (plain `--update` does this too for boards that are behind, never during a print) |
| `./installer.sh --board add\|remove\|list [user@address]` | the screen boards this Pi may update over ssh: `add` asks for the board's password once and sets up a key. `add` without an address takes the board that announced itself to this Pi |
| `./installer.sh --update` | after `git pull`: refreshes services, packages, panel, add-ons; shows what changed; keeps `printer_data` (an edited `zr_tools.cfg` is saved as `zr_tools.cfg.zrbak_<date>` before it is replaced) |
| `./installer.sh --undo [DIR]` | puts back the folders the installer moved aside (latest by default) |
| `./installer.sh --backup [DIR]` | saves config, calibration and database to a private `.tgz` (only when you run it) |
| `./installer.sh --restore FILE` | restores such a backup after making a safety copy |
| `./installer.sh --rollback` | goes back to how your settings were before the last update (restores the newest "before-update" backup, after a safety copy) |
| `./installer.sh --support-bundle` | scrubbed logs and config in one `.tgz` for asking for help (passwords, tokens, Wi-Fi, private IPs removed). Holds the system report, config files, the new troubleshooting logs, the real klippy lines (without the config copy), the last 300 console lines, the Klipper and ACE state and a list of config files with date and checksum |
| `./installer.sh --no-start` / `--force` | do not start Klipper at the end / ignore an active print |
| `./installer.sh --disable-klipper` | stop Klipper and disable it |
| `./installer.sh --uninstall` | remove what the installer added to the system |
| `bash scripts/screen_board.sh --zr-pi --pi IP` | on the screen board: checks the ZR Tools macros on the Pi over ssh (asks its user name and password), installs them if missing |
| `bash scripts/screen_board.sh --free-space` | on the screen board: lists what is safe to erase (sizes, warnings), erases only what you pick and confirm |
| `bash scripts/screen_board.sh --fix-clock` | on the screen board: turns on automatic time sync (NTP) and fixes apt's date check |
| `bash scripts/screen_board.sh --set-tz America/Toronto` | on the screen board: sets its time zone (the board comes with China time) |
| `scripts/board_check.sh` | read-only: main board on USB, can0, CAN devices, services, Moonraker |

### Your own values during an update (2.25.0)

Before the first update step the installer remembers what belongs to you: every value in `saved_variables.cfg` (calibration, trims, probe position), every `rotation_distance` line and the SAVE_CONFIG block in `printer.cfg`, and `crowsnest.conf`. After the last step, before Klipper restarts, it checks them again. If an update step changed one, it is put back and listed; otherwise the update says "Your settings: untouched". Values that the update or Klipper adds are left alone. The helper is `scripts/wm_protect.py` (its copy of your values is in `~/ultra-backup/protect/`, the newest 3 are kept). If anything else goes wrong, `./installer.sh --rollback` restores the backup the update saved first.

### Machine files: new sections and fixes (2.37.0)

Some files belong to your machine: `printer.cfg`, `saved_variables.cfg`, `rpi_pi.cfg`, `moonraker.conf`, `KlipperScreen.conf` and the CAN ids. A new version never replaces them. Instead, every update (also the one from the Fluidd Update button, and the clean reinstall) runs one step that can do three things from a list in the repository (`scripts/wm_machine_fixes.json`):

- **add** a section or a key that is missing (a new section in `printer.cfg` goes above the SAVE_CONFIG block, and a key is written the way the other keys of its section are),
- **fix** a line that has a bug, even if you edited it (the report shows your old value and the reason),
- **remove** an old line or section.

Everything else in those files stays as it is. Every changed file is copied to `printer_data/config/backup/NAME.wm-before-machine-fixes-<date>` first, and the update lists what it did afterwards. Each entry is applied once on a machine, so a change you make later is not undone at the next update. Calibration values in `saved_variables.cfg` and the SAVE_CONFIG block are never changed or removed (a new key can be added). If `saved_variables.cfg` is missing, empty or damaged, the installer says so and asks whether to replace it with the last good copy (default: no). CAN ids and serial paths are never touched. `./installer.sh --machine-files --dry-run` shows the list without changing anything.

Your edits inside WonderMaker's macro files survive an update through the 3-way merge (see above). The file `wm_my_overrides.cfg` of version 2.35.0 and 2.36.0 is gone: an update removes it with its include line when it only holds the comment header, and keeps it when you wrote your own lines in it.

### One update at a time (2.35.0)

An update started by hand (`./installer.sh --update`, `--update-all`, `--update-boards`) and the Update button in Fluidd take the same lock (`~/.wm-pi-update.lock`). The second one waits for the first (up to 15 minutes, change it with `WM_UPDATE_LOCK_WAIT=<seconds>`) and then stops with a clear message that says nothing was changed. A backup before an update no longer reports "could not be saved" when a file such as Moonraker's database changes while it is read (tar exit 1); a real failure names tar's reason. When a screen board's files are already current but its release mark is behind, the update sets only the mark and restarts nothing.

### How an update treats your files (2.34.0)

An update never throws your own edits away. For each WonderMaker config file (the macro files `macros.cfg`, `change_macros.cfg`, `offset_calibrate.cfg`, `extruder0-3.cfg`, `hub.cfg` and the Pi's `rpi_*.cfg`; the panel's `rpi_ace.cfg`, `rpi_ace_driver.cfg`, `rpi_endless.cfg`, `rpi_stats.cfg`) the update compares three files line by line:

| File | Where it is |
|---|---|
| what WonderMaker gave you last time (the starting point) | `~/printer_data/wm-baseline` (the panel's files in `wm-baseline/panel`); nobody edits it |
| the new version | this repository |
| your file | `~/printer_data/config` |

- You never changed the file: it becomes the new version.
- WonderMaker did not change the file: yours stays.
- You and WonderMaker changed different lines: both changes are in the result. Since 2.35.0 this also holds when you both add lines at the same place (for example a macro each at the end of a file): both stay, yours first. A file saved with Windows line ends is compared without the extra character and written back the same way.
- You and WonderMaker changed the same lines: **your lines stay**, and the update lists WonderMaker's lines it did not use ("look at this").
- No starting point yet (the first update with this version): it is found in the history of this repository, the older version your file is closest to.

The old file is saved first in the `backup` folder next to it (`~/printer_data/config/backup/<name>.wm-before-merge-<date>`). Since 2.43.0 every installer command (also `--light`, `--extruder-setup`, `--nozzle`) moves the copies it made into that folder when it ends; `saved_variables.cfg.wm-good` stays next to its file on purpose. Since 2.35.0 the newest 5 copies of each file are kept there and in `~/ultra-backup/config` (it was 8). Since 2.50.5 the oldest copy of each file (the file as it was before the installer changed it) is kept too, so a fresh install that makes many copies never loses the original (B-124). Machine files (`printer.cfg`, `saved_variables.cfg`, `rpi_pi.cfg`, CAN ids, `moonraker.conf`, `KlipperScreen.conf`) are never merged or replaced.

**Your own macros.** Edits inside a WonderMaker macro survive an update (above). For bigger changes, put your macro in a file of your own and include it **last** in `printer.cfg` (above the SAVE_CONFIG block), for example `[include my_overrides.cfg]`. Klipper reads a later definition over an earlier one: a `[gcode_macro NAME]` in your file replaces only the options you write, and an update never touches your file. (Tested on a dev box on 2026-11-25.)

**If Klipper does not come back.** `--update` notes whether Klipper was ready before. It also lets Klipper's batch mode read the new config just before the restart (`./installer.sh --check-config` does the same by hand, with no printer and nothing restarted) and warns with the first config error. If Klipper was ready before and is not ready after the restart, the update puts your config, database and factory settings back from the backup it saved at its start, saves the state that did not work in `~/ultra-backup/settings`, restarts, and tells you. It does not do this when Klipper was already down before the update, after `--no-backup` (nothing to go back to), or with `--no-auto-rollback`.

**One release number.** The Pi installer, the Fluidd panel and every screen board carry one release number (file `RELEASE`). `./installer.sh --status` and the end of an update list all of them and say which one is on another release; `./installer.sh --update` (panel) and `--update-boards` (boards) bring them level. Since 2.50.6 (B-127) the end of an update waits up to 2 minutes for a screen board whose update it has just started (that update runs about a minute in the background on the board), so it no longer says the board is on another release while the board is still updating.

**A screen board you are testing.** `./installer.sh --board test-on t13dp@<board-ip>` (on the board itself: `bash scripts/screen_board.sh --in-test on`) marks a board IN TEST: the Update button, `--update` and the Pi's `--update-boards` leave it alone until you turn the mark off (`test-off` / `--in-test off`) or add `--force`.

**Install in one command.** Without the menu: `./installer.sh --install --model ultra-s --yes --from-github` (use `--model ultra` for the Ultra). Run `./installer.sh --dry-run` first to see the plan.

### 3.5 Open Fluidd

After the install, open `http://<pi address>/`. Without the main board, Klipper starts but cannot reach it, so Fluidd shows an error such as `mcu 'mcu': ZRU-B001: Screen–Mainboard communication error`. That is expected until the main board is connected (section 4).

## 4. When the main board is connected

1. Power the printer, connect the USB cable between Pi and main board (see [docs/WIRING.md](docs/WIRING.md)).
2. Run `./installer.sh --first-start`. It checks the USB bridge (`1d50:606f`), brings `can0` up, asks the CAN bus which devices answer, and compares them with `canbus_uuid` in your config.
3. A **new main board may have a new `canbus_uuid`**. If the bus shows one device the config does not know, the installer offers to put it into `wm_zru_mcu.cfg` (a copy of the old file is kept in `~/wm-rpi-backup/uuid-*`). The hub, extruder board, tool heads and load cell are looked up by their firmware names ([4.1](#41-can-ids-of-the-other-boards)); a board that is already in the config and answers is never changed.
4. If every check passes it enables and starts Klipper, Moonraker, nginx and crowsnest. If not, the failing checks are listed and nothing is started.
5. Do not run heaters or moves unattended on the first start.

### 4.1 CAN ids of the other boards

Every board on the CAN bus has its own id (`canbus_uuid`, 12 hex digits, set by the chip and the same for the life of the board). The files of a fresh install carry **placeholder ids** (`000000000001`, `b00000000000` and so on) for the hub, the extruder board, T0 to T3 and the load cell, and Klipper cannot connect to a board with a placeholder. **The installer finds the real ids by itself, with nothing stored beforehand:**

1. Every board tells its **firmware name** when Klipper connects to it: `KLP_MCU_...` main board, `KLP_HUB_...` hub, `KLP_EXT_...` extruder board, `KLP_CELL_...` load cell (the factory firmware `KLP_CELL_WM_ZRU_20251223_...` and the patched V2 and V3 `KLP_CELL_WM_ZRU_RPI_V2_...` / `KLP_CELL_WM_ZRU_RPI_V3_...` all start with `KLP_CELL`), `KLP_THR_...` a tool head.
2. At the first start (and with `./installer.sh --can-ids`) the installer asks the bus which ids answer, connects to each one with a throw-away Klipper and reads that name (`scripts/wm_canmatch.py`; the scan is repeated five times because the load cell answers only now and then). If every board is there and told apart, it writes the main board, hub, extruder board and load cell ids, and the four tool head ids **in id order** into `wm_zru_thr0.cfg` ... `wm_zru_thr3.cfg`. A copy of each changed file goes to `~/wm-rpi-backup/uuid-<time>/` (not into the config folder, where a tool that reads every file there would find the old id). If a board is missing, two boards look the same or a board only answers from its bootloader, **nothing is written** and the installer says which board is the problem.
3. **The four tool heads report the same firmware name**, so their order is not known yet. **Right after Klipper has started, the installer makes you run Extruder Setup. There is no way to skip it:** it shows a warning (*look at the printer: all four tool heads must hang in their docks, heaters off and cold, nothing in the way of the carriage*) and you can only press Enter to accept it. It then runs the same matching as the screen's Extruder Setup (`WM_EXTRUDER_SETUP`): the printer homes, picks up T0 to T3 one after another, sees which dock each came out of and writes the ids in dock order (about 2 minutes). If it stops (a tool head not in its dock, for example) nothing is written; run it again with `./installer.sh --extruder-setup`. Until it has finished the installer, `--doctor` and the end of the install say that it is still to do. Run unattended (`--yes`, Fluidd's Update button) it cannot run, because it moves the printer: it says so and waits for `./installer.sh --extruder-setup`.

Notes:

- **Power-cycle first.** A board only answers the bus query while nothing has assigned it a node id, and it keeps the id from the last Klipper session until it loses power. If a board is missing from the scan, switch the printer's 24 V off and on (the Pi on the printer's buck converter restarts with it) and run the first start again.
- **Klipper's first start after the matching** may report that the main board "is shutdown" (the throw-away connections leave it in that state): the installer restarts the firmware once by itself before Extruder Setup.
- A known id (from an old config, for example) can still be set by hand: `./installer.sh --can-ids set T0 ac8b57e80210` (names: `main`, `hub`, `ext`, `cell`, `T0` to `T3`). `./installer.sh --can-ids` lists the ids on the bus and offers the matching, or the older way of putting an unknown id into a board whose id is wrong.
- Boards that are already in the config and answer on the bus are left alone.

### 4.1b Load cell board firmware

The load cell board (CELL, under the heated bed) runs a firmware that can give one broken reading now and then; the tool setter then counts a false touch and retries. The project [wm-load-cell-mcu](https://github.com/ducati1198/wm-load-cell-mcu) has a patched firmware and a menu that flashes it over CAN, with no extra hardware. V2 waits for a fresh reading before it reads. **V3** (the newest) also needs a second fresh reading to confirm a touch, which removes most of the remaining false touches (bench with nothing moving: 28 in 300 touches on the factory firmware, about 1 in 300 on V3; a real full offset calibration had no retries in 240 touches). A board on V2 keeps working, and the doctor tells you that V3 is newer.

- **A full install checks it by itself**, at the very end, after Klipper has started: it reads the firmware name the board reports. If the board already runs the newest firmware, it says so and does nothing. If not, it downloads the project into `~/wm-load-cell-mcu` and starts its flash script, which shows what it will do and asks once. A board with the factory bootloader gets the new bootloader first (in software, 1 to 4 seconds; do not touch the power meanwhile: the project's README explains the one risk).
- It is skipped, with a note at the end of the install, when the board has no real CAN id in the config yet, when Klipper does not answer for `[mcu CELL]`, when there is no internet, and when the install runs without questions (`--yes`, or Fluidd's Update button): flashing always needs your answer. Do it later with `./installer.sh --load-cell`, or **Advanced → Load cell board**.
- An update never touches the load cell board. `--no-load-cell` skips the check in an install.
- Set the CAN id of the load cell board first (section 4.1), or the step is skipped.

### 4.2 Slicer: use OrcaSlicer and set the Machine G-code

**Use OrcaSlicer** (2.5 or newer if you want the [toolhead plugin](#install-the-orcaslicer-plugin-optional-works-without-an-ace-pro)). It is the slicer this setup was tested with. Copy the WonderMaker ZR Ultra-S profile, give the copy its own name (here: *WonderMaker ZR Ultra S RPI*) and set the printer host to your Pi (Printer settings, Connection).

Then open **Printer settings → Machine G-code** and write each field as a **plain command, with no `;` in front**. In G-code a line that starts with `;` is a comment. Klipper ignores it, so a start G-code of `;START_PRINT ...` would start the print without heating, homing, tool change or bed mesh, and `;PRINT_END` would be ignored too. (A comment line such as `;PRINT_END` was how WonderMaker's own profile marked the end; plain Klipper only runs real commands.)

| Field | Put exactly this |
|---|---|
| Machine start G-code | `START_PRINT EXTRUDER=[nozzle_temperature_initial_layer] BED=[bed_temperature_initial_layer_single] CHAMBER=[chamber_temperature] INITIAL_TOOL=[initial_tool] MESH_MIN_X={adaptive_bed_mesh_min[0]} MESH_MIN_Y={adaptive_bed_mesh_min[1]} MESH_MAX_X={adaptive_bed_mesh_max[0]} MESH_MAX_Y={adaptive_bed_mesh_max[1]} PROBE_COUNT_X={bed_mesh_probe_count[0]} PROBE_COUNT_Y={bed_mesh_probe_count[1]}` (one line, or wrapped as in the picture) |
| Machine end G-code | `PRINT_END` |
| Timelapse G-code | `TIMELAPSE_TAKE_FRAME` |
| Pause G-code | `PAUSE` |
| Change filament G-code | empty |
| Template Custom G-code | empty |

Machine start and end G-code:

![OrcaSlicer: Machine start G-code and Machine end G-code without a semicolon](docs/img/orca-machine-gcode-start-end.png)

Timelapse and change filament G-code:

![OrcaSlicer: Timelapse G-code and Change filament G-code](docs/img/orca-machine-gcode-timelapse.png)

Pause and template custom G-code:

![OrcaSlicer: Pause G-code and Template Custom G-code](docs/img/orca-machine-gcode-pause.png)

The Pi also has a safety net: if a G-code file finishes without calling `PRINT_END`, [`rpi_base.cfg`](rpi-cfg/rpi_base.cfg) (part `rpi_print_end.cfg`) runs it once. It does not replace `START_PRINT`, so the start line above is needed.

#### Heating the chamber from OrcaSlicer (Ultra-S)

Set the chamber temperature in the filament or process settings of Orca (*Chamber temperature*). Orca then calls `M191` for you. To also heat the bed while the chamber warms up, put this line **above** `START_PRINT` in Machine start G-code (plain command, no `;`):

```
M191 S[chamber_temperature] BED_TEMP=[bed_temperature_initial_layer_single]
```

If you leave the line out, Orca adds its own `M191 S<chamber>` to the file, and the bed then uses `bed_assist_temp` (100 C). Check the sliced file: only one `M191` line should be there, and it should show `BED_TEMP=`.

What `M191` does while it waits: the part fan (50 %) and the auxiliary fan (100 %) circulate the air, the nozzle on the carriage is held at 150 C, the bed is heated, and the chamber heater goes to the target. It waits until the chamber is within 1 C of the target, then switches the fans and the nozzle off. `START_PRINT` sets its own temperatures afterwards. The limit is 65 C; a higher chamber value stops with an error, and `S0` does nothing.

Settings (in `macros.cfg`, macro `M191`): `max_chamber` 65, `part_fan_speed` 0.5, `aux_fan_speed` 1.0, `extruder_preheat_temp` 150 (0 = off), `bed_assist_temp` 100 (0 = off, used only when the slicer sends no `BED_TEMP=`).

### 4.3 Z offset and first layer calibration

Tested on a ZR Ultra-S (hot Z, heat growth, trims and the guided run).

**The tool setter position (`WM_SETTER_PROBE_POSITION`, since 2.14.0)**

The offset calibration starts every touch from one saved position next to the tool setter, the two small metal blocks at the back right of the bed. It is the line `probe_position = (X, Y, Z, x_offset, y_offset)` in `saved_variables.cfg`. When it is wrong, the nozzle misses the blocks or hits them and the tool offsets come out wrong. Fluidd: **Tool Setter Position** (RPI Calibration). Touchscreen: Calibrate > **Tool setter position**.

![The right position: height, place, and how to compare](docs/img/tool-setter-pictures.png)

| Step | What happens |
|---|---|
| Start | homes if needed, picks up T0, goes to the saved position; the last part down with the touch sensor on, so the nozzle stops and stays up when it meets something |
| **Find automatically** (T0 only, about 5 min) | 1) top of the back block from above, 5 spots: the height is that top minus 0.5 mm, the middle of the 1 mm straight nozzle tip. 2) both blocks on both faces: X and Y. 3) the two ends of each block: the middle of their 6 mm width. One window shows saved, found, the block top, the touched widths and both middles |
| Wide search | only when the quick search fails, and only after you press Start in the window that says why: 10 mm to the left and in front of the saved position, three slow sweeps to the right and one to the back until the blocks are met, then the fine search again |
| **Save with middles** | X = middle of the back block, Y = middle of the right block, Z as found, and the two offsets that keep the calibration touching on those middles |
| **Save found** | the found X, Y, Z; the two offsets stay |
| After a save | **Test with T0** (the real calibration touch, about 3 min, saves nothing), **Run Offsets rapid**, **Restore old** (the line before is kept as `probe_position_backup`) |
| By hand | step buttons X, Y, Z of 1, 0.5, 0.1 and 0.05 mm, within 10 mm of the saved X and Y and not lower than 3 mm under the saved Z |

- Clean the T0 nozzle tip first and keep the bed clear, above all the back right corner. The wide search needs 10 mm of free room to the left of the toolhead (dock, parked tool heads); the setting is `variable_reach` in `[gcode_macro _WM_SETTER]`.
- The numbers behind it are settings of the same macro: `tip_half` 0.5 (half of the straight nozzle tip; a nozzle without a straight tip has not been tested), `width` 2.75 (a 2 mm block plus the tip, touched on both faces), `block_w` 5.95 (a 6 mm block with a rounded top, touched on both ends).
- The block ends repeat within about 0.3 mm (rounded edges), the faces within 0.05 mm. Up to about 2 mm from the middle of a block the calibration works the same.
- **False touches.** The load cell of the tool setter sometimes reports a touch without contact. The helper repeats touches that do not agree, and since 2.14.0 the offset calibration itself needs its touches to agree within 0.05 mm (it was 0.5, then 0.1) and tries 6 times. Most of these false touches are a broken read of the load cell board; its firmware V2 (section 4.1b) fixes that read. In the console this shows as `Probe samples exceed tolerance. Retrying...`; when 6 tries fail the calibration stops with `Probe samples exceed samples_tolerance`: run it again.

Tested on a ZR Ultra-S: quick search, wide search at 10 mm, block middles, both saves and the test with T0.

**What it is.** A tool changer has four nozzles, and each one sits at a slightly different place on the carriage. So that every tool prints where T0 prints, the printer needs, for each tool, how far its nozzle is from T0's nozzle in X, Y and Z (its tool offset). The full offset calibration measures all of it, in the right order, and saves it. Step 1 starts with the nozzle clean by hand, no tool setter check any more; the nozzle clean, Offsets rapid, hot Z offsets and nozzle heat growth each end with the heaters off, the tool parked and the motors off, and the next step homes again. You start it with **Full Offset Calibration** (`WM_FULL_OFFSET_CAL`): a window takes you through the three steps below, one after the other, and tells you before each one what to do (clean the nozzles, take the purged plastic off, ...). You can also run each step alone.

**Where to find it:** in Fluidd, macro category **RPI Calibration** (every macro there shows its real macro name); on the touchscreen, ZR Tools > **Calibrate**.

| Step | Fluidd (RPI Calibration) | Touchscreen (Calibrate) | Macro |
|---|---|---|---|
| All three, guided | Full Offset Calibration | Full offset calibration | `WM_FULL_OFFSET_CAL` |
| 1. X and Y offsets | Offsets Accurate | Offsets: accurate | `_WM_OFFSETS_ACCURATE` (hidden in Fluidd: it is step 1 of `WM_FULL_OFFSET_CAL`, or type it in the console) |
| 2. Z offsets, hot | Z Offsets Hot | Hot Z offsets | `WM_OFFSETS_Z_HOT` |
| 3. Nozzle heat growth | Nozzle Growth Calibration | Nozzle heat growth | `WM_NOZZLE_GROWTH_CAL` |
| Fine adjustment per tool | Z Trim Menu | Z trim | `WM_Z_TRIM_MENU` |
| Live Z of the tool on the carriage | Live Z Menu / Live Z Zero | Live Z adjust | `WM_LIVE_Z_MENU` / `_WM_LIVE_Z_ZERO` (hidden) |

**How it works, in short:** step 1 measures every nozzle on the nozzle gauge at the back of the bed (X and Y). Step 2 touches the bed centre with every nozzle while it is hot, T0 first and last as a check, and keeps only the Z difference to T0. Step 3 measures, once, how much a nozzle grows longer when it heats up, so a print at another temperature still starts at the right height. After that you print the first layer test and correct each tool with its trim. All values are saved on the printer (`saved_variables.cfg`) and used at every tool change.

**How the printer sets its Z height**

- **Every print:** `START_PRINT` heats T0 to 140 C, homes, wipes T0 (once more right before the mesh), and probes the bed mesh with T0. The nozzle itself touches the bed. Z zero for the print is where T0's nozzle touches the bed at 140 C.
- **Every tool change:** the printer applies the saved Z offset of the tool it picked up. T0 is the reference and is always 0.
- On top of the saved offset it adds, for the tool it picked up: its saved fine adjustment (Z trim), the correction for how much the nozzle grows when it is hot (when switched on), and the live Z adjust you made for that tool during this print (see below).
- So the height of a tool = saved Z offset + Z trim of the tool + heat growth + live Z adjust of the tool. Each part is kept per tool.

**Before you start:** a clean bed and clean nozzle tips (a blob of plastic reads as a longer nozzle), filament loaded in every tool head for step 1, all tool heads in their docks, nozzle heaters off. The bed may be warm.

| Step | Macro | What happens | Time |
|---|---|---|---|
| 1. X and Y offsets, clean nozzles (Offsets Accurate) | `_WM_OFFSETS_ACCURATE` (step 1 of `WM_FULL_OFFSET_CAL`) | each nozzle is purged at 220 C and wiped, you remove the purged plastic, every tool is measured on the nozzle gauge | about 25 min |
| 2. Z offset of every tool, hot (Z Offsets Hot) | `WM_OFFSETS_Z_HOT` | bed 60 C, each tool at 140 C, wiped, one touch that is not counted and then 5 counted touches at the bed centre, T0 first and again last as a check. Only the Z numbers are replaced | about 10 min |
| 3. Nozzle heat growth, one time (Nozzle Growth Calibration) | `WM_NOZZLE_GROWTH_CAL` | T0 touches at 250 C (bed centre), at 140 C (2 mm to the left) and at 250 C again (2 mm to the right), so no touch lands on the small blob the first one leaves. The nozzle is wiped (slow and fast) again and again while it cools, and once more down to 140 C before it is parked. The growth per degree is saved and the correction switches on, and a last window shows the value | about 12 min |
| After | first layer test print, then Z Trim Menu (`WM_Z_TRIM_MENU`) | print one square per tool head (ready-made OrcaSlicer project `Trim_Test_80x80.3mf` and STL files in [`first-layer-stl/`](first-layer-stl)), look at each square and correct with the trim window | |

- When a calibration stops with an error, all heaters and the fan go off and Z moves to 50 (only when Z is homed and nothing prints; the tool is not parked). If the filament was pulled back for the touches, it is pushed back first (when the nozzle is still hot).
- In `WM_FIRST_RUN_CAL` the heat growth is step 7 and the nozzle PID step 8 (F-332). When the heat growth fails, a window "Heat growth failed" says that steps 1 to 6 passed: **Save and Restart** keeps them, and after the restart a window "Continue First Run Calibration" offers to clean the nozzle, measure the heat growth again and run the nozzle PID.
- Nothing is saved, and the console says why, when the two T0 touches of step 2 (or the two hot touches of step 3) are more than 0.02 mm apart, a touch is missing, or a result is outside its limits. Clean the nozzles and run it again.
- While a nozzle or the bed heats or cools, the console writes a line every 30 s, for example `T0 at 201 C, waiting for 140 C`.
- The switch **Nozzle Heat Growth** (Fluidd, Outputs) turns the correction on and off; the measured value is kept. `WM_NOZZLE_GROWTH` shows the value.
- `WM_FIRST_RUN_CAL` (the one click calibration after an install) first opens a red warning window, F-331: make sure Extruder Setup (`WM_EXTRUDER_SETUP`) was done, because wrong tool head ids can damage the printer. While the printer has not recorded Extruder Setup as done, the window has a red Extruder Setup button (and Continue anyway); when it is recorded, the window says so in green and Continue opens the next window. That window is in the same style as the Bed PID and E-step windows: a start window (two short lines, **What it does**, Start, Cancel), a **please wait** window that shows the step ("Step 5 of 8") while it runs, and the result window. The order is: nozzle clean by hand, tool setter position, tool offsets (rapid), hot Z offsets, input shaper, bed PID, bed leveling, nozzle heat growth (`WM_NOZZLE_GROWTH_CAL`), nozzle PID (`WM_NOZZLE_FULL_PID`). It homes between the steps, and at the end the heaters are off, the tool is parked and the motors are off. The shaper, the PIDs and the mesh are saved by the one Save and Restart window at the end, which lists the value of each test (the bed mesh without values).
- The nozzle heats at the wipe position (where it can drip, not on the bed) in `RESUME` (and so endless spool), `G29`, `NOZZLE_PREPARE`, `POP`, `LOAD_FILAMENT`, `UNLOAD_FILAMENT` and the ACE grab. The helper macro `_WM_GO_WIPE` moves the head there and does nothing when it is already there. `LOAD_FILAMENT` and `UNLOAD_FILAMENT` also wipe after the move and park the head.

**The trim window (`WM_Z_TRIM_MENU`)**

- One trim per tool head (since 2.9.0 there is no trim for all tools any more: two values that add up were easy to set by mistake). Plus is further from the bed, minus is closer. Buttons from 0.01 to 0.1 mm, limit 0.3 mm either way.
- A printer that still has a trim for all tools from 2.8.0 gets it added to the trim of each tool once, at the first start after the update (`_WM_Z_TRIM_MIGRATE`, a console line says so). The print height does not change.
- How to read a square: a closed smooth surface where the lines just touch is good. Rough, see-through or with ridges between the lines is too close: use a plus trim. Lines that do not touch each other and lift easily is too far: use a minus trim.
- Correct each square with the trim of its tool. When every square is off the same way, give every tool the same change.
- Trims are saved on the printer and stay across tool changes and restarts.
- `WM_Z_TRIM_MENU` opens the Z trim window. In the console: `_WM_Z_TRIM` shows the values, `_WM_Z_TRIM T=1 Z=-0.02` sets one (the full value, not a step added to the last one). The macro has a leading `_` since F-162, so it is hidden in Fluidd; the old name `WM_Z_TRIM` gives "Unknown command".

**Live Z adjust during a print (per tool)**

- The Z+ / Z- buttons of Fluidd and the touchscreen's Fine Tuning page change only the tool on the carriage. Each tool keeps its own live adjust: when the print changes back to that tool, its adjust comes back with it (before 2.9.0 a tool change reset it).
- The touchscreen's print page and Fine Tuning page show the live adjust of the tool on the carriage, not the whole Z offset. The zero button sets only that live adjust to 0 (`_WM_LIVE_Z_ZERO`); tool offset, trim and heat growth stay.
- Every print starts with all live adjusts at 0.
- After the print (also after a cancel), when a tool has a live adjust, a window `WM_LIVE_Z_MENU` lists them: **Save all** adds each one to the Z trim of its tool, **Do not save** drops them. On the touchscreen the button is **Save Z Trim** on the print page.
- Klipper's own "save Z offset to probe / endstop" (`Z_OFFSET_APPLY_PROBE`, `Z_OFFSET_APPLY_ENDSTOP`, used by Fluidd and the touchscreen) would put the tool offset, trim and heat growth into the probe calibration. On this printer they open the same Save all / Do not save window instead.
- A heat growth correction follows a nozzle temperature that goes up during the print; a cooldown is not followed.

**When to do it again**

| What changed | Do again |
|---|---|
| A nozzle was changed, or a tool head was taken apart | steps 1 and 2, then the test print |
| A crash, or one tool prints too high or too low | step 2, then the test print |
| A different hotend or nozzle type | step 3, then the test print |
| Only the first layer feel is off | the test print and the trims |

Leave the Z offset in the slicer at 0, so only the printer adjusts Z. Saved in `saved_variables.cfg`: `t1_offset` to `t3_offset` (third number is Z), `wm_z_trim_t0` to `wm_z_trim_t3`, `wm_nozzle_growth`, `wm_nozzle_growth_meas`, `wm_z_ref_temp`. The live adjusts are not saved (they live for one print). Files: `rpi_calibration.cfg` (Z offset tools), `rpi_base.cfg` (switch pins), the driver `wm_virtual_pins.py`, `_OFFSET_SET` in `change_macros.cfg`, and `SET_GCODE_OFFSET` in `rpi_base.cfg` (and in `rpi_ace.cfg` with the ACE Pro panel) which hands Z adjusts to `_WM_LIVEZ_SGO`.

### 4.4 Unload menu, pause guard and chamber light

- **`WM_UNLOAD_MENU`** (Fluidd and the touchscreen): pick one tool or all tools, confirm, and the filament is unloaded at the tool's saved temperature. With an ACE Pro it uses `ACE_WM_UNLOAD`, without one `_ZR_RETRACT`. Tools go one after the other, a tool with nothing loaded is skipped, and it refuses while a print runs or is paused. `_WM_UNLOAD_STOP` (the window's Stop button) drops the rest of the list.
- **Filament change in one go (2.50.0, F-341):** the Unload window (Fluidd and the touchscreen Unload page, which now fits on one screen) has the choice **Unload only** / **Unload, then load new** (the picked one is green); the button then says **Change selected tools**. Each tool is unloaded without being parked and keeps its heater on, then waits at the purge location with the window *T1: swap the filament* (no ACE: pull the old filament out, push the new one in; with an ACE Pro: *swap the spool in ACE slot 1*, then **Load**). Material buttons PLA 220 / PETG 240 / ABS 260 / Same save the new material for the tool. Without an ACE, **auto load on** loads the new filament as soon as the head sensor sees it; **auto load off** waits for the **Load** button (green only when the sensor sees filament). The normal insert then purges 100 mm at the higher of the old and new temperatures, wipes, cools and parks once: no second pick-up, no second heat-up. In a list the next tool pre-heats in its dock (**Next: T2** / **Stop the list**). Waiting: after 5 minutes the nozzle goes down to 150 C, after 10 minutes the heater goes off (**Heat again**). **Cancel** turns the heater off and parks the tool. During a paused print the print's tool stays on the carriage. Macros `_WM_CHANGE*`, `_wm_change_watch`, `_WM_UNLOAD_MODE`, `_WM_LOAD_CHANGENOW` (`rpi_base.cfg`); `_ZR_RETRACT` (`zr_tools.cfg`) and the ACE unload (`panel/config/rpi_ace.cfg`) skip the park for the tool being changed.
- **Load and unload windows (2.50.0, B-116):** a load of a tool whose head sensor still sees filament no longer skips it silently: the window *Load: T1 still has filament* offers **Change it now** (the filament change above), **Check again** (after you pulled it out), **Skip T1** or **Cancel load**; the rest of the list waits. Without an ACE, the end of an unload opens *Unload T1: pull the filament out* for each tool that still has filament in its head; it closes by itself when the head sensor is clear. All load and unload messages count the tools T1 to T4.
- **Filament tip by material (2.27.0, F-223):** every unload forms the tip with a recipe chosen by the material saved for the toolhead (Edit filament): PLA family, PETG and ABS each have their own line in the table `tip_recipes` of `_WM_LOAD_SETTINGS` (zr_tools.cfg); every other material and a toolhead with no material saved use the PETG recipe (`tip_default`). The console says which recipe ran. Tested on PLA, PETG and ABS. Since 2.47.3 (F-334) the PLA recipe also holds the full temperature for 15 s before the snap (`soak_s`, the same setting ABS uses), so a PLA unload from a cold head comes out. Since 2.50.2 (F-346) every recipe has **no back and forth cooling moves** (`cool_moves` 0: on the WonderMaker hotend they squashed the soft end into a blob that stuck at the ACE and the gears), a 29 mm snap and a 50 mm final pull; on an ACE unload (`ACE_WM_UNLOAD`) the recipe's `ace_follow: 1` makes the ACE Pro pull back together with the extruder during the snap and the pull (`ACE_ROLLBACK_ASSIST`, at most `tip_ace_speed` 45 mm/s), so it never holds the filament against them. Optional `cool_speed_last` slows the cooling moves down step by step for a recipe that uses them. Since 2.50.7 (F-347) the PLA recipe pulls the tip out slowly, 100 mm at 5 mm/s (was 50 mm at 60 mm/s): a fast pull left the filament stuck in the head after the tip (B-128).
- **Pause and resume guards:** a second `PAUSE` while the print is already paused does nothing and says so, `RESUME` outside a pause says "Nothing to resume", and the tool map of the print is kept for the resume.
- **Purge while paused (2.23.0, F-203) and Resume with T* (F-204):** `WM_PURGE_MENU` purges the tool on the carriage while the print is paused. **Resume with T\*** (a different tool than the one that paused) first opens a confirmation page, so a stray tap cannot start a tool change. Macros `_WM_PURGE`, `_WM_PURGE_DONE`, `_WM_RTOOL_CONFIRM` in `rpi_base.cfg`.
- **Other windows you start from Fluidd or the touchscreen** (each opens its own window with Start and Cancel):

  | Macro | What it does |
|---|---|
  | `WM_LOAD_MENU` | load one or more tools (with or without an ACE Pro), also while a print is paused |
  | `WM_PURGE_MENU` | purge filament: pick the tool, temperature, speed and amount |
  | `WM_NOZZLE_CLEAN` | clean the nozzles by hand with a brush at 240 C (all tools or the ones you pick); each nozzle is then cooled with the part fan to 140 C |
  | `WM_NOZZLE_CHANGE` | releases the tool heads so you can change nozzles; Done turns the tool change check back on and offers the nozzle type window |
  | `WM_BED_SOAK_MENU` | bed warp wait on or off, and the bed measurement (section 4.8) |
  | `WM_PROBE_CALIBRATE` | warms the bed, then WonderMaker's PROBE_CALIBRATE; you finish with `TESTZ` / `ACCEPT` |
  | `WM_SCREWS_CAL` | heats, wipes, then probes the four bed screws and says how far to turn each one; run it again until every screw says 00:00 |
  | `WM_BED_LEVELING` | heats, wipes, probes the whole bed mesh and saves it; since 2.50.0 (F-343) it and `WM_SCREWS_CAL` show a *please wait* window, and a failed probe point turns every heater and the fan off at once, lowers the bed to Z 50 and opens *Bed Leveling: stopped* (before, the bed and nozzle stayed hot until the idle timeout) |
  | `ACE_WM_STOP` | ACE Pro: stops any feed or pull that the ACE macros started |
- **Start purge (2.23.0, F-190, F-206):** every toolhead the print uses draws its own purge line at the start. The Fluidd switch `Purge_Line_Every_Toolhead` (ON = every used head, OFF = only the first tool) chooses. Since 2.47.3 (F-333) every toolhead the print uses is heated to 140 C at the same moment (no wait) just before the purge lines, so the heads are half ready when their line comes; each head except the last is turned off after its own purge, and a head with no filament is turned off too.
- **Purge line beside the real first layer (2.40.0, F-300):** the start purge line is placed beside the first layer that the G-code file really prints (parts, brim, skirt, prime tower), not beside the object outlines, so a wide brim is never printed over it. Order of sides: in front, left, right, behind, each `purge_margin` clear of the first layer and inside the bed mesh area. A part that fills the bed leaves no room: with every head drawing its own line, each head pushes the same purge amount at the purge location and retracts; otherwise the line is skipped. The reader is the Klipper driver `wm_print_info.py` (copied to Klipper's extras by the installer and the update).
- **Purge lines in one straight row (2.50.0, F-342):** when no side of the first layer has room for the lines stacked one behind the other (25 mm + 6 mm per extra head), the lines of all heads go one after the other in one straight row (needs only 25 mm; 10 mm gap, `row_gap`), on the first side with room (front, left, right, behind) and inside the bed mesh area. A row longer than that side gets shorter lines (not under `row_min_line`, 25 mm), the missing millimetres pushed at the purge location first. Only when not even the row fits does each head push at the purge location as before. Settings in `_WM_PURGE_SETTINGS`.
- **Start-up safety check:** if an interrupted filament insert left the grip check off, it is switched on again 8 s after Klipper starts, with a message.
- **Chamber light:** with a WonderMaker screen board the light is the Moonraker power device `chamber_light`. The Fluidd Toolheads card, the Light buttons on the touchscreen and `WM_CHAMBER_LIGHT STATE=on|off|toggle` all switch it and always show the same state. A print turns it on at its start. Set up by `./installer.sh --light` (an install and `--update` do it too). The screen board announces its light some minutes after an install, so the installer also adds `wm-light.path`: it watches `rpi_chamber_light.json` and runs `./installer.sh --light --yes` by itself when it appears (log `~/wm-light.log`). Since 2.21.1 that run restarts Klipper only when a config file changed, and never during a macro, a print or with a heater on (it then says so in the log and the macro starts with the next restart); before, it restarted Klipper every time and cut loads and unloads short.

### 4.5 Filament sensors of the docked tools, and the load queue

- WonderMaker's tool change switches the head filament sensors of the three docked tools off (right during a print: a docked tool must not pause it), but nothing switched them on again. Filament pushed by hand into a docked tool did not start its load.
- `rpi-cfg/rpi_base.cfg`, part `rpi_head_sensors.cfg` (`WM_HEAD_SENSOR_WATCH`, every 2 s) switches them on again whenever no print runs or is paused, no tool change runs, the ACE Pro macros are idle and Klipper is not busy. During a print or a pause nothing changes.
- **Queue:** Klipper drops a filament insert that happens while it is busy (for example while another tool loads). Each tool's `insert_gcode` now first marks "Klipper started this load" (`_WM_HEAD_MARK`). A tool that got filament without a mark is queued and loaded when the printer is idle, one after the other, in the order they were put in (console: "Filament inserted in T2 while the printer was busy", then "Loading T2 now").

### 4.6 Speed test (Auto Speed) with a Save window

- `WM_AUTO_SPEED` finds the highest acceleration and speed of X and Y without lost steps. It uses [klipper_auto_speed](https://github.com/Anonoei/klipper_auto_speed) by Anonoei (MIT), shipped in `factory/<model>/klipper/klippy/extras/` with three changes for this printer: the test stays in the zone X 10-290, Y 10-280 (the tool docks are above), the speed limits are put back after every test, and the last result is kept (also after a restart) for the Save window.
- **It needs a calibrated input shaper.** Without one the tool head shakes more and loses steps much earlier (tested: speed 390 without, 700 with the shaper). Without a shaper the window **Input shaper first** offers **Calibrate input shaper** (`WM_VIBRATION_COMP`, then Klipper restarts) and the speed test window opens again by itself afterwards.
- It takes about 5 to 20 minutes, is loud, and only the emergency stop ends it. The bed must be empty and all heaters off. T0 is taken when the carriage is empty.
- At the end the **Speed test result** window shows what was found, the 80 percent values, the limit of your input shaper for clean prints, and your values now:
  - **Check first** runs a fast pattern 50 times with the values to be saved and checks for lost steps (`_WM_AUTO_SPEED_VALIDATE`, about 5 min). The window comes back with passed or FAILED.
  - **Save** writes `max_accel` and `max_velocity` into `[printer]` of `printer.cfg` (a copy is kept as `printer.cfg.wm-before-autospeed-<time>`, only those two lines change, above the SAVE_CONFIG block), then offers **Restart Klipper now**. The acceleration saved is never higher than your input shaper allows (Klipper's own `find_shaper_max_accel`). Refused while a print runs.
  - **Do not save** changes nothing. `_WM_AUTO_SPEED_RESULT` opens the window again later.
- A result measured without input shaper cannot be saved.
- Needs the gcode shell command extension (the Save script `wm-tools/wm_speed_limits.py`); removing the extension takes `rpi_nozzle.cfg` (which holds the speed test) out too.
- Your slicer speeds must be high enough to use a higher `max_velocity`.

### 4.7 Faster homing and tool changes, idle timeout

- X and Y home at 80 mm/s (was 50). During a print `z_rise` does nothing (a print has its own Z clearance; it asked the endstops at every dock move, about 0.3 s each). The wait before the tool unlocks is 0.3 s (was 1 s), and the carriage backs off the dock at 12000 mm/min. Z speeds are unchanged (a faster Z tripped the Z stall detection).
- `G28 X Z`, `G28 Y Z` and `G28 X Y Z` now home the axes named (before, they homed nothing).
- **Idle timeout:** during a paused print only the nozzle heaters go off; the bed (keeps the part stuck), the chamber and the motors (keep the position, so RESUME still works) stay on. Outside a pause it turns off all heaters and the motors.
- Since 2.10.0 these lived in `rpi-cfg/rpi_homing.cfg`; since 2.16.0 they are part of `rpi-cfg/rpi_base.cfg` (the old file is moved to `~/ultra-backup` by the update). printer.cfg keeps only the hardware settings and the `homing_speed`). A Pi that is already installed gets the file with the update; the printer.cfg merge (it asks first) takes the old sections out of `printer.cfg`, and the doctor reports them while both are there.

### 4.8 Bed warp wait before the bed mesh (2.11.0)

When the bed heats, the plate keeps bending for a while after the thermistor reads the target. A mesh taken too early measures a shape the bed does not keep, and the first layer is uneven. Measured on a ZR Ultra-S at 60 C: the bed shape changes 0.024 to 0.046 mm, about 76 to 80 percent of it is done when the bed reaches the target, and nothing is measurable after about 6 minutes.

- **The wait** (in `rpi-cfg/rpi_base.cfg` since 2.16.0, before that `rpi_bed_soak.cfg`; two lines in `START_PRINT`): after `M190`, before the wipe and the mesh, `START_PRINT` waits 2 s per degree of the target (110 s at 55 C, 120 s at 60 C), with a line every 15 s. A bed that was already warm waits only for the missing degrees; a bed at its target does not wait. Tested in a print on a ZR Ultra-S.
- **On or off:** the switch `Bed_Warp_Stabilisation` (Fluidd Outputs, the Bed warp switch of the Toolheads card of the Fluidd panel, the Bed warp button on the touchscreen's ZR Tools page, `WM_BED_SOAK ENABLE=0|1`). On by default, kept after a restart.
- **Measured waits:** `WM_BED_WARP_MEASURE [BED=60]` (window Start / Cancel; button "Measure Bed Warp") heats the bed and touches 5 spots every about 25 s for 20 to 25 minutes, then saves the wait for that bed temperature by itself (`wm_bed_soak_t60`). Prints at that temperature use it; other temperatures use the nearest measured one, scaled, never under 2 s per degree. `WM_BED_SOAK FORGET=1` forgets them. *The saving part is new and not yet run on a printer; the measurement itself was run twice.*
- **Settings:** `_WM_BED_SOAK_PARAMS` at the top of its part in `rpi_base.cfg` (multiplier, warm-bed fraction, message interval, ...), like `_START_END_PARAMS` on the Creality K1.
- **Update from 2.10.0:** the file comes with the update; the two `START_PRINT` lines are added to WonderMaker's `macros.cfg` by the macro patch list (only while those lines are still the factory text). Without the wait macros (an old Pi without `rpi_base.cfg`) the lines do nothing.

### 4.9 E-step calibration, `WM_ESTEP_CAL` (2.24.0)

Checks and corrects the `rotation_distance` (the e-step) of one tool. In Fluidd or KlipperScreen (Calibration, Tool offsets, "E-step calibration") press `WM_ESTEP_CAL`, pick tool 1 to 4 and follow the windows:

1. The printer picks the tool up if none is on the carriage, homes what is not homed and goes to X150 Y10 Z150. Take the tube off, put loose filament in the inlet, feed assist off.
2. Heat the nozzle to 220 C (a live "Heating..." page opens the next page by itself). Insert filament feeds 100 mm fast and checks the head filament sensor.
3. Mark the filament 120 mm above the inlet, press Extrude 100 mm. It runs slowly (1 mm/s, about 100 s).
4. Enter how many mm the mark is above the inlet with the step buttons (-5 to +5). Console: `_WM_ESTEP_SET MEAS=17.3`. "Run again" repeats the extrusion.
5. Save: new = old x (120 - measured) / 100. Refused if the moved length is outside 60 to 140 mm or the new value is more than 30 percent away from the old one. The helper `wm_estep.py` writes the line in `printer.cfg` (the old value stays as a comment, a backup is made first, the SAVE_CONFIG block is not touched), pulls the filament back 150 mm, asks you to take it out, wipes, parks and restarts Klipper.

Every page has Park tool and Cancel (nothing saved, nozzle off, tool parked, motors off); an abandoned run ends after 15 minutes. It refuses to start during a print. While it runs, the head sensor watcher counts it as busy, so pushing filament in by hand does not start the automatic load. The macros live at the end of `rpi-cfg/rpi_nozzle.cfg` (it needs the shell command extension), the helper is `scripts/wm_estep.py` (installed to `~/printer_data/wm-tools/`). The pictures are in `zr_tools/wm_images/` for KlipperScreen; the Fluidd pictures and the two Fluidd changes (one big picture, macro category) are in `docs/estep/`.

## 5. Fluidd (web panel and ZR Tools)

Fluidd is the web page you use to control the printer from a phone or computer: open `http://<pi address>/` (see 3.5). The installer puts WonderMaker's Fluidd on the Pi, and adds the **Toolheads** panel (and the ACE Pro parts, if you add one). Update it later with `./installer.sh --update`.

**Without an ACE Pro** (the default):

![Fluidd without an ACE Pro](docs/img/fluidd-without-acepro.png)

**With an ACE Pro** (the same Fluidd build from `panel/fluidd/`; the ACE Pro driver comes from `panel/` too: answer yes to the ACE Pro question, or run `./installer.sh --update --acepro on`, and the ACE section appears in the Toolheads card):

![Fluidd with an ACE Pro](docs/img/fluidd-with-acepro.png)

**ACE Pro or ACE 2 Pro?** The ACE driver is for the first-generation **ACE Pro** (USB). The **ACE 2 Pro** talks RS-485 and needs Anycubic's own USB-to-RS485 signal cable; it is **not tested** on this printer. What is known so far (cable, driver, installer) is in [ACE 2 Pro: what is known](panel/README.md#22-which-ace-do-you-have) in the panel repo.

Full dashboard without an ACE Pro:

![Fluidd dashboard without an ACE Pro](docs/img/fluidd-dashboard-no-ace.png)

![Toolheads card](docs/img/fluidd-toolheads-card.png)

The Fluidd build in `panel/fluidd/` (since 2.48.0 part of this repository) adds the Toolheads card and the **Choose toolheads** window at print start, shown only when a colour or material does not match. The card has:

- the four toolheads (status, colour, material, temperature) and under each the lights of its **Tangle** (the sensor at the hub: it fires when the filament is pulled tight), **Head** (filament in the toolhead) and **Dock** sensors; below them the carriage's **Tool lock** and **Lock motor home** lights;
- an **Unload Menu** button (the window to unload one toolhead or all of them; locked while a print runs);
- chamber (temperature and target), air filter, chamber light, doors;
- with an ACE Pro: the ACE status line, dryer with presets, **Auto load**;
- the **Endless spool** section (panel 1.12.0): on/off, **Swap automatically**, **Swap on a tangle**, the ACE spools (filament or empty), a circle of the four toolheads and who takes over for whom when one runs out or tangles (same material and colour, sets of 2 to 4); a **Fixed** button under a toolhead that tangled;
- switches: **ACE Pro**, **Bed warp wait** (section 4.8), **Nozzle heat growth** (section 4.3), each shown only when the printer has it;
- **Tool changes** in total and per toolhead, with the print time of each toolhead on the carriage;
- a **versions line**: the installed Pi, Screen and Panel versions (from Moonraker), **Update now** (runs the one installer update, `wm_ultra_vanilla_klipper`) and **Check update** next to it (asks GitHub again, F-336). The old Touchscreen line (board CPU and free memory) is gone since panel 1.24;
- **Print with colours**.

**Macro categories in Fluidd** (set by the Fluidd panel's installer; every category has its own colour, every macro in it the same colour; a macro you moved or recoloured yourself is left alone):

| Category | What is in it |
|---|---|
| RPI Calibration | every calibration of this installer (real macro names): First Run Calibration, Extruder Setup, Full Offset Calibration, Offsets Rapid, Tool Setter Position, Z Offsets Hot, Probe Calibrate, Nozzle Growth, Z Trim menu, Live Z menu, Bed Leveling, Bed Screws, Bed PID, **Chamber PID** (Ultra-S, 2.49.0), Nozzle PID, Input Shaper, Bed Warp Wait, Measure Bed Warp, Speed Test, E-step, Calibration Help |
| WM Factory Calibration | WonderMaker's own calibration macros (`G29`, `RAPID_MODE`, `CALIBRATE_*`, `SAVE_T_*` ...) |
| WM Ultra Tool Change | `T0`..`T3`, `LOCK`, `UNLOCK`, `PARK_CURRENT_TOOL` ... |
| WM Ultra Filament | `LOAD_FILAMENT`, `UNLOAD_FILAMENT`, `WIPE_NOZZLE` ..., Unload Menu, Load Menu, Purge Menu, Nozzle Clean |
| ZR Tools | `ZR_*`, Nozzle Change, Chamber Light |
| WM Ultra Print | `START_PRINT`, `PRINT_END`, `PAUSE`, `RESUME`, `CANCEL_PRINT` ... |
| AcePro | `ACE_*`, endless spool, tool map, counters (with the ACE Pro add-on; without an ACE Pro the tool map goes to WM Ultra Print, 2.50.8) |
| Shake&Tune | the Klippain Shake&Tune macros (`AXES_SHAPER_CALIBRATION`, `COMPARE_BELTS_RESPONSES` ...) |
| WM Ultra Tests | WonderMaker's `TEST_*` macros |
| Timelapse | the timelapse macros |

Fans in Fluidd: the main board fan is called **MCU Fan** (`[controller_fan MCU_fan]`, 2.11.0; before: Motherboard Fan).

![Toolhead dialog](docs/img/fluidd-toolhead-dialog.png)
*Toolhead dialog: colour, material, ACE feeder and the endless-spool chain (demo data).*

![Tool change in progress](docs/img/fluidd-tool-change-progress.png)
*The card shows a progress bar while a tool change runs (demo data).*

![Choose toolheads](docs/img/fluidd-choose-toolheads.png)

Without an Anycubic ACE Pro the ACE parts stay hidden. If you add one later, run `./installer.sh --update --acepro on`.

### Install the OrcaSlicer plugin (optional, works without an ACE Pro)

> **The plugin has its own repository now:** [ducati1198/wm-orca-slicer-plugin](https://github.com/ducati1198/wm-orca-slicer-plugin). It is one file, `wm_device.py`, and needs OrcaSlicer **2.5.2 or newer** (the first version with the plugin system). The old `orca_plugin/` folder of the Fluidd panel repository is gone.

It adds two things to OrcaSlicer (checked on macOS; on Windows connecting and the saved printer address were checked; Linux is not tried):

- **A WM Device tab** next to Prepare and Preview: live status of the printer (camera, progress, the four toolheads with colour and material, temperatures, fans, move and control buttons), temperature trends, the endless spool switches, start / pause / resume / cancel, the printer's files, the last 25 prints with totals, and its messages. It can also be installed from **Orca Cloud** (see the plugin README). It talks to Moonraker, so it works with this Pi and with a factory printer.
- **WM Tool Map**, a step of the slicing pipeline: after you slice, a window asks which toolhead (T0 to T3) prints each filament, and the choice is written at the top of the G-code, so the print needs no popup at start. **Cancel** there stops the export, so a cancelled job cannot start by mistake.

**On the Pi (once):** the plugin calls macros of the ZR Tools (`WM_SET_TOOL_MAP`, `_ZR_SET_TOOL_INFO`, `WM_CHAMBER_LIGHT`, `WM_UNLOAD_MENU`), the endless spool macros (`_WM_ENDLESS_SET`, `_WM_ENDLESS_CONTINUE`) and, with an ACE Pro, `ACE_SET_TOOL_MAP`; all of them come with this installer, so a normal install or update is enough. Moonraker must answer on port 7125 (the default).

**In OrcaSlicer (once):**

1. Download [`wm_device.py`](https://github.com/ducati1198/wm-orca-slicer-plugin) from the plugin repository (keep the `.py` name).
2. Open **File → Plugins**, press **Install local plugin** and pick the file.
3. Tick **Activate** for WM Device and approve the permission dialog (network access to your printer).
4. A **WM Device** tab appears. Type your Pi's address (for example `192.168.0.50`) and press **Connect**. For a new printer, close and reopen Orca once, approve the dialog and connect again.
5. For the toolhead choice: switch Orca to **Advanced** mode, open your **Process** settings → **Others** → **Slicing Pipeline Plugin**, add **WM Tool Map** and save the process preset (once per process preset you print with).

**Update:** download the new `wm_device.py` and install it again, pressing **Overwrite** (do not remove the old one first: your saved printer list lives in the plugin's data folder). If you choose toolheads in Fluidd's **Choose toolheads** window for the same file, the Fluidd choice wins. Full guide and troubleshooting: the [plugin README](https://github.com/ducati1198/wm-orca-slicer-plugin).

## 6. The touchscreen: ZR Tools on KlipperScreen

The touchscreen is part of the install. The original WonderMaker screen board runs KlipperScreen with the **ZR Tools** pages, and the installer sets it up for you: the install asks **"Set up the touchscreen board now?"** (default yes), then the board's address and user; the board's password is asked once and never stored. Skipped it? Run `./installer.sh --screen-board t13dp@<board-ip>` any time (wiring and the board's own steps are in [section 7](#7-set-up-the-wondermaker-screen-board-the-touchscreen)).

The Pi itself does not run KlipperScreen (since 2.27.0): the Pi gets the ZR Tools macros the screen needs, and a KlipperScreen found on a Pi by an older install is removed by the update (its settings file is copied first).

> **Tested on the WonderMaker screen board.**

| Option | Meaning |
|---|---|
| `--screen-board user@host` | install or repair the touchscreen on the screen board over ssh |
| `--screen on\|off\|macros` | what the Pi installs: `macros` (the default, and what `on` means now) puts only the ZR Tools macros in `printer.cfg`; `off` installs nothing |
| `--screen-layout tabs\|grid` | `tabs` (default): big touch buttons with bottom tabs. `grid`: cards on a home page |

On the board the installer installs [KlipperScreen](https://github.com/KlipperScreen/KlipperScreen) pinned to one tested version (so a later upstream change cannot break it) and copies the ZR Tools panel into it. The default size is **Comfortable** (big touch buttons); on the Settings page you can pick Compact, or Auto.

**Screen sizes and orientation.** ZR Tools adapts to the size and to wide or tall screens. The sizes it is built for:

| Screen | Wide (horizontal) | Tall (vertical) | Auto size picks |
|---|---|---|---|
| 5 inch | 800x480 | 480x800 | Compact |
| 7 inch | 1024x600 | 600x1024 | Comfortable |
| 7 inch | 800x480 | 480x800 | Compact |

Other sizes are scaled from the real pixel size: buttons, text and colour dots shrink or grow with the screen (never below 75% or above 150% of the sizes above, so 800x480 and 1024x600 look exactly as before). Two more cases:

- **Tiny screens** (short side 400 px or less, such as 3.5 or 4 inch at 480x320 or 480x272): the tab bar keeps five tabs at most, because Calibrate moves into **More**.
- **Wide screens** (1280x800 and up, 9 to 10 inch): the hub and Calibrate pages show 4 tiles per row instead of 3.

Auto uses Compact when the short side is 520 px or less, or the long side is 900 px or less. On a tall screen the four toolhead cards sit 2 x 2 instead of in a row, the toolhead page puts the spool card on top as a strip, the tool mapping uses short labels (`T0 ->`, `1` to `4`), and the bottom tabs use short names (Heads, Calib.) when the width is tight. Tall or wide is read from the screen size, so it follows the rotation you set in the operating system (see **Rotation** below). `--screen-test` shows the size, Auto's pick and whether the screen is wide or tall.


**ZR Tools pages:** Toolheads (select, heat, load, unload, purge, colour, material; tap a toolhead card to open its filament page), **Move** (Home all, Home XY, Home Z, Motors off, X/Y arrows, Z up and down, step 0.1 / 1 / 10 / 50 mm, live coordinates, and **Go to position** with a number pad for X, Y and Z), Climate (chamber, air filter), **Calibration & Tools** (the Calibrate tab; only the macros that exist on your printer are shown, in six groups: **First run & setup** (First Run Calibration, Extruder Setup), **Tool offsets** (Offsets rapid, tool setter position, Offsets accurate, full offset calibration, Z offsets hot, Z trim, Live Z, nozzle heat growth, E-step), **Bed** (bed leveling, probe calibrate, bed screws, bed warp wait, Bed PID), **Nozzle** (nozzle PID, nozzle type, nozzle change, wipe, nozzle clean), **Machine** (Home all, park tool, motors off, input shaper, and on an Ultra-S **Chamber PID**, 2.49.0) and **Grippers** (unlock, lock)), **ACE Pro** (only when an ACE Pro is present: slots, load/unload, feed assist, dryer presets, endless spool), More (collision detection settings, **read-only**; timelapse; restart; system page with Pi temperature, power flags, can0, Klipper state, the Fluidd address (the one entered under Pi address) and a backup button) and Settings. Fan, Z offset, pressure advance and camera use KlipperScreen's own pages. The emergency stop is KlipperScreen's own button, shown while printing.

**Since 2.50.4 (screen S1.5.14):** a screen board that was only updated gets the nozzles boot picture at its next update, also when its old update script did not know the step (B-120).

**Since 2.50.3 (screen S1.5.13):** a screen board update started from a terminal ends cleanly; before, it could print a syntax error after *Updated* (B-119).

**Since 2.50.2 (screen S1.5.12):** clean filament tips with the ACE Pro: no back and forth cooling moves, and the ACE pulls back together with the extruder during the snap and the final pull of an unload (F-346, section 4.4); a screen board that was only updated (not reinstalled) gets the nozzles boot picture at its next update, once (F-344d).

**Since 2.50.1 (screen S1.5.11):** while the screen board starts it shows the Vanilla Klipper nozzles picture instead of the WonderMaker logo; the install saves the factory picture first and **Uninstall KlipperScreen** puts it back (F-344, [The boot picture](#the-boot-picture-2501)).

**Since 2.50.0 (screen S1.5.10):** the Unload page fits on one screen: four tool cards, then **Unload only** / **Unload, then load new** (picked = green) and the blue **Unload selected tools** / **Change selected tools** button (F-341, filament change in one go, section 4.4).

**Since 2.49.0 (screen S1.5.9):** Calibration & Tools > Machine has a **Chamber PID** tile on an Ultra-S (`WM_CHAMBER_PID`, windows like Bed PID), and the chamber's PID result can be saved (F-338, F-339).

**Since 2.48.0:** the Fluidd panel and the ACE Pro driver are part of this repository (`panel/`); one Update entry updates the Pi, the screen and the panel.

**Since 2.47.x (screen S1.5.4 to S1.5.8):** the screen boards update again with the Pi (B-111, B-112, B-113), and a pause or tangle no longer opens KlipperScreen's own Extrude page (`auto_open_extrude: False`, F-337).

**Since 2.46.0:** macro windows show red and green lines on the touchscreen too (First Run Calibration warning, F-331).

**Since 2.39.8:** the Spoolman add-on installs its own service (before, without a terminal the service question was skipped and Moonraker could not connect). The backup of `saved_variables.cfg` looks again, 3 times 2 seconds apart, before it skips an unfinished file. The Z and extruder stall sensor still shuts Klipper down on a stall but no longer writes a Python error after it.

**Since 2.39.7:** the config check of the update no longer warns about a fan on a Pi pin such as `pin: rpi:gpio17`. The chamber light macro `WM_CHAMBER_LIGHT` lives in its own file `rpi_light.cfg`, so the light step never writes `rpi_pi.cfg`; on an older install the macro is moved out of `rpi_pi.cfg` once (a copy of `rpi_pi.cfg` is kept in `config/backup`).

**Since 2.39.6:** when the ACE loses its power and comes back, feed assist is switched on again by itself and the console says so; before, it stayed off and nothing was shown (the fix is in the panel's `config/rpi_ace.cfg`, see the [changelog](CHANGELOG.md#2396)).

**Since 2.39.5:** a section you add to `rpi_pi.cfg` by hand (for example a fan for the Pi) stays when the installer writes the file again; before, the next `--light`, `--pi-sensors` or update dropped it (see the [changelog](CHANGELOG.md#2395)).

**Since 2.39.4:** First Run Calibration asks how the tool setter position is found, *Automatic* (as before) or *Manual* (move the nozzle with the buttons, Save, then Continue goes on with step 2 or Stop calibration ends it), and its "please wait" window no longer closes during step 1 (see the [changelog](CHANGELOG.md#2394)).

**Since 2.39.3:** `git pull && ./installer.sh --update` no longer updates twice: when Fluidd's automatic update has just installed the same version, your update says so and stops instead of restarting Klipper a second time.

**Since 2.39.2:** the update tells you why the Fluidd panel was not updated (for example you changed files in the panel folder, `~/wm-ultra-fluidd-acepro-panel` before 2.48.0 and `~/wm_ultra_vanilla_klipper/panel` since: it names them and says to run `git stash` there, then `./installer.sh --update` again), ends with a warning instead of a plain "Update finished" when something needs your attention, and no longer lists a screen board as "not the Pi release" before it has been updated.

**Since 2.40.0:** the touchscreen shows the ZR Tools Print view while a print runs (Pause switches to Resume, Resume tool while paused, ZR Z tune page, the Klipper menu one tap away) and every button lights up when pressed; the ABS unload tip soaks the nozzle first; the start purge line is placed beside the real first layer, brim included (see the [changelog](CHANGELOG.md#2400)).

**Since 2.43.0 (screen S1.5.3):** with Klipper off, the screen of a screen board has a **System** button next to Retry: it opens the System page (Uninstall KlipperScreen, Rescue, Factory software, Reboot screen), so you can go back to the factory software without Klipper. **Uninstall KlipperScreen** now also puts back what the installer changed on the board: the packages it added (also the ones an earlier install added, found by comparing with the package list of the factory image; a package of the factory image is never removed), the apt sources, the time zone, the time sync setting, the hosts line, the Pi updater key in `authorized_keys`, and the downloaded installer folder. Your own ssh keys and the factory Klipper, Moonraker, Fluidd, timelapse and crowsnest are not touched. A board installed by an older version has no record of its original state, so its packages, time zone and hosts stay as they are.

**Since 2.42.0:** the print page of the touchscreen has an **Exclude** button (drop one object from the running print; it needs Label objects in the slicer). After a print is cancelled the Save all / Do not save window for the live Z adjust now opens too. The bed screw check shows its result on the touchscreen: each screw red with the turn and amount (CW or CCW, minutes) when it is more than 5 minutes off, green when good, and All level when all four are good; Run again goes straight to the check and the printer is not homed again when it is already homed. The XY move between the screws is faster (`speed: 150` in `[screws_tilt_adjust]`; add it to your own `printer.cfg` if the Pi was installed before).

**Since 2.41.0:** putting filament into any toolhead (with or without the ACE Pro) now loads it the same way, at the temperature saved for that tool (Edit filament), and stops if no filament arrives; the Fluidd switch `Auto_Filament_Load` (Outputs) turns the automatic load off. The ACE grab heats once to that saved temperature, an empty ACE slot no longer shows a false "USB link dropped", and a filament runout pauses the print about 1 second after the sensor (it was about 3 seconds). The start windows of the offset calibrations (Offsets rapid, Offsets accurate, Full offset calibration, First Run Calibration) now have two buttons: Start, which stops a run when a tool's offset moved more than the limit (0.2 mm, or 3 mm in First Run Calibration), and Start, no shift check, which saves every new offset (use it after a nozzle change); each button has one line of text under it.

**Since 2.40.1:** a screen board that is updated from an older version now gets the ZR Tools Print file (`zr_print.py`) at once; before, the board's own older update script skipped it and the Print view stayed old until a second update (see the [changelog](CHANGELOG.md#2401)).

**Since 2.50.7 (F-348): tool names are T0 to T3 everywhere**, as in Klipper and the slicer G-code: console messages, macro windows, the touchscreen ZR Tools pages and the Fluidd Toolheads card (for example *Unload started: T1*, *Changing tool: T0 to T2*, card title *T1*). Before, most of them counted 1 to 4. Macro parameters (`T=0` to `T=3`) and saved variables did not change. The slicer's filament numbers (Filament 1 to 4 in Orca) stay as the slicer shows them.

**Since 2.50.8 (F-351): endless spool without an ACE Pro.** Endless spool does not need an ACE Pro: when a toolhead runs out, another toolhead with the same material and colour takes over, found with the toolhead filament sensors alone (with an ACE Pro its slots must have filament too). When you answer **No** to the ACE Pro, the installer now still adds the endless spool macros (`rpi_endless.cfg`) and the print statistics (`rpi_stats.cfg`); endless spool comes switched **off**, turn it on in the Fluidd Toolheads card. Adding an ACE Pro later (`./installer.sh --update --acepro on`) still adds the ACE, and removing the ACE Pro alone (`./installer.sh --remove acepro`) keeps endless spool (a full uninstall removes everything).

**Since 2.50.7 (B-129):** a hub tangle sensor pauses the print only when it is on the line of the toolhead that is printing (`_WM_HUB_TANGLE` in `rpi_base.cfg`, called by `hub.cfg`). When the ACE loads a spool in another slot during a print, that slot's sensor moves and used to pause the print as a false "tangle"; now it only shows a message (`Hub sensor T1: its filament moved, but T1 is not printing (T2 is) ...`). The messages use Klipper's tool names, T0 to T3.

**Since 2.39.0:** a hub tangle sensor no longer pauses an ACE unload (`hub.cfg` pauses only a real print), the unload tip can keep the heater on (`_WM_UNLOAD_TIP KEEP=1`) and the ABS tip is cooled further and held longer (see the [changelog](CHANGELOG.md#2390)).

**Since 2.38.0 (screen S1.4.0):** the top bar shows the temperature of all four nozzles (the tool number is inside the icon, the tool on the carriage has a blue outline); **Move**: Z up brings the bed closer to the nozzle and every button flashes blue when pressed; the **More > System** tile is called **Uninstall KlipperScreen**; the Toolhead pages have an **Extrude menu** button (Extrude / Retract without moving the head, with a Cool button), the Unload menu works like the Load menu (tick several tools), and PA / Nylon is 260 C, all PLA types and Marble 220 C. On the Pi: the tool gate stops a tool change, load, unload or print start when a tool is not in its dock, `WM_EXTRUDE_MENU` extrudes or retracts, the Fluidd switch `Wipe_Slow_Fast` makes the nozzle wipe slow, fast, slow, fast, and the head wipes while a nozzle cools (see the [changelog](CHANGELOG.md#2380)).

**Since 2.33.0 (screen S1.3.0):** the screen board shows only the important green banners; **More > Print map** draws which file filament prints on which toolhead; **More > System** has **Factory software** (switch to the factory software without removing anything, see [Go back to the factory software](#the-screen-board-menu)), **Reboot screen** (restarts only the screen board), **Reboot the Pi** and **Shut down the Pi** (each asks first, not during a print). The ACE **Load** and **Unload** buttons open the macro's own Start window with a **What it does** button. The same window style is now used by `WM_BED_PID`, `WM_RESUME_TOOL`, `WM_NOZZLE_GROWTH`, `ACE_WM_LOAD` and `ACE_WM_UNLOAD`. The tool change at the dock runs at factory speed and slows down for the last 15 mm in front of the tool (`change_macros.cfg`).

**Since 2.9.0** (changes to KlipperScreen's own files, made by `zr_tools/patch_ks_wm.py` from the list `zr_tools/ks_wm_patches.json`; each file is copied to `<file>.wm-orig` first, and a KlipperScreen of another version is left alone with a warning):

- **Calibrate** has buttons for Full offset calibration, Hot Z offsets, Z trim, Live Z adjust, Nozzle heat growth and Bed screws; **More** has the Unload menu and a **Sensors** page (every filament sensor with its friendly label, the real Klipper name under it, and its state: `panels/wm_sensors.py`).
- **Step pages (since 2.15.0).** Two helpers have their own page on the touchscreen, built like the Move page, because a window with many step buttons does not fit a small screen. **Tool setter position**: after Start the page shows X left / X right, Y back / Y front, Z up / Z down, a row to choose the step (0.05, 0.1, 0.5, 1 mm), the position now, saved and moved, and Find automatically, Save, Back to saved, Close (`panels/wm_setter.py`). **Z trim**: T0 to T3 with their saved trim (tap one to choose it), Closer to the bed / Further from the bed, the step (0.01 to 0.1 mm), Set this one to 0, Set all to 0, Close (`panels/wm_ztrim.py`). Both call the same macros as the windows in Fluidd, so the limits are the same; in Fluidd the windows are unchanged.
- The sensor strip of the Extrude page shows T<n> head, T<n> hub and Tool lock of the tool on the carriage, and a button **All sensors**.
- The print page and Fine Tuning show the live Z adjust of the tool on the carriage; after a print one button **Save Z Trim** opens the Save all / Do not save window (section 4.3).
- A window shows every text line (not only the last one) and closes at once when a button or X is pressed (before, it waited until a busy Klipper had run the button's G-code).
- The filament sensors are read again 8 s after the screen starts (they showed off after a Klipper restart).
- **Since 2.21.1:** the Updating page (opened by Update in Fluidd) closes by itself about 5 s after the update is complete and Klipper is ready (3 minutes at the latest); before it stayed open until Finish was pressed. Patched by `zr_tools/patch_ks_update.py`.

**Since 2.23.0:**

- **Filament page and colours (F-197, F-198 to F-201):** the bottom tab is **Tools** (category buttons); the Filament page shows the spool colours of the tools, with the Climate page working when the ACE is off. The Fluidd panel shows the same colours.
- **Swap purge (F-202):** after a spool swap (endless spool) the new filament is purged before the print goes on.
- **Purge while paused and the Resume with T\* confirmation page (F-203, F-204):** buttons in the pause window (see 4.4).
- **Hot Z offsets wait for the bed (F-205):** `WM_OFFSETS_Z_HOT` waits after the bed is hot, before touching it, with the same bed warp wait as a print start (switch `Bed_Warp_Stabilisation`, section 4.8).
- **Choose toolheads page (F-208):** starting a print from the file list or the job page opens the toolhead choice first, with a remembered tool map. Since 2.50.10 (B-131) it reads the file's real colours and grams from Moonraker, so it lists only the colours the file uses and an empty toolhead that the file does not use no longer blocks Print. Since 2.50.13 (F-355) a tool map is valid for one print only: it carries the name of its print file, and START_PRINT resets an older map that was not made for this file to 1:1 (the console says so), so a leftover map can no longer send a colour to the wrong head. Since 2.50.14 (F-356) a print start that was stopped (emergency stop, shutdown) while T0 of the map was set to 0 for the pre-heat no longer loses it: the real T0 is kept in the saved variable `wm_t0_keep` and put back at the next print start or when Klipper starts, with a console line.
- **Windows for pauses and errors (2.50.15, F-358 and F-359):** a filament tangle, a filament runout, a tool change that failed twice and a stopped fan now open a window on Fluidd and on the touchscreen (before, only a console line). The windows have Resume, Load filament or Unload T{n} and Close; every button closes the window on both screens. With endless spool on, the runout window opens only when no spare toolhead is ready.

**Since 2.11.0** (screen board):

- **No temperature graph** on the main menu and on the Temperature page: the temperatures stay as numbers. The board has no graphics chip, and the graph (up to 1200 points per line for every heater) took a whole core once it was full: KlipperScreen 96 percent, X 16 percent. Without it: 13 and 2 percent, so the buttons react at once.
- **Calibrate** also has the **Bed warp wait** button (section 4.8).
- **A restart of KlipperScreen is a clean restart.** Before, every stop counted as a crash and could open the rescue window instead of KlipperScreen.

**Settings page:** layout (tabs/grid), size (auto/compact/comfortable, default comfortable) and light/dark theme. They are stored in `~/printer_data/config/zr_screen.conf` (not in KlipperScreen's own settings). You can also change the layout with `./installer.sh --screen-layout grid`.

**What it looks like** (real captures from the WonderMaker screen board, 800x480, layout `tabs`, size Comfortable, from the dev Pi in idle: all four heads docked, ACE Pro connected):

<table>
<tr>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-toolheads.png" alt="Toolheads" width="400"><br><sub>Toolheads: tall cards with status, spool colour, material and temperature</sub></td>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-filament.png" alt="Filament" width="400"><br><sub>One toolhead: select, park, heat, cool, load, unload, purge, edit filament, and <b>Feed assist</b> with an ON/OFF badge (ACE Pro only)</sub></td>
</tr>
<tr>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-edit.png" alt="Edit filament" width="400"><br><sub>Edit filament: colour first, then material and temperature</sub></td>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-colour.png" alt="Colour picker" width="400"><br><sub>The colour dots and a custom colour</sub></td>
</tr>
<tr>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-climate.png" alt="Climate" width="400"><br><sub>Climate: chamber, air filter, doors</sub></td>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-utilities.png" alt="Calibrate" width="400"><br><sub>Calibrate: home, offsets, wipe, park, motors off</sub></td>
</tr>
<tr>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-ace.png" alt="ACE Pro" width="400"><br><sub>ACE Pro page (only shown when an ACE Pro is present)</sub></td>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-more.png" alt="More" width="400"><br><sub>More: ACE Pro, toolhead choice, fans, pressure advance, collision, camera, timelapse, <b>Update screen</b> (the board's own files), <b>Update Pi</b> (installer and Fluidd panel; "Not now" or "Update now"), system, screen settings</sub></td>
</tr>
<tr>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-mapping.png" alt="Tool mapping" width="400"><br><sub>Tool mapping: which head prints each slicer tool</sub></td>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-system.png" alt="System" width="400"><br><sub>System: Pi temperature, Fluidd address from "Pi address", factory mode, rescue, reboot, shut down</sub></td>
</tr>
<tr>
<td width="50%" align="center" valign="top"><img src="docs/img/screen-settings.png" alt="Screen settings" width="400"><br><sub>Screen settings: layout, size, colours</sub></td>
<td width="50%"></td>
</tr>
</table>

The `grid` layout shows the same pages as cards instead of tabs;.

**Rotation** is an operating-system setting, not a ZR Tools one, and the installer does not change it. ZR Tools follows the size X reports after the rotation. On X11 use `xrandr --output <name> --rotate left` (and a matching touch matrix); for Weston, `transform=90` in `weston.ini`. See the KlipperScreen documentation.

`--update`, `--repair` and `--doctor` copy the panel files back if a KlipperScreen update removed them. Using the original WonderMaker screen board as the KlipperScreen is section 7.

## 7. Set up the WonderMaker screen board (the touchscreen)

### Power the screen board first (24 V and ground)

The screen board needs **24 V and ground** from the printer's power supply (PSU). Its old cable came from the main board, and that cable is disconnected now. Power it with the **4-wire JST 2.54 mm cable** described in [section 2.1](#21-what-you-need): keep the female plug, cut the male side, red to the PSU's V+ (+24 V), black to V- (0 V), and **check that red and black line up with the +24 V and ground pins of the board's 4-pin socket before you plug it in** (if not, unpin the wires and put them in the right pin sockets).

> **WARNING: 24 V only on the +24 V pin (red wire), ground only on the ground pin (black wire). Never put 24 V on any other pin of the board, and never on the 115 V / 220 V side of the PSU.** A wrong wire **burns the screen board** and cannot be undone. Check twice with the printer switched off and unplugged before you power it on.

Run `bash scripts/screen_board.sh` on the board to get this menu:

![Screen board menu](docs/img/menu-board-main.png)
![Screen board update page](docs/img/menu-board-update.png)

### Not enough free space

The install needs about 1500 MB free. If there is less, it stops with "only N MB free" and offers to look for files that are safe to erase. You can also run it any time: menu 9 (Uninstall installer files) > 5 Free up disk space, or `bash scripts/screen_board.sh --free-space`.

It lists each candidate with its size and a warning, you pick the numbers, then it shows **This will ERASE** and asks before deleting anything:

| Candidate | What goes | What the warning says |
|---|---|---|
| Leftover installer downloads in `/tmp` | Copies of this installer that older "Update now" runs left behind (about 50 MB each) | nothing else is in them |
| pip cache `~/.cache/pip` | Downloaded Python packages | downloaded again only if you reinstall something |
| apt package cache | `.deb` files of packages already installed (needs sudo) | installed programs are not touched |
| Old system log history | everything except the newest 50 MB of the journal (needs sudo) | only useful for finding an old problem |
| Old rotated printer logs | `~/printer_data/logs/*.log.*` | the current logs stay |
| Installer git history | `.git` in the downloaded installer folder | `git pull` stops working there; "Update now" downloads instead |

Your gcode files, settings, KlipperScreen and the factory software are never in the list. `--yes` alone never erases anything.

### Clock, and ZR Tools on the Pi

- **Clock.** A wrong date makes HTTPS downloads and apt fail. The install starts by checking whether the board's clock is synchronised. If not, it asks once and turns on automatic time sync (NTP, `systemd-timesyncd`). If no time server answers (some networks block it), it sets the clock once from GitHub's reply. apt's expired-date check is switched off as before. Run it alone with `bash scripts/screen_board.sh --fix-clock` or Settings > Fix the clock.
- **Time zone.** WonderMaker screen boards come set to China time (Asia/Shanghai), so the clock on the screen is wrong even when it is synchronised. The install asks for your time zone while the board is still on China time (`--tz America/Toronto` answers it ahead, Enter keeps it). The Pi sets every board it knows to its own time zone by itself: at `./installer.sh --board add`, and at every `--update-boards` / `--update-all`. The Pi's doctor reports a board on another time zone. Set it by hand with `bash scripts/screen_board.sh --set-tz America/Toronto`.
- **ZR Tools on the Pi.** The ZR Tools page on the board sends macros such as `_ZR_LOAD` to Klipper on the Pi, so the Pi needs `zr_tools.cfg` too. During the install the board asks *Also check and set up the ZR Tools macros on the Pi now?* (default **no**). If you say yes it asks the Pi user name (default `t13dp`) and password. The password is used for this run only and is never saved. The board logs in over ssh (it installs `sshpass` for that), then:
  1. checks `zr_tools.cfg`, the `[include zr_tools.cfg]` line in `printer.cfg` and `[save_variables]`;
  2. if all three are fine it says **already installed** and changes nothing;
  3. if something is missing it installs it (your old files are kept as `.zrbak_<date>`), then restarts Klipper on the Pi (never during a print).

  A `zr_tools.cfg` you edited counts as installed as long as it still has every macro the screen needs; it is never replaced behind your back. To replace it with the bundled copy on the Pi: `ZR_REPLACE=1 ./installer.sh --zr-tools`.

  Later, run it alone with `bash scripts/screen_board.sh --zr-pi --pi <Pi address>` or Settings > Set up ZR Tools on the Pi. On the Pi itself: `./installer.sh --zr-tools`, or menu 3 Add-ons > ZR Tools macros (screen board).

> The board's kernel has no virtual console (`/dev/tty0`), so the installer runs X on its own seat (display, framebuffer and touch assigned to `seat1`) with a custom service.

Instead of buying a screen for the Pi, the original screen board can run KlipperScreen and talk to the Pi's Klipper/Moonraker over the network. The Pi is never checked or contacted by the install; KlipperScreen connects once the Pi is running. The screen board only shows the screen: every button on the ZR Tools page (Save filament, Load, Unload, Purge, Chamber, Mapping) sends a command to a helper macro such as `_ZR_SET_TOOL_INFO` or `_ZR_LOAD` (hidden in Fluidd by the leading `_`), and those macros must exist on the **Pi**, in `zr_tools.cfg`, which `printer.cfg` has to include. Without them those buttons do nothing (heating and moving still work). On the Pi, `./installer.sh --screen macros` (or `--screen on`, which means the same since 2.27.0) adds only the macros; an install and `--update` do this by themselves. The Pi never installs KlipperScreen any more, and a KlipperScreen an older install put on the Pi is removed by the update (its settings file is copied first). The old `--screen-remove` option and the "Add a touchscreen?" question are gone (F-234).

**Before you start: fix the board's clock and apt (other users need this).** On a factory screen board `sudo apt-get update` fails (Debian 11 was moved to an archive and the clock is often wrong), so even `sudo apt-get install -y git` fails. The script repairs apt itself, but if you want to do it by hand, or the script says apt fails, run this on the board:

```bash
# 1. Set the date and time (HTTPS to GitHub fails if the clock is wrong). Use your own date/time, UTC:
date                                   # check it first
sudo date -s "2026-11-03 18:00:00"     # example only: put today's date and time here
# 2. Point apt at the Debian archive and stop it rejecting old package lists
sudo cp /etc/apt/sources.list /etc/apt/sources.list.orig
sudo sed -i -E 's#https?://[^ /]+/debian-security#http://archive.debian.org/debian-security#; t; s#https?://[^ /]+/debian/?#http://archive.debian.org/debian/#' /etc/apt/sources.list
printf 'Acquire::Check-Valid-Until "false";\nAcquire::Check-Date "false";\n' | sudo tee /etc/apt/apt.conf.d/99no-check-valid-until
# 3. Now this works
sudo apt-get update
sudo apt-get install -y git
```

Never run `apt upgrade` or `apt full-upgrade` on this board: it can replace WonderMaker's held X server and break the screen. The script only uses `apt-get install --no-upgrade`.

Then on the **screen board** (SSH in as `t13dp`, it needs internet). Pick one way to get the files:

**Option A: small download, no git needed** (works even if apt is broken). It is about 90 KB and has only what the board needs (KlipperScreen setup, ZR Tools, the rescue window and the USB flags). The board does not need the whole 500 MB repository.

```bash
mkdir -p ~/wm_ultra_vanilla_klipper-main && curl -fsSL https://raw.githubusercontent.com/ducati1198/WM_Ultra_Vanilla_Klipper/main/screen_board_bundle/wm-screen-board.tar.gz | tar xz -C ~/wm_ultra_vanilla_klipper-main && cd ~/wm_ultra_vanilla_klipper-main
```

**Option B: with git** (after the clock and apt fix above, so `apt-get install -y git` works). This is a *sparse* clone: it fetches only the folders the board needs (about 2 MB), not the whole 500 MB repository, and `git pull` still updates it.

```bash
cd ~
git clone --depth 1 --filter=blob:none --sparse https://github.com/ducati1198/WM_Ultra_Vanilla_Klipper wm_ultra_vanilla_klipper && cd wm_ultra_vanilla_klipper
git sparse-checkout init --cone && git sparse-checkout set scripts zr_tools screen_rescue usb_flags config/pins
```

(`init --cone` is needed on the board's older git 2.30. Without it git uses the old pattern mode, which leaves out `VERSION` and also pulls in the `scripts` folders inside `factory/`.)

If you cloned it before, a `git clone` copy does **not** update by itself: run `cd wm_ultra_vanilla_klipper && git pull` first (or delete the folder and clone again). With Option A, delete the old `wm_ultra_vanilla_klipper-main` folder before downloading again.

Then, inside the folder you just downloaded (you are already in it after Option A or B), run:

```bash
bash scripts/screen_board.sh               # opens the menu (see "The screen board menu" below); Install is entry 1 and asks for your Pi's IP address
bash scripts/screen_board.sh --dry-run     # shows every change, changes nothing (it asks for the Pi's IP address)
bash scripts/screen_board.sh --install     # skips the menu and goes straight to the install
```

### The ZR Tools screens on the screen board (2.19.0)

- **Opens by itself:** ZR Tools opens on top of the main menu at the start and after every Klipper restart. The **Back** button goes to the previous page (from the ZR Tools main page to the KlipperScreen main menu).
- **When Klipper or Moonraker is down:** an offline page with Menu and System buttons. The **Menu** of the *Connecting to ...* screen has **ZR Tools** too.
- **Switches:** ACE and endless spool, and the nozzle growth switch (a tapped value is held for up to 5 seconds until Klipper reports it, so it does not flicker). Tap a spool to edit it.
- **Pages:** the Unload menu, the Z trim page and the Tool setter page are ZR pages in the same style; every confirm question and every macro window has one design (blue **Start** / **Yes**, dark **Cancel**, text on a card, the window fits the screen). The message banner sits at the very top of the screen. **More**, **Timelapse** and **System** have bigger tiles.
- **Update:** the screen board **Update** (or `bash scripts/screen_board.sh --update`) patches KlipperScreen with `zr_tools/ks_wm_patches.json`; running it twice changes nothing the second time.

### sudo on the screen board (2.19.0)

The screen board install makes sure the board user (default `t13dp`) is in the `sudo` group. This is done automatically, with no question, the same way the load cell V2 installer does it; it takes effect at the next login of that user. Then, as before, the installer asks once (default yes) whether the user may use `sudo` **without a password**, so the install, the **Update** button and every later update never stop at a password prompt. `--no-sudo-rule` skips that question; **Factory mode** / `--factory-restore` removes the rule again. The ACE panel installer (`panel/installer.sh`, 1.16.0) puts the user that runs it into the `sudo` group in the same way.

### The boot picture (2.50.1)

The picture the screen board shows while it starts (before KlipperScreen) is the **Vanilla Klipper nozzles picture** (four coloured nozzles, "VANILLA KLIPPER · ZR ULTRA") instead of the WonderMaker W logo.

- **Install:** before it writes the new picture, the install saves the board's own boot partition once as `~/wm-screen-backup/boot-picture/boot_factory.img` (with its `.md5`). The new picture is built from that same partition: only the two pictures inside it change (`logo.bmp` for the boot loader, `logo_kernel.bmp` for the system), the board's own system kernel stays exactly as it was (`zr_tools/wm_bootlogo.py`). The written partition is read back and checked; if that fails, the old partition is written back. A board whose boot partition does not look like the factory one is left alone. `--no-boot-picture` skips the picture.
- **Update (since 2.50.2, F-344d; 2.50.4, B-120):** a board installed before 2.50.1 and only updated since gets the same step once at its next update (factory copy saved first). Since 2.50.4 the step runs in the part of the update that always uses the new script, so it also works when the board's own older script starts the update. Once a factory copy is saved, updates never write the picture again; `--no-boot-picture` skips it.
- **Uninstall KlipperScreen / Factory mode:** the saved factory partition is written back first, then KlipperScreen is removed. Only a copy with this board's own system kernel is ever written.
- **By hand:** `bash scripts/screen_board.sh --boot-picture status` (read-only), `--boot-picture install`, `--boot-picture restore` (`--dry-run` shows what it would do). You see the picture at the next start of the board.

### The screen board menu

`bash scripts/screen_board.sh` with no options at a terminal opens a numbered menu (`--menu` does the same any time). Every entry runs an option you could also type yourself.

```
KlipperScreen on the WonderMaker screen board
  Mode: KlipperScreen
   1) Install KlipperScreen + ZR Tools   asks for the Pi address, shows the plan, then asks
   2) Update                             see what is new, then update the ZR Tools screen files (backup first)
   3) Check and fix                      doctor, status, logs, restart the screen, board report
   4) Backup and restore                 screen settings
   5) Settings                           Pi address, network and system, ZR Tools on the Pi, clock
   6) Support bundle                     scrubbed .tgz of logs and config to share when asking for help
   7) Dry run of the install             shows what would happen, changes nothing
   8) Back to factory mode               removes KlipperScreen, factory services return, reboot
   9) Uninstall installer files          rescue tool, backups, saved restore data, the installer folder, free up disk space
   0) Exit
```

| Menu page | What it has | Command line |
|---|---|---|
| **Update** | **See what is new** reads only two small files from GitHub (`VERSION` and `CHANGELOG.md`) and lists the changes since your version; nothing is downloaded. **Update now** downloads the newest version, makes a backup of your screen settings, copies the new ZR Tools panels, refreshes the installer folder and restarts the menu on the new version. KlipperScreen itself (the pinned commit) is not changed | `--check-updates`, `--update` |
| **Check and fix** | **Doctor** (asks before each fix: KlipperScreen enabled and running, ZR Tools files, factory services still enabled, the System version file `~/iso_version.txt`, the Pi answers at its address, disk space), **Fix everything** (the Doctor applies every safe fix after one question), Status, the last log lines, Restart the screen, a read-only board report (`/tmp/screen_board_report.txt`) and the Pre-check (READY / NOT READY) | `--doctor [--fix-all]`, `--status`, `--log`, `--restart-screen` |
| **Backup and restore** | Saves `KlipperScreen.conf`, the ZR Tools settings and the list of factory services to `~/wm-screen-backups/`; a restore lists them, newest first, and makes a safety copy first | `--backup`, `--restore-backup [N]` |
| **Settings** | Change the Pi address; Network and system (host name, time zone, clock, addresses, Wi-Fi); **Set up ZR Tools on the Pi** (checks the Pi, installs the macros if missing); **Fix the clock** (automatic time sync) | `--set-pi ADDR`, `--system [tz:Zone\|host:name]`, `--zr-pi --pi ADDR`, `--fix-clock` |
| **Support bundle** | A scrubbed `~/wm-screen-support-<date>.tgz` (passwords, tokens, Wi-Fi names, private IP and MAC addresses removed; look inside before you send it) | `--support-bundle` |
| **Uninstall installer files** | Each one asks first: the rescue tool and the on-screen Factory mode button; backups, support bundles and the board report; the saved restore data `~/wm-screen-backup` (refused while KlipperScreen is installed, because a factory restore needs it, unless `--force`); the downloaded installer folder; **Free up disk space** (see below). KlipperScreen itself is only removed by **Back to factory mode** | `--remove rescue\|backups\|restoredata\|installer`, `--free-space` |

- **Progress bars:** the install shows "Install step N of 7" with a percent bar, Back to factory mode shows "Factory restore step N of 3", and slow steps (apt packages, the KlipperScreen Python build) print "still working" with the elapsed time every 30 seconds.
- **Klipper restart:** after an install or update the board restarts KlipperScreen and asks the Pi's Moonraker to restart Klipper on the Pi (never during a print; skipped with a note if the Pi does not answer or does not trust the board's address).
- **Reboot question:** the install ends with "Reboot the board now?" (default yes; Enter reboots after a 10 second countdown). `--no-reboot` skips the question.
- **A print stops changes:** while the factory Moonraker on the board reports a print, every entry that changes something refuses (add `--force` to override).
- **An old copy has an old menu.** A `git clone` copy does not update by itself: run `cd ~/wm_ultra_vanilla_klipper && git pull` once. From then on **Update > Update now** refreshes the installer folder too.

**To uninstall KlipperScreen and go back to the factory screen** (over SSH, as `t13dp`):

```bash
bash ~/wm-screen-backup/screen_board.sh --factory-restore
```

It removes KlipperScreen, turns the factory services back on exactly as they were, and reboots the board. Nothing is deleted.

The script asks for your Pi's IP address. You can also give it with `--pi <address>`. To change it later, tap **Pi address** (on the start screen while the Pi cannot be reached, or in the More menu), or run `bash scripts/screen_board.sh --set-pi <address>`. The Pi does not have to be running during the install.

What it does, in this order (everything that can fail comes before the factory app is stopped):

1. Checks: nothing is printing, disk space, apt works, GitHub reachable. If a check fails nothing is changed.
2. Debian 11 is archived, so apt is pointed at `archive.debian.org` with the date checks off (the same fix as on the original board). It only runs `apt-get install --no-upgrade`, **never `apt upgrade`**.
3. Installs the X11 and KlipperScreen packages (and a Wi-Fi page that uses the board's own `wpa_supplicant`, because the stock KlipperScreen Network page needs NetworkManager, which this board does not use: scan, tap a network, type the password; nothing is saved unless the connection works), KlipperScreen at the pinned commit, and ZR Tools. WonderMaker's own held X server is kept; its matching `xserver-xorg-legacy` is taken from `/packages/xserver` on the board.
4. Stops and **disables** (deletes nothing) `makerbase-client` (the factory screen app), klipper, moonraker, nginx, crowsnest, makerbase-webcam, janus, klipper-mcu and hostapd, and obico/octoapp if you installed them. The previous state is saved in `~/wm-screen-backup/disabled.list`.
5. Starts KlipperScreen with the Rockchip modesetting driver; if X does not start it switches to the plain framebuffer (`fbdev`) driver by itself (`--screen-driver fbdev` forces it).

**What you need before you start:** the screen board powered, on your network (it keeps using its own Wi-Fi settings) and reachable over SSH as `t13dp` (default password in WonderMaker's image); about 1.5 GB free disk (the install needs it); and your Pi's IP address. The install takes about 20 minutes (the Python packages are built on the board).

**On the screen after the install**

- The ZR Tools tile is in the main menu. If the Pi cannot be reached, the start screen shows **Network**, **Pi address** and the usual buttons.
- **Network** is the Wi-Fi page: it shows the current network and IP, **Scan again** lists the networks, tap one, type the password on the on-screen keyboard. If the connection fails it goes back to the previous network.
- **Pi address** changes the Pi's IP address (also under More). It saves and restarts KlipperScreen.
- The Pi's `moonraker.conf` must trust the board's address (`trusted_clients`), otherwise the Pi refuses the connection.
- The board has 487 MB of RAM and no swap, so do not run other heavy programs on it.

**Go back to the factory software** (any of these, nothing is lost):

| How | What happens |
|---|---|
| On the screen: **ZR Tools > More > System > Factory software** | switches to the factory software and **removes nothing** (**Until next reboot** or **Stay after reboot**). Way back: open `http://BOARD-IP:8099` and press the button, or put a USB stick with an empty file named `WM-KLIPPERSCREEN` into the board and restart it. Also a button in the rescue window. Refused during a print. |
| On the screen: **ZR Tools > More > System > Factory mode** | asks to confirm, then does the same as the command below |
| `bash ~/wm-screen-backup/screen_board.sh --factory-restore` | removes KlipperScreen, re-enables exactly the services that were enabled before, reboots |
| `bash scripts/screen_board.sh --uninstall-klipperscreen` | same as `--factory-restore`: KlipperScreen is never removed without turning the factory services back on |
| `bash scripts/screen_board.sh --status` | read-only: what is enabled, running and installed |

**If KlipperScreen stops working: the rescue tool** (installed by default, `--no-rescue` skips it;)

| Situation | What happens |
|---|---|
| KlipperScreen fails to start 3 times within 2 minutes | The board stops retrying and opens a **rescue window** with big touch buttons: **Restart KlipperScreen**, **Factory restore**, **Reboot board**, and **More**: error details, network status, reset KlipperScreen settings, reinstall KlipperScreen files. Every action that changes something asks "Are you sure?" first, and factory restore, reset settings and reinstall show a progress bar with the step it is on (the last part of a factory restore, while the board reboots, is an estimate). The window takes a few seconds to open because KlipperScreen is stopped and a second screen server is started. |
| The window is wanted on purpose | **ZR Tools > More > System > Rescue**, or a USB stick (below). KlipperScreen stops while it is open; **Restart KlipperScreen** brings it back. |
| No network, no working screen app | **USB flag:** use a USB stick: plug a FAT32 or exFAT stick into the board and create an **empty file** on it named `WM-FACTORY` (go back to the factory software, no questions asked) or `WM-RESCUE` (open the rescue window), then **reboot the board**. The stick is checked once, at boot. |

![Rescue window](docs/img/rescue-window.png)
*The rescue window (800x480). Drawn on the screen board in test mode.*

Details:
- **Factory restore** never leaves the board stuck. It uses the saved list `~/wm-screen-backup/disabled.list`. If that file is missing, it uses a built-in list of the 8 factory services (`makerbase-client`, `klipper`, `moonraker`, `nginx`, `crowsnest`, `makerbase-webcam`, `klipper-mcu`, `hostapd`, each in the state a factory board has). `klipper` and `hostapd` are not enabled on a factory board; the WonderMaker app starts Klipper itself.
- **After a factory restore the screen turns black for about 5 minutes** (the board removes KlipperScreen and reboots), then the WonderMaker app appears by itself. The rescue window and the Factory mode button say so before you confirm. Do not switch the board off.
- Before any restore your KlipperScreen settings and the Pi address are copied to `~/wm-screen-backup/rescue-snapshots/`.
- **Since 2.50.5 (screen S1.5.15, B-121): nothing of this project stays on the board.** Back to factory mode also removes every copy the installer made (`/usr/local/sbin/wm-*` and their `*.wm-orig` / `*.before-*` copies, `__pycache__`, `KlipperScreen.service` copies, the `wm-*` units, the `wm-*` sudo rules, the board user's own `sudo without password` line when it is exactly ours and the factory rules already give it, the X and touch files, `Xwrapper.config` as it was, KlipperScreen config copies in `printer_data/config/backup`, the KlipperScreen log, `~/ks-backup`, `~/ks-rollback-*`, `~/wm-screen-backups`), removes the `wm-pi-updater` ssh key even when an older install added it, and deletes the downloaded installer folder (never a git clone). At the end it compares the board's file list with the list taken before the first install and names anything still there. The time zone goes back to the one the board had before the Pi set its own. **A power cut in the middle no longer leaves the boot logo (B-126):** the factory services are switched on for the next start before anything is removed. Kept on purpose: `~/wm-screen-backup` (the saved factory boot picture and the restore record; remove it with menu 9, *saved restore data*) and your own ssh keys.
- **USB flag files to download:** [`usb_flags/`](usb_flags/) has the empty `WM-RESCUE` and `WM-FACTORY` files and two zips with one file each (use only one per stick).
- The USB flag file is renamed to `WM-FACTORY.done` (or `WM-RESCUE.done`) after it is used, so a stick left in does not trigger it again. A short report, `WM-RESCUE-LOG.txt`, is written to the stick. The USB check works only while KlipperScreen is installed (the factory restore removes the rescue tool).
- If the screen server itself cannot start, the window tries a second graphics driver; if that fails too, a message is drawn straight on the screen and the USB stick is the way out (best effort).
- Not covered: a KlipperScreen that is running but frozen or black (a stick with `WM-RESCUE` or `WM-FACTORY` still works).
- Files: `screen_rescue/wm-screen-rescue`, `screen_rescue/wm-rescue-window.py`; log in `/var/log/wm-screen-rescue.log`.
- To test it safely: first check that a stick shows up (`lsblk` over SSH), then try `WM-RESCUE`, then break KlipperScreen on purpose (for example rename `/usr/local/sbin/wm-ks-start` and reboot) and watch the window appear, then try **Factory restore** and `WM-FACTORY` last.
- `scripts/screen_board.sh` asks "Reboot the board now?" when the install finishes (default yes), so everything starts clean (`--no-reboot` skips the question and the reboot).

To read the board first (nothing is changed): `scripts/screen_board_inspect.sh`. Notes: the board's Reboot/Shut down buttons in ZR Tools act on the **Pi**; the Pi's `moonraker.conf` must trust the board's address; the packages the installer added are removed again after a restore (from 2.43.0; a board installed by an older version keeps them).

On the Pi, KlipperScreen is removed by itself at the next `./installer.sh --update` (Klipper, Moonraker and Fluidd stay; its settings file is copied to the backup folder first). There is no separate command for it any more.

## 8. Go back / uninstall

- The menu's **Uninstall** section (or `./installer.sh --remove NAME`, see [The menu](#the-menu)) removes any single part: the add-ons, Fluidd, Moonraker, Klipper, your printer data, or everything except your data and backups.
- `./installer.sh --uninstall` removes the services, nginx files and can0 rule the installer added. Your folders in `~` stay.
- Moved folders are in `~/wm-rpi-backup/`.
- Nothing was changed on the original screen board or on any firmware, so there is nothing to restore there.

## 9. Troubleshooting

| Problem | What to try |
|---|---|
| "you are user ..., expected t13dp" | Create the card again with username `t13dp`. WonderMaker's paths are fixed to `/home/t13dp`. |
| Can't read the original screen board | Check IP, power and the password. Or skip it: the files in this repository need no old board. |
| A WonderMaker module "does not import" | Klipper's environment must be Python 3.11 (`~/klippy-env/bin/python --version`). Check: `cd ~/klipper/klippy && ~/klippy-env/bin/python -c "import sys; sys.path.insert(0, '.'); import extras.cs1237"` (no output means it works; importing from inside the `extras` folder gives a false error) |
| Fluidd blank / old page | Hard-refresh (Ctrl/Cmd+Shift+R). Check `sudo nginx -t` and `systemctl status nginx`. |
| No picture from the camera | `ls /dev/v4l/by-id/`, put that path on the `device:` line of `~/printer_data/config/crowsnest.conf`, `sudo systemctl restart crowsnest` |
| Moonraker does not answer | `journalctl -u moonraker -n 50` |
| Fluidd page shows 403 Forbidden | nginx cannot read your home folder (Debian 12 makes it private). `chmod o+x ~ && sudo systemctl reload nginx`, or `./installer.sh --doctor` and accept the fix. |
| Fluidd says "PolKit warnings detected" | The `packagekit` package or Moonraker's PolicyKit rule is missing. The installer fixes it by itself when the menu opens; or run `./installer.sh --repair`. |
| Fluidd says `mcu 'mcu': ZRU-B001: Screen–Mainboard communication error` | Expected while the main board is not connected: Klipper cannot reach it over CAN. Connect it (section 4). |
| No `can0` | Main board not powered or not on USB. `lsusb` should show `1d50:606f`. |
| Klipper "mcu ... uuid" error | New board, new `canbus_uuid` (see 4). |
| Klipper "Duplicate canbus_uuid" | The files in this repository have empty uuids for the toolheads and load cell; the installer fills unique placeholders (`b00000000000`...). Run `./installer.sh --repair` if you see it. Then run `./installer.sh --can-ids`: it finds the real ids by the firmware name each board reports ([4.1](#41-can-ids-of-the-other-boards)); the tool head order is fixed by `./installer.sh --extruder-setup`. |
| Screen board: `apt-get update` fails | Fix the clock and apt first (the block at the start of section 7). |
| Screen board: KlipperScreen says it cannot connect | Open **Pi address** on the screen and enter the Pi's IP; check the Pi is on and trusts the board in `moonraker.conf`. |
| The offset calibration misses the tool setter, hits it, or stops with `Probe samples exceed samples_tolerance` | Open **Tool Setter Position** (`WM_SETTER_PROBE_POSITION`), press Start, then **Find automatically**, save and run **Test with T0** (section Z offset tools, since 2.14.0). A stop with `samples_tolerance` alone is a run with many false touches of the load cell: clean the nozzle tips (filament residue on the tip does it too) and run the calibration again. If it keeps happening, flash firmware V2 on the load cell board (section 4.1b, `./installer.sh --load-cell`). |
| A nozzle drips on the part while it heats (after a tool change, a pause or a spool swap) | Since 2.13.0 a nozzle on the carriage that has to heat more than 5 C during a print lifts 2 mm, goes to the wipe position, heats there and comes back to the same spot. A toolhead heating in its dock does not move. |
| Screen board: stuck on "Connecting to ..." after the Pi was off the network | KlipperScreen tries 4 times, then stops. Since 2.13.0 it starts a new round of tries every 30 seconds by itself (the same as tapping **Retry**), so it comes back when the Pi does. Before 2.13.0: tap **Retry**, or restart KlipperScreen (`sudo systemctl restart KlipperScreen` over SSH). |
| Pi gone from the network (no Fluidd, no SSH, ping fails) but the printer still runs | On a Pi on Wi-Fi the Wi-Fi chip can hang (seen on a Raspberry Pi 4, Wi-Fi chip BCM43455: `brcmfmac ... CMD53 sg block write failed -110` in the kernel log, then `brcmf_chip_attach failed` or `CPU core not detected` when the driver is reloaded) while the Pi, Klipper and Moonraker keep running. The same errors are known on other Raspberry Pi models ([raspberrypi/linux #4546](https://github.com/raspberrypi/linux/issues/4546)), and software cannot bring the chip back: only a reboot or power cycle helps, so restart the Pi when no print is running. The installer turns Wi-Fi power saving off on the connection, which makes it rarer. A network cable avoids the problem completely. (A Wi-Fi watchdog that was part of 2.11.0 to 2.19.0 was removed in 2.19.1 because it could not revive a dead chip; the installer deletes it at the next install or update.) |
| Screen board: black or wrong screen | `bash ~/wm-screen-backup/screen_board.sh --factory-restore` from SSH, or `--screen-driver fbdev` when installing. With no network: the rescue window (opens after 3 failed starts) or a USB stick with an empty file `WM-FACTORY` (section 7). |

### Logs for troubleshooting

`klippy.log` is mostly a copy of the whole config, written again at every Klipper start (about 9000 lines), so the real events are buried in it and the old days can be 100 to 260 MB. The installer therefore adds two small services. They only read; nothing in Klipper changes.

| File in Fluidd > Configuration > Other Files | What it shows |
|---|---|
| `wm-events.log` | One line per event: Klipper starts, config errors, macro errors, MCU shutdowns, failed tool pickups, load, unload and purge steps, print start and end (with the tools used and the number of tool changes), commands typed by hand. At every pause, resume and cancel it also gets one `STATE` line with the tool, the G-code position, the real head position, the offsets, the heaters and the print state (`PAUSE_START`, `PAUSE_PARKED`, `RESUME_START`, `RESUME_DONE`, `CANCEL_START`, `CANCEL_DONE`), so a position that moved between pause and resume shows in numbers |
| `wm-config-check.log` | The config check after every Klipper start: includes that are missing or listed twice, config below SAVE_CONFIG, a section defined twice, the Jinja tag `do` (this Klipper does not have it), `;` `#` `*` in RESPOND text, files nobody includes, Klipper's own warnings, the files changed in the last 24 hours |
| `wm-ace.log` | The ACE Pro: its driver lines (without the RFID noise), the ACE messages and commands of the console, and when its USB port `/dev/ttyACM0` appears or disappears (a USB drop shows here) |
| `wm-system.log` | When Klipper, Moonraker, KlipperScreen, crowsnest, nginx and the network services started, stopped, failed or were restarted, plus their warnings and errors from the system journal (a service that quietly restarted shows here) |
| `wm-blackbox.log` | The last 3000 lines of the black box: every 10 seconds the Pi's power flags, temperature, core voltage, load, memory and whether Klipper and Moonraker run, plus kernel messages about USB, disk and power. The line `BOOT after an UNCLEAN stop` marks a crash or power loss. `wm-blackbox report` on the Pi prints the 25 lines before the last one |

They cannot fill the disk: `wm-events.log` is rotated at 1 MB (two old files kept) and takes at most 120 lines a minute, `wm-ace.log` rotates at 1 MB (two old files kept, 200 lines a minute), `wm-system.log` rotates at 500 KB (one old file kept), `wm-config-check.log` is rewritten each time (about 2 KB), the black box copy is the last 400 KB, and the black box itself rotates at 5 MB. The black box also keeps the system log on the disk (up to 200 MB, `/etc/systemd/journald.conf.d/50-wm-persistent.conf`) because the Raspberry Pi image keeps it in memory only. `./installer.sh --logs` installs or repairs both; `--doctor` checks them; `--uninstall` stops them and leaves the log files.

### One folder for every backup

Backups used to be spread over many folders: copies next to the config files (`rpi_base.cfg.wm-before-...`), `~/wm-backups`, `~/acepro-backup`, `~/fluidd_backup_...`. Now everything the installer saves lives in **`~/ultra-backup`**, sorted by type, with the date inside:

| Folder | What is in it |
|---|---|
| `settings/` | the `.tgz` files of *Back up my settings* and the automatic backup before an update (the newest 5 are kept; the restore page lists these) |
| `config/` | older copies of cfg files and the copies made by the installer's migrations (`rename-...`, `rpi-join-...`, `rpi-pi-...`) |
| `fluidd-page/` | copies of the Fluidd web page |
| `fluidd-macros/` | Fluidd macro lists (`.json`) |
| `installer/`, `drivers/`, `other/` | old installer safety folders, Klipper driver copies, everything else. `installer/acepro-panel/` is where the panel installer (1.16.0 and later) keeps its undo folders and the saved original Fluidd: the size limits never delete it |

- **In `printer_data/config` the newest copy of each config file stays** (so the last change is easy to undo); all older ones are moved to `config/`.
- **It cannot fill the disk.** The whole folder is limited to 400 MB (`config` 60 MB and 5 copies per file, `fluidd-page` 120 MB, `settings` 150 MB and 5 files, the rest 20 MB each). Beyond a limit the oldest go first. Nothing is written when the Pi has less than 2 GB free. Moving never deletes.
- **`~/ultra-backup/INDEX.txt`** says where each backup came from (old place to new place) and what the size limit removed.
- Never moved: `saved_variables.cfg.wm-good` (the safeguard copy), `crowsnest.conf.new`, `printer.cfg.wm-model-bak` and other copies the installer reads again, the records in `~/wm-rpi-backup`, and **the newest folder of each undo store** (`~/wm-rpi-backup/old-*` and `fluidd-*`; for a panel installer older than 1.16.0 also `~/acepro-backup/wm-*` and `~/fluidd_backup_*`): `--undo` restores from those, so only the older ones move. The panel installer 1.16.0 and later writes straight into `~/ultra-backup` and moves its old folders there itself, so nothing of it is left in your home folder. Git folders are never touched.
- `./installer.sh --ultra-backup` does it on demand; the doctor says when backups are lying around.

## 10. Repository layout

```
installer.sh            the Pi installer
factory/ultra/          WonderMaker ZR Ultra: upstream Klipper and Moonraker (+ WonderMaker's modules), settings, scripts, checksums
factory/ultra-s/        WonderMaker ZR Ultra-S: same, with the chamber/air-filter/door settings on
tools/devbox/           dev box (for testing only): run Klipper on a Pi with no printer, see README-DEVBOX.md
first-layer-stl/        flat test squares for the first layer check after WM_FULL_OFFSET_CAL (one per tool head, and a 5 patch bed test)
rpi-cfg/                the Pi's own config files (not WonderMaker's): rpi_base.cfg (helpers, homing and idle timeout, bed warp wait, print start purge, unload menu, load queue, live Z wrapper), rpi_calibration.cfg (calibration and Z offset tools), rpi_support.cfg (the support file button WM_SUPPORT_BUNDLE), rpi_nozzle.cfg (Nozzle Type, Extruder Setup, and since 2.21.1 the speed test WM_AUTO_SPEED, which was rpi_auto_speed.cfg); installed by the installer, which also writes rpi_pi.cfg (host MCU, temperatures, chamber light)
screen_rescue/          rescue window and USB-stick check for the screen board
scripts/                stage_from_repo.sh, wm_canmatch.py (finds the CAN boards by their firmware names), wm_import_settings.py, board_check.sh, screen_board.sh (+ _inspect, _precheck, _preflight_mac) for the screen board
config/                 systemd units, nginx files, can0 udev rule, pinned Python requirements, crowsnest template, addon version pins
zr_tools/               ZR Tools KlipperScreen panel (copied by the installer)
tools/wm-release/       release tool: takes a new WonderMaker System version (from their website, a TM_T1_SOC file or the screen board) and keeps your changes; not used by the installer (kept for later)
docs/                   HARDWARE.md, WIRING.md, HOST_MCU.md (the Klipper-Mcu service), MACROS.md (every macro of the Pi: what it does, calls, risk), MOONRAKER.md, FLUIDD.md, DIFFERENCES.md (this build against upstream Klipper, Moonraker and Fluidd) and images
tests/                  run_tests.sh (installer, fake home; the full suite, about 37 minutes on a Pi 4) and test_screen.py and the other test_*.py (ZR Tools panel and tools)
tools/quick_check.sh    quick check, about 1 minute: syntax, versions, macro index, screen bundle (run after every edit)
tools/test_fast.sh      fast test, about 9 minutes: quick check, the python tests and the backup, restore, repair, update and undo parts of the suite
tools/split_suite.py    cuts run_tests.sh into its parts and finds which part needs which (used by test_fast.sh)
```

`factory/` holds upstream Klipper and Moonraker (GPL), the printer settings, helper scripts, WonderMaker's load cell driver `cs1237.py` and the MCU firmware (WonderMaker's binaries, see [factory/README.md](factory/README.md)). The old factory driver files are in [old driver](old%20driver/README.md). Your own calibration is not in the repository.

## 11. Credits and license

Klipper, Moonraker and Fluidd are their own projects and licenses. The Anycubic ACE Pro and WonderMaker are trademarks of their owners; this project is unaffiliated. Layout inspired by [acepro-any-klipper](https://github.com/ducati1198/acepro-any-klipper). The Fluidd Toolheads card, the ACE Pro driver config and the OrcaSlicer plugin live in [wm-ultra-fluidd-acepro-panel](https://github.com/ducati1198/wm-ultra-fluidd-acepro-panel) ([plugin](https://github.com/ducati1198/wm-orca-slicer-plugin)). The speed test uses [klipper_auto_speed](https://github.com/Anonoei/klipper_auto_speed) by Anonoei (MIT licence, kept with the files in `klippy/extras/autospeed/LICENSE`), with the changes for this printer listed in section 4.6. This repository is under the GPL v3, see [LICENSE](LICENSE).

## Tools: new WonderMaker releases (tools/wm-release)

> **Permitted use.** This tool exists only to let a Raspberry Pi interoperate with, and maintain, WonderMaker printers that you own. Its ability to open WonderMaker's encrypted `TM_T1_SOC` files may only be used for that purpose: do not use it, or the information it produces, for anything else, and do not redistribute WonderMaker's firmware or decrypted files.

`tools/wm-release/wm_release.py` brings a new WonderMaker System release (1.1.14 and later) to the Pi **without losing your own changes**. It is separate from the installer; `git pull` or `./installer.sh --get-latest` keeps it up to date with the rest of this folder.

```bash
cd ~/wm_ultra_vanilla_klipper
python3 tools/wm-release/wm_release.py        # menu; option 1 asks: old screen board, or WonderMaker website
```

- **From WonderMaker's website, no screen board needed:** it downloads the encrypted `TM_T1_SOC` from their firmware page, decrypts it on the Pi, compares it with the previous version and your live files, and shows the plan. Your files change only after you type `APPLY` (a backup is made first; `rollback` undoes it). `printer.cfg`, `saved_variables.cfg` and `tmt1.ini` are never changed.
- **Also:** open a `TM_T1_SOC` file you already have, keep downloaded versions for offline reinstall or downgrade, compare two versions, settings, and a guarded MCU flash step that only runs after you type `FLASH`.
- **First time:** let option 1 (web) record the version you run now as the baseline. When WonderMaker publishes a newer one, run option 1 again.

Full guide: [tools/wm-release/README.md](tools/wm-release/README.md). It has been run against the Pi that now runs the printer; the comparison against a real WonderMaker update is not tested yet.

## Klipper gcode shell command (installed automatically)

The installer copies it into Klipper without asking (`--shell-command off` skips it, and the menu can remove it). It copies Arksine's `gcode_shell_command` module into Klipper. It adds one command, `RUN_SHELL_COMMAND CMD=name`, which runs a Linux command or script from a G-code macro. It does nothing until you define a command in `printer.cfg` and restart Klipper:

```
[gcode_shell_command hello]
command: echo hello
timeout: 2.0
verbose: True
```

Run it with `RUN_SHELL_COMMAND CMD=hello`; extra words go in `PARAMS="a b"`. Commands run as the Pi user `t13dp` and are stopped after `timeout` seconds. Only add commands you trust, since anything that can send G-code to the printer (Fluidd console, a sliced file) can start them. If you remove the extension while `printer.cfg` still has a `[gcode_shell_command ...]` section, Klipper will not start. `--doctor` checks that the file is in place, and `--uninstall` removes it.

## Webcams (crowsnest)

### The factory camera on the screen board (2.19.0)

On the WonderMaker printer the factory camera is plugged into the **factory screen board**. With the screen board set up (section 7) this works without a cable to the Pi:

1. **On the board** the install (and `bash scripts/screen_board.sh --camera`, and every screen board update) looks for a camera in the board's USB. If it finds one, it writes the board's `crowsnest.conf` (**720p, 30 fps**, port 8080, `no_proxy: true`, because the board has no nginx), enables crowsnest there and tells the Pi its address (`rpi_screen_camera.json`, every 10 minutes). **No camera in the board's USB: crowsnest stays off on the board.** A `crowsnest.conf` you edited yourself is kept (a warning says what it needs); crowsnest's own default file is replaced and a copy is kept.
2. **On the Pi** the webcam questions start with: *"Is the factory camera plugged into the factory screen board (the camera the board announced)?"* (default yes; `--screen-camera yes|no`; asked only when the board announced a camera). **Yes:** nginx on the Pi hands the board's stream out as `/webcam/`, and Fluidd lists it as **Camera**. The cameras plugged into the Pi come after it as **Camera 2, Camera 3, Camera 4** (`[cam 2]` on port 8081 and so on, so there is no conflict; the Pi then takes 0 to 3 cameras, and with 0 no webcam service is built on the Pi). **No:** the factory camera is wired to the Pi, the cameras are numbered as always.
3. Ask again any time: `./installer.sh --webcam-setup`. An update also keeps nginx pointed at the board when the board's address changes (give the board a fixed address in your router to be safe).
4. **No screen board?** Wire the factory camera to the Pi with the USB-A to MX1.25 cable of section 2.1 and answer no (or you are not asked).

### The cameras of the Pi

The install asks these (or take them from the command line, then nothing is asked). With the screen board camera the Pi takes 0 to 3 cameras, otherwise 1 to 4:

| Question | Command-line option | Default |
|---|---|---|
| How many cameras (1 to 4) | `--cameras N` | the number found, at least 1 |
| Picture size: 480p (640x480), 720p (1280x720), 1080p (1920x1080) or your own `WIDTHxHEIGHT` | `--cam-resolution 480p\|720p\|1080p\|WxH` | 720p |
| Pictures per second (`max_fps`, 1 to 60) | `--cam-fps N` | 15 |
| Is the factory camera plugged into the factory screen board? (only asked when the board announced a camera) | `--screen-camera yes\|no` | yes |

- **The camera ports are found automatically.** USB cameras are listed by their stable `/dev/v4l/by-id/...-video-index0` name (it does not change when you move the plug), a ribbon (CSI) camera by its libcamera path. See what is found: `python3 scripts/wm_crowsnest.py detect`. A camera that is not plugged in yet gets a placeholder `device:` line to fill in.
- **The streamer** is `ustreamer` by default on every Pi (also a Pi 4). The install asks which one you want (1 ustreamer, 2 camera-streamer for the Pi hardware, 3 spyglass for the ribbon camera on a Pi 5); give the answer on the command line with `--cam-mode ustreamer|camera-streamer|spyglass`. A ribbon camera needs libcamera, so it always gets `camera-streamer` (or `spyglass` on a Pi 5, where camera-streamer does not run). Change `mode:` in `crowsnest.conf` any time, per camera.
- **`crowsnest.conf`** starts with a long comment that explains every option of `[crowsnest]` and `[cam ...]` and links to the full manual: https://github.com/mainsail-crew/crowsnest/blob/master/README.md . Cameras are `[cam 1]` to `[cam 4]` on ports 8080 to 8083 (`/webcam/`, `/webcam2/`, `/webcam3/`, `/webcam4/`).
- **Fluidd** lists the cameras as `Camera`, `Camera 2`, `Camera 3` (and `Camera 4`): the installer adds the `[webcam ...]` sections to `moonraker.conf`. Moonraker is restarted right after, because it reads `moonraker.conf` only at start; if Fluidd still shows fewer cameras, run `sudo systemctl restart moonraker`. Webcam sections you made yourself are left alone.
- **An existing `crowsnest.conf` is never overwritten.** The explained copy is saved next to it as `crowsnest.conf.new`, and the questions are skipped.
- **Ask again later:** `./installer.sh --webcam-setup`, or menu 3 (Add-ons), Webcam (crowsnest), "Set up the cameras again", repeats the questions, keeps a copy of the old file (`crowsnest.conf.wm-before-webcam-setup-...`), writes the new one and restarts the service.

## Update from Fluidd

In Fluidd's software update page the entry `wm_ultra_vanilla_klipper` has an **Update** button. It downloads the new installer; a small service (`wm-pi-update`) then runs `./installer.sh --update --yes` for you, the same as in SSH: backup first, then packages, configs, the Fluidd panel and add-ons, and a restart of Klipper and Moonraker at the end (Fluidd disconnects for about a minute). Nothing is applied while a print is running or paused (Moonraker refuses the update then too), when the installed version already is the new one, or when your user has no passwordless sudo: run `./installer.sh --update` in SSH then. Log: `~/wm-pi-update.log`.

### Updating everything

Three things get new versions on GitHub: this installer, the Fluidd panel (since 2.48.0 in `panel/` of this repository) and the screen boards. One Update button (the entry `wm_ultra_vanilla_klipper`) brings all three.

- **Fluidd panel (2.48.0: part of this repository):** the panel project (Fluidd build, ACE Pro driver and config, its installer and tests) lives in `panel/`, so the one Update entry `wm_ultra_vanilla_klipper` brings the Pi, the screen board and the panel together, always the same release. The update refreshes the Fluidd that the printer serves when it is not the build of the release (the old Fluidd folder is saved first, you hard-refresh the browser). The old download `~/wm-ultra-fluidd-acepro-panel` is no longer used and is left in place; the panel's own update watcher (`wm-panel-update`) is taken out once, and an old `[update_manager wm-ultra-fluidd-acepro-panel]` entry in `moonraker.conf` is taken out too (copies kept).
- **Screen boards (own version, S1.0.0 and up):** the screen has its own version in `SCREEN_VERSION`, a separate series from the Pi. `./installer.sh --update` updates a board that is behind by itself, and skips it when the Pi is older than the board's `SCREEN_NEEDS_PI` line. Set up with: run `./installer.sh --board add` once on the Pi (with `t13dp@<board-ip>`, or without: then it takes the board that announced itself, the one the chamber light points to; the Pi install and update also offer it when such a board is not added yet). It asks for the board's password once and puts the Pi's ssh key on the board. After that `./installer.sh --update-boards` runs the board's own Update (the same script the Update button on its screen runs). Only boards you add are ever touched. The Pi's Update (Fluidd or the screen) updates them after the installer update. **Versions:** the installer saves the Pi, screen and panel versions in Moonraker's database (`wondermaker/versions`). The screen board's **More > System** page shows them as one line (Pi, Screen, Panel) together with the Pi's temperature, power, Klipper and Fluidd state, read from the Pi through Moonraker. The Fluidd Toolheads card shows the same line with an **Update now** button (Pi and screen together, never during a print) and, since 2.47.4 (panel 1.29.1, F-336), a **Check update** button that asks GitHub right away if a new version exists. Since 2.47.4 (F-335) the card's material list shows 220 C for every PLA type. Since 2.47.5 (F-337, screen S1.5.7) a screen board keeps the ZR Tools print view when a print pauses (a tangle, a runout): the install and every screen update set `auto_open_extrude: False` in `KlipperScreen.conf` once, unless you chose a value on the screen's settings page (since 2.47.6, B-113, also when the update was started by the Update button on the screen). Since 2.49.0 (screen S1.5.9, F-339) the Calibration & Tools > Machine page has a **Chamber PID** tile on an Ultra-S.
- **Everything at once:** `./installer.sh --update-all`, or the **Update Pi** button on the screen (More page): it lists what is new (installer, Fluidd panel) and offers **Not now** or **Update now**.
- **Doctor** (`./installer.sh --doctor`) checks all three against GitHub and offers to update what is behind. It skips quietly when the Pi has no internet.


## Backup before every update

`./installer.sh --update` (and every add-on install from the menu) first saves your config, calibration and database to `~/ultra-backup/settings/wm-backup-<model>-before-update-<date>.tgz` and prints its path. The newest 5 of these are kept. Put one back with `./installer.sh --restore <file>` (Backup and restore in the menu). Skip it with `--no-backup`. It is private (mode 600); do not publish it.

## Status page and Network and system

- **Wi-Fi bus (Raspberry Pi 4 Model B on Wi-Fi):** every install and update adds `dtparam=sdio_overclock=25` to `/boot/firmware/config.txt` (a copy is kept in the backup folder). The Wi-Fi chip of the main printer Pi died after a long print and took it off the network; with the bus at 25 MHz instead of 41.7 MHz it ran for days without a hang. Wi-Fi is about 40 percent slower, still plenty for Fluidd. It takes effect at the next reboot. A Pi on a cable, and other Pi models, are left alone.
- **Status** (Check and fix → Status, or `./installer.sh --status`): one read-only page with the version, address, Pi temperature, power flags, disk and memory, Klipper / Moonraker / nginx state, can0 and the CAN ids in the config (placeholders are called out), every add-on's state, the newest backup and the newest log.
- **Network and system** (Advanced → Network and system): **Show** (`--system-info`: host name, time zone, clock, addresses, Wi-Fi, gateway), **Set the time zone** (`--set-timezone America/Toronto`) and **Change the host name** (`--set-hostname name`). Both changes ask first; the host name default is no and warns that `oldname.local` stops working. Nothing restarts.

## Anycubic ACE Pro (optional add-on)

If you have an Anycubic ACE Pro (feeder and dryer), the install asks **"Do you have an Anycubic ACE Pro to connect?"** (default no). Answer yes there, or add it later from the menu (Add-ons) or with `./installer.sh --update --acepro on`. The ACE Pro is only used to load, unload and dry filament; the four toolheads still do the switching.

The ACE Pro driver and its config are in `panel/` of this repository (since 2.48.0; before, they were downloaded from [wm-ultra-fluidd-acepro-panel](https://github.com/ducati1198/wm-ultra-fluidd-acepro-panel)). This installer runs **the panel's own installer** (`panel/installer.sh`) with the default answers: the driver linked into Klipper's `extras` (`ace`, `temperature_ace.py`, `virtual_pins.py`, pointing into `~/wm_ultra_vanilla_klipper/panel/extras`), the four config files `rpi_ace_driver.cfg`, `rpi_ace.cfg`, `rpi_endless.cfg`, `rpi_stats.cfg` with their include lines in `printer.cfg`, and the endless-spool macros. Without an ACE Pro (2.50.8) the same installer adds only `rpi_endless.cfg` and `rpi_stats.cfg` (endless spool works with the toolhead sensors alone). The first 2.48.0 update moves the three links from the old folder to `panel/`. Klipper loads the driver at its next restart, and the ACE Pro is plugged into a USB port of the Pi. The Fluidd Toolheads panel itself is installed by this installer in any case; the ACE parts of that panel appear once Klipper reports an ACE.

Without an ACE Pro none of this is installed. The Doctor checks the folder, the config and the link, and Fix everything repairs them.

**Remove it:** Uninstall → Anycubic ACE Pro, or `./installer.sh --remove acepro`. It runs the project's uninstaller and then removes anything left: the four config files and their include lines (a copy of `printer.cfg` is kept as `printer.cfg.wm-before-acepro-removal-<time>`), the links in Klipper's `extras`, the old download `~/wm-ultra-fluidd-acepro-panel` if it is still there (`panel/` of this repository is never deleted) and its saved settings file. It asks whether to also delete `~/acepro-backup`, the saved copies the ACE installer made (they are the only way to bring the ACE install back; Erase everything deletes them). The Fluidd panel stays: it works without an ACE. Klipper needs a restart afterwards.

## Spoolman (optional add-on)

[Spoolman](https://github.com/Donkie/Spoolman) by Donkie tracks your filament spools; Fluidd shows them. Add it from the menu (Add-ons) or with `./installer.sh --update --spoolman on`. It follows the steps KIAUH uses: downloads Spoolman's latest release (`spoolman.zip`) to `~/Spoolman`, runs its own `scripts/install.sh` (service `Spoolman`, port 7912), adds `[spoolman]` and an update entry to `moonraker.conf` (a copy is kept) and lets Moonraker manage the service (`moonraker.asvc`). Open `http://<Pi address>:7912` to add spools. Remove it with Uninstall → Spoolman: your spool database in `~/.local/share/spoolman` is kept unless you answer yes to its own question (Erase everything deletes it). Not yet tried on a WonderMaker printer.

## Timelapse settings window (WM_TIMELAPSE)

With timelapse and the shell command extension installed, the Fluidd macro **WM_TIMELAPSE** (category Timelapse, cyan) opens a window to set the video **Quality** (Fast, Better, Best), the **Mode** (every layer or by time) and **Head parking**. **Save and restart** saves the choices and restarts Klipper so they take effect (during a print it only saves, it never restarts). **Cancel** closes the window without a restart. On the screen board, **More > Timelapse** opens the same window. The file is `rpi-cfg/rpi_timelapse.cfg` and its helper `scripts/wm_timelapse.py` (copied to `~/printer_data/wm-tools`); the encoder preset stays as `moonraker.conf` sets it.

## Support file button (WM_SUPPORT_BUNDLE)

With the shell command extension installed, the Fluidd macro **WM_SUPPORT_BUNDLE** (category WM Ultra Print) makes one file to download and send for help. It holds the logs, the config (passwords, tokens and Wi-Fi names removed), the versions (installer, Fluidd, panel, Klipper, the firmware of every board), the kernel messages, the network state and the last print (tool map, history, key G-code lines and the G-code file up to 40 MB). When it is ready a window **Support file ready** shows where the file is (Fluidd > Configuration > Other Files) and a green **Download file** button. Older support files are deleted. It does not run while a print is running. The same file can be made from the command line with `./installer.sh --support-bundle` (without the Fluidd extras).

## Klippain Shake&Tune (add-on, on by default)

[Klippain Shake&Tune](https://github.com/Frix-x/klippain-shaketune) by Frix-x makes input shaper and vibration graphs. **A new install adds it by itself** (it is not asked; `./installer.sh --shaketune off` skips it). An existing install keeps what it chose: add it later from the menu (Add-ons) or with `./installer.sh --update --shaketune on`. Its five commands (`AXES_MAP_CALIBRATION`, `AXES_SHAPER_CALIBRATION`, `COMPARE_BELTS_RESPONSES`, `CREATE_VIBRATIONS_PROFILE`, `EXCITATE_AXIS_AT_FREQ`) are in their own Fluidd macro category **Shake&Tune** (brown) after RPI Calibration. The installer follows the maker's install steps but never restarts Klipper or Moonraker: it installs `libopenblas-dev`, clones the pinned version to `~/klippain_shaketune`, installs its Python packages in `~/klippy-env`, links it into Klipper's extras (only if it imports), adds `shaketune.cfg` and `[include shaketune.cfg]` to `printer.cfg` (a copy is kept) and a Fluidd update entry. Restart Klipper from Fluidd afterwards. It uses the `[resonance_tester]` and accelerometer already in WonderMaker's config. Not yet tried on a WonderMaker printer. Remove it with Uninstall → Shake&Tune. From 2.29.1 the Shake&Tune folder sits on branch `main`, so Fluidd's update manager shows it as valid (before, it said INVALID, "Detached HEAD detected"); the next `./installer.sh --update` repairs an older install.

## Remote access add-ons: Obico, OctoApp, OctoEverywhere (optional)

Three optional services that let you watch and control the printer from outside the house, from a phone app, and get notifications. Each is made by someone else, needs an account of yours, and sends data to its own service: install only what you want. They are not part of the install questions: add them from the menu (Add-ons) or use `--obico on`, `--octoapp on`, `--octoeverywhere on` (`off` to skip). All three are installed **next to** WonderMaker's Klipper and Moonraker: each gets its own Python environment, so the Python environments used by Klipper and Moonraker are not touched.

| Add-on | Installed with | Link it to your account |
|---|---|---|
| **Obico** | `git clone` of moonraker-obico, then its own plain `./install.sh`. Obico asks you itself which server to use (app.obico.io or your own) and links the printer | its installer shows the 6-digit code |
| **OctoApp** | OctoApp's own method 1c: `git clone` then `./install.sh <moonraker.conf> moonraker.service` | open the OctoApp phone app on the same network; it registers by itself |
| **OctoEverywhere** | `git clone` then `./install.sh <moonraker.conf> moonraker.service` | its installer prints a link to open in a browser |

Obico, like OctoApp and OctoEverywhere, asks its own questions, so the installer only starts it when you run it in a terminal without `--yes`. Otherwise it downloads it and prints the command to finish: `cd ~/moonraker-obico && ./install.sh`.

OctoApp and OctoEverywhere ask questions while they install, so the installer only starts them when you run it in a terminal without `--yes`. Otherwise it downloads them and prints the exact command to finish (`cd ~/octoapp && ./install.sh ~/printer_data/config/moonraker.conf moonraker.service`).

**Why these work with this Klipper and Moonraker.** The checks I could do without a printer:
- OctoApp's and OctoEverywhere's code that finds Moonraker (it reads `moonraker.service` and its `moonraker.env`) was run against this repository's `moonraker.service`, and finds `~/printer_data/config/moonraker.conf`.
- WonderMaker's `printer.cfg` already has what Obico's macros use: `[pause_resume]`, `[respond]`, `[virtual_sdcard]`, `[display_status]`, `[exclude_object]`, and the `PAUSE`, `RESUME` and `CANCEL_PRINT` macros. Upstream Klipper supports `action_call_remote_method`.
- WonderMaker's `moonraker.conf` trusts `127.0.0.0/8`, which is where the add-ons connect from.

**Tested on a real Pi:** these three installers have been run on the Raspberry Pi of a WonderMaker ZR Ultra-S with this repository and work.

**Things to know**
- Each add-on adds an `[update_manager ...]` section to `moonraker.conf`. The Klipper and Moonraker of this install are source copies, not git clones, so Fluidd may list them as not updatable or invalid. Do not press update on those two; use `./installer.sh --update`.
- `./installer.sh --update` does not run these installers again once installed; update them from Fluidd or with `git pull` in their folder. `--doctor` checks they are downloaded and running.
- `./installer.sh --uninstall` does not remove them (they are linked to your accounts). Use `cd ~/octoapp && ./uninstall.sh`, `cd ~/octoeverywhere && ./uninstall.sh`, or the Uninstall steps in `~/moonraker-obico/README.md`.

## The menu

`./installer.sh` with no options at a terminal always opens a numbered menu, also on a Pi where nothing is installed yet (choose **1) Install or reinstall** there). `./installer.sh --menu` opens it any time; `./installer.sh --install`, or any other option, skips the menu and does that one thing. Each menu entry runs the same installer option you could type yourself, so nothing works differently from the command line.

```
WonderMaker Ultra Raspberry Pi replacement - installer 1.12.0
  Klipper: active   Moonraker: active   nginx: active
  3 new change(s) on GitHub (version 1.6.1). Choose 2 to see them and update.

   1) Install or reinstall         Sets up Klipper, Moonraker and Fluidd; asks a few plain questions
   2) Update                       See what is new, then download the newest version and update (your printer_data is kept)
   3) Add-ons                      Touchscreen, webcam, timelapse, shell command, Klippain Shake&Tune, Spoolman, Anycubic ACE Pro, Obico, OctoApp, OctoEverywhere
   4) Check and fix                Doctor, repair, hardware test, status page
   5) Backup and restore           Save and restore config, calibration and database
   6) Uninstall                    Remove any add-on, Fluidd, Moonraker, Klipper, your data, or erase everything
   7) Advanced                     First start, start or stop Klipper, support bundle, last log, network and system, load cell board
   8) Dry run of the install       Asks the same questions, shows every change, changes nothing
   0) Exit
```

- **Klipper is restarted** at the end of every install and update, and the installer waits for "ready". It is never started this way when it is off (a fresh install): `--first-start` does that after the connection check.
- **Update** works without git: *Update now* runs `./installer.sh --get-latest` (a `git pull` in a clone, the GitHub download otherwise) and then the update. On a Pi where nothing is installed yet it says so instead of failing. **Dry run** is `./installer.sh --install --dry-run`.
- **Progress bars:** the install shows "Step N of 14" with a percent bar, the update "Update step N of 8", and *All programs* / *Erase everything* "Removing <name> (step N of M)". Slow steps print "still working" with the elapsed time every 30 seconds.
- **Status on top:** the version, whether Klipper, Moonraker and nginx are running, and (if the Pi is online) whether GitHub has newer changes.
- **A print stops changes:** while a print is running the menu says so and every entry that changes something refuses, as the command line does. Looking (status, quick check) still works.
- **Add-ons** shows `[installed]`, `[running]` or `[not installed]` for each add-on. Pick one to install it, or to remove it after a confirmation (`./installer.sh --remove obico|octoapp|octoeverywhere|shell-command|shaketune|spoolman|acepro`). Removing uses the makers' own uninstallers where they have one; your account on their website stays. Removing Obico also removes the include line it added to `printer.cfg` (a copy is saved first), because Klipper would not start with it pointing at a deleted file. Removing the shell command extension is refused while `printer.cfg` still has a `[gcode_shell_command ...]` section.
- **Backup and restore:** *Restore a backup* shows the folder the backups are kept in (`~/ultra-backup/settings`) and lists the backup files there, newest first, with size and date. Press the number of the one you want; a safety copy of the current settings is made before anything is replaced. The last number lets you type the path of a backup file somewhere else.
- **Uninstall** (menu entry 6) lists everything the installer puts on the Pi, each with `[installed]` or `[not installed]`. Pick a number to see what goes and confirm; nothing changes before you confirm. The same removals work from the command line with `./installer.sh --remove NAME`:

  | NAME | What it removes |
  |---|---|
  | `screen` | KlipperScreen: runs its own `scripts/Uninstall.sh` first (the ZR Tools macros and `zr_screen.conf` stay) |
  | `webcam` | runs crowsnest's own `make uninstall` first, then removes the service and `~/crowsnest` (your `crowsnest.conf` stays; crowsnest asks for a reboot afterwards) |
  | `timelapse` | the timelapse component and `~/moonraker-timelapse`; the `[timelapse]` section in `moonraker.conf` is commented out (a copy is saved) |
  | `shell-command` | the gcode shell command extension (refused while `printer.cfg` still uses it) |
  | `obico`, `octoapp`, `octoeverywhere` | OctoApp and OctoEverywhere: their own `./uninstall.sh` runs first (at a terminal it asks you its own questions). Obico has no uninstall script (`./install.sh -u` only prints the steps), so the installer does exactly the steps it lists: stop, disable and delete the service, `reset-failed`, delete `~/moonraker-obico` and its environment, and remove the two include lines. Your account on their website stays |
  | `fluidd` | the Fluidd web page (with the Toolheads panel) and its nginx site; `./installer.sh --update` puts it back |
  | `moonraker`, `klipper` | the service, the program folder and its Python environment; `~/printer_data` stays |
  | `data` | `~/printer_data` and `~/TM_T1` (config, calibration, database, gcode files, factory settings). A backup is made first and you must type `DELETE` |
  | `system` | the services, nginx files and can0 rule listed in the install record (same as `--uninstall`) |
  | `cleanup` | a page of installer-made files with their sizes, see below |
  | `all` | **All programs** (menu entry "All programs"): every program above and the system files, but not `data`, not `cleanup` and not NetworkManager. It lists what is installed, then you must type `REMOVE`. At the end it lists what is still on the Pi and how to remove it. Your printer data, backups and installer files are not touched |
  | `erase` | everything: every program, the system files, NetworkManager switched back (if the installer switched it), **your printer data** (`~/printer_data`, `~/TM_T1`), and every installer file (backups, support bundles, logs, the copy from the old board, moved-aside folders, saved copies, the records). **No backup is made.** Only the installer folder stays, and the log of the run itself. It lists everything first and you must type `ERASE` |

  A running print blocks all of them.

  **Clean up installer files** (`./installer.sh --remove cleanup`) lists these groups with their size, and you delete them one at a time. Your printer data is never in the list. Groups that may hold the only copy of something need you to type `DELETE`; the others ask y/n.

  | Group | What it is | Confirmation |
  |---|---|---|
  | Settings backups | `~/ultra-backup/settings` (backups and the safety copies made before a restore or a data delete) | type `DELETE` |
  | Support bundles | `~/wm-support-*.tgz` | y/n |
  | Installer logs | `~/wm-install-logs`, the log of each run that changed something | y/n |
  | Staged software | `~/wm-stage`, the copy of klipper, moonraker and data an install unpacked from (rebuilt on the next install) | type `DELETE` |
  | Folders moved aside | `~/wm-rpi-backup/old-*`, the old klipper, moonraker and printer_data folders an install moved out of the way | type `DELETE` |
  | Old Fluidd copies | `~/wm-rpi-backup/fluidd-*` | type `DELETE` |
  | Config safety copies | files like `printer.cfg.wm-model-bak` in your config folder | y/n |
  | Add-on download copies | the panel download cache and Obico, OctoApp or OctoEverywhere folders that have no service installed | y/n |
  | Installer records | `~/wm-rpi-backup` (saved answers and the install record; afterwards the installer no longer knows what is installed) | type `DELETE` |
  | The installer folder | the repository folder this script is in | type `DELETE` |
- **Advanced → Start Klipper again** (`./installer.sh --start-klipper`) undoes *Stop Klipper*: it enables Klipper at boot and starts it now, without the hardware checks. *First start* does the same after checking the main board and can0.
- **NetworkManager:** the installer no longer offers it (2.30.0). The Add-ons and Uninstall menus do not list it and `--network-manager` is gone. A Pi that an older installer switched to NetworkManager is switched back to dhcpcd by **Uninstall → Erase everything**. The screen board uses its own Wi-Fi page (`wpa_supplicant`), so it does not need NetworkManager. If the network does not come back after a reboot: plug in a cable, or `sudo nmtui` on the Pi.
- **Logs:** every run that changes something (install, update, repair, remove, restore, undo, uninstall, first start, start or stop Klipper, doctor, backup, hardware test) is written to `~/wm-install-logs/installer-<what>-<date>.log`, and its path is printed at the end. At a terminal the installer runs itself inside `script`, so the screen behaves exactly as before (colours, prompts, the add-ons' own questions) and everything shown is recorded; without a terminal the output is copied with `tee`. In the file, colour codes are removed, progress bars are reduced to their last line, and passwords and tokens are replaced by `<removed>`. The folder and files are private (`700` / `600`), the newest 20 logs are kept, `./installer.sh --show-log` shows the newest one, and `--support-bundle` includes it (with private addresses removed too). Dry runs, read-only checks and the menu itself write no log. Delete the logs under Uninstall → Clean up installer files.
- **Deleting needs no manual sudo:** when a file or folder cannot be deleted as the Pi user (an uninstaller that ran as root can leave root-owned files, for example `~/octoeverywhere-env`), the installer retries with `sudo` and says so. It also removes what the add-ons leave next to their folders: `~/crowsnest-env`, `~/octoapp-installer.log`, `~/octoeverywhere-installer.log` and the add-on's own files in your config folder. Nothing is removed without a confirmation first: a y/n, or typing `DELETE` or `REMOVE` for the bigger ones.
- **Official uninstallers first:** every removal that has an official uninstaller runs it first (KlipperScreen, crowsnest, OctoApp, OctoEverywhere). The installer then checks the result and finishes anything left (service file, folders), so a failed official uninstaller does not leave a half-removed add-on. It also removes the add-on's `[update_manager ...]` section from `moonraker.conf` (a copy is kept), so Fluidd stops listing it. Moonraker timelapse and the shell command have no uninstaller; their files are removed by the installer.
- **PolKit warning:** if Fluidd shows "PolKit warnings detected" (Moonraker says `org.freedesktop.packagekit.* is not registered`), the cause is the missing `packagekit` package. The installer checks for this after every install, update and repair, every time the menu opens, and in `--doctor`. It asks Moonraker for its warnings; when it finds this one it installs PackageKit, installs Moonraker's PolicyKit rule, restarts Moonraker and looks again. During a print it only tells you. If PackageKit cannot be installed (no internet), it sets `enable_system_updates: False` in `moonraker.conf` (a copy is saved), so Moonraker stops managing Debian packages.
- **KIAUH:** if `~/kiauh` exists the menu warns you. KIAUH installs its own Klipper and Moonraker and would replace the pinned versions of this installer, which manages them itself.
- `./installer.sh --webcam on|off` and `--timelapse on|off` (with `--update`) are the matching options for those two add-ons.
