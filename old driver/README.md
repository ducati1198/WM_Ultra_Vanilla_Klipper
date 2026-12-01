# Old driver (factory files, kept for reference)

These are the files that WonderMaker's factory image used for the load cell and the heaters, before this repository moved to a plain-Python load cell driver:

| File | What it was |
|---|---|
| `cs1237.cpython-39-aarch64-linux-gnu.so` | the factory load cell driver (compiled) |
| `cs1237.py` | the open-source `cs1237.py` that shipped next to it (not used while the `.so` was present) |
| `hx711`, `heater_air_core`, `heater_feng`, `xy_offset_calibrator_core` (`.so`) | compiled modules that no configuration of the Ultra / Ultra-S uses |
| `heater_air.py`, `xy_offset_calibrator.py` | small wrappers for two of those compiled modules; no config section loads them |

The Ultra and the Ultra-S had identical copies of all of these, so they are stored once.

**They are not installed and not used.** The installer ships the readable `cs1237.py` in `factory/<model>/klipper/klippy/extras/` instead; it sends the same commands to the CELL board.

These files are kept for reference and so their checksums can be checked. `modules.sha256` and `SHA256SUMS` hold the checksums, so files taken from your own printer can still be verified.

Takedown note: as in `factory/README.md`, if WonderMaker or any rights holder asks, the binaries will be removed; the checksums stay.
