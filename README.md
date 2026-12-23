# Tilt-Pico-2

MicroPython firmware for the Tilt Pico (Raspberry Pi Pico W / Pico 2 W).

## Building Firmware (macOS)

Prebuilt `.uf2` binaries for the original Pico W (`RPI_PICO_W`) are under `micropython/ports/rp2/modules/builds/`. To build a frozen `.uf2` firmware image from source for either **Raspberry Pi Pico W** (`RPI_PICO_W`) or **Raspberry Pi Pico 2 W** (`RPI_PICO2_W`):

### 1. Install build prerequisites
```bash
xcode-select --install   # if not already installed
brew install cmake git
brew install --cask gcc-arm-embedded
```

### 2. Clone MicroPython and build `mpy-cross`
```bash
git clone https://github.com/micropython/micropython.git
cd micropython
make -C mpy-cross
```

### 3. Pull board submodules
Set `BOARD` to `RPI_PICO_W` (Pico W) or `RPI_PICO2_W` (Pico 2 W):
```bash
cd ports/rp2
export BOARD=RPI_PICO2_W   # or RPI_PICO_W
make BOARD=$BOARD submodules
```

### 4. Build the `.uf2`
From `micropython/ports/rp2`, using this repository's `manifest.py`:
```bash
make -j$(sysctl -n hw.ncpu) BOARD=$BOARD \
  FROZEN_MANIFEST=/path/to/Tilt-Pico-2/manifest.py
```
The compiled firmware is written to `build-$BOARD/firmware.uf2`.

### 5. Flash to the Pico
Hold the **BOOTSEL** button while plugging the Pico into USB so it mounts as `RPI-RP2` (Pico W) or `RP2350` (Pico 2 W), then copy the firmware over:
```bash
# Pico W
cp build-RPI_PICO_W/firmware.uf2 /Volumes/RPI-RP2/ && sync

# Pico 2 W
cp build-RPI_PICO2_W/firmware.uf2 /Volumes/RP2350/ && sync
```
The Pico will reboot automatically and start running Tilt Pico.

## Building Firmware (Raspberry Pi / Linux)

The same build works on a Raspberry Pi (tested on Raspberry Pi OS bookworm, 64-bit) or another
Debian-based Linux machine.

### 1. Install build prerequisites
```bash
sudo apt update
sudo apt install -y git cmake build-essential python3 \
  gcc-arm-none-eabi libnewlib-arm-none-eabi libstdc++-arm-none-eabi-newlib
```

### 2. Clone this repository and MicroPython, and build `mpy-cross`
```bash
cd ~
git clone https://github.com/baronbrew/Tilt-Pico-2.git
git clone https://github.com/micropython/micropython.git
cd micropython
make -C mpy-cross
```

### 3. Pull board submodules
```bash
cd ~/micropython/ports/rp2
export BOARD=RPI_PICO_W   # or RPI_PICO2_W
make BOARD=$BOARD submodules
```

### 4. Build the `.uf2`
```bash
cd ~/Tilt-Pico-2 && git pull     # get the latest app code
cd ~/micropython/ports/rp2
make -j4 BOARD=$BOARD FROZEN_MANIFEST=$HOME/Tilt-Pico-2/manifest.py
```
The compiled firmware is written to `~/micropython/ports/rp2/build-$BOARD/firmware.uf2`. Build the
other board by running steps 3 and 4 again with the other `BOARD`; each board gets its own build
folder.

- **Use a plain MicroPython checkout.** `manifest.py` freezes the app straight from
  `micropython/tilt_pico_app` in this repository, so don't copy the app files into MicroPython's
  own `~/micropython/ports/rp2/modules` folder. If copies are there too, the build fails with
  "redefinition" errors.
- **Updating MicroPython:** `cd ~/micropython && git pull`, then run steps 3 and 4 again. If the
  build fails after an update, delete the `build-$BOARD` folder and rebuild.

### 5. Copy the firmware off the Pi and flash it
From your computer, copy the file over the network, for example:
```bash
scp pi@<raspberry_pi_hostname>.local:micropython/ports/rp2/build-RPI_PICO_W/firmware.uf2 .
```
Then flash it as in step 5 of the macOS instructions: hold **BOOTSEL** while plugging in the Pico,
and copy `firmware.uf2` to the `RPI-RP2` (Pico W) or `RP2350` (Pico 2 W) drive. This works the same
way on Windows, macOS and Linux.

## DAC firmware (branch `Tilt-Pico-2-DAC`)

An alternate Tilt Pico firmware that outputs one Tilt's temperature and specific gravity as 0–10 V
analog voltages, through an M5Stack DAC 2 Unit. Everything else the standard Tilt Pico does (app
sync, cloud logging, local logging, the web API) still works.

`/info` reports `"firmware_variant": "DAC"` on this firmware, so the app can tell it apart from the
standard firmware. The version number (`tilt_pico_version`) is the same as the standard build it's
based on (1009).

### Hardware

- **Pico:** Raspberry Pi Pico W (RP2040). A Pico 2 W (RP2350) build is also made, but hasn't been
  tested on hardware.
- **DAC:** M5Stack DAC 2 Unit, SKU U012-B (GP8413 chip). It has two 15-bit outputs, set to the
  0–10 V range.
- **Wiring** (I2C0 at 100 kHz):

  | Grove wire | Signal | Pico W pin | Label on the board |
  |---|---|---|---|
  | Yellow | SDA | Pin 6 | GP4 |
  | White | SCL | Pin 7 | GP5 |
  | Black | GND | Pin 8 | GND |
  | Red | 5 V | Pin 40 | VBUS |

  - **VBUS (pin 40)** is 5 V from the USB port, so it only works when the Pico is powered over USB.
    Use VSYS (pin 39) if the Pico is powered another way.
  - **Not 3V3 (pin 36):** the DAC needs 5 V to produce 10 V outputs.
- **I2C address:** the firmware uses whichever address from 0x58–0x5F answers, preferring the
  M5Stack default, 0x59. If the unit isn't found, the firmware looks for it again every 30 s.

### Outputs

| Output | Value | Scale | Resolution |
|---|---|---|---|
| V0 | Temperature | 0 V = 0 °F, 10 V = 220 °F | 15 mV per 0.33 °F |
| V1 | Specific gravity | 0 V = 0.789, 9.99 V = 1.122 | 15 mV per 0.0005 SG |

- **Formulas:** `V0 mV = temp_F × 15 / 0.33` and `V1 mV = (SG − 0.789) × 30000`.
- **Clamping:** values outside the range are clamped to 0 or 10 V. For example, a Tilt in factory
  calibration mode reporting 999 °F reads 10 V.
- **Tilt HD:** HD readings (minor > 5000) are converted to °F and SG first, in tenths of a degree
  and 0.0001 SG, so they use the same scales.
- **Calibration:** the firmware applies the calibration points from the Tilt's config file, matched
  by the Tilt's MAC address. If there's no config file, or no points in it, raw values are output.
  Calibration changes from the app's `/sync` take effect on the next reading.
- **Updates:** the outputs change whenever a new reading arrives from the selected Tilt. If the
  Tilt goes out of range, the last values are held.

### Choosing the DAC Tilt

The DAC follows one Tilt. To choose it:

1. Power up (or reboot) the Pico, keeping other Tilts out of range.
2. Within 2 minutes, hold the Tilt against the Pico. The Tilt's cap end works best, held against
   the antenna end of the Pico (the end opposite the USB port).
3. The first reading at **−28 dBm or stronger** selects it.

What happens then:

- **LED:** one short flash for each strong reading, then **three quick flashes** when the Tilt is
  set.
- **Saved to `DAC.json`:** the Tilt's color and MAC are stored, so the choice survives a power
  cycle.
- **Selection closes:** right after a Tilt is set, and 2 minutes after boot if one was already
  chosen. After that, no other Tilt can take over until the next reboot. If no Tilt has ever been
  chosen, selection stays open.
- **Local logging:** see [Logging and the clock](#logging-and-the-clock).
- **Confirmation beacon:** for 60 s the Pico's iBeacon changes so the app can confirm the color.

  | Field | Value |
  |---|---|
  | UUID | `a495bc02-c5b1-4b44-b512-1370f02d74de` (the Pico's normal UUID) |
  | Major | `998` |
  | Minor | Color number, plus 10 for a Tilt HD |

  | Color | RED | GREEN | BLACK | PURPLE | ORANGE | BLUE | YELLOW | PINK |
  |---|---|---|---|---|---|---|---|---|
  | Minor | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
  | Minor (HD) | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |

  After 60 s the normal beacon comes back.

### Logging and the clock

- **Auto-created config:** when a Tilt with no config file is chosen, the firmware creates
  `config-15-<COLOR>_<mac>.json` (for example `config-15-BLUE-HD_e4afea0ef85d.json`). It logs
  locally to `log.csv` every 15 minutes, with no cloud URLs and beer name `DAC`.
- **Existing config:** if the Tilt already has a config file, local logging is turned on in it.
- **App sync:** when the app syncs a Tilt, other config files with the same MAC are removed, so the
  Tilt doesn't log twice.
- **No internet:** local logging works without a time sync. Until the clock is set, timestamps
  count from 2000-01-01 00:00 (Excel serial date 36526), and cloud posts wait for the time sync.

### `DAC.json`

Stored on the Pico's filesystem:

```json
{"color": "BLUE-HD", "mac": "e4afea0ef85d", "trim": [[1.013, 5.0], [1.00646, 21.85]]}
```

- **`color`, `mac`:** the DAC Tilt. They're set by choosing a Tilt, as above.
- **`trim`** (optional): per-unit gain correction. Its format is `[[gain, offset_mv] for V0,
  [gain, offset_mv] for V1]`, where `actual output = gain × requested + offset`. The firmware
  inverts this, so the output matches the requested voltage.
  - Gains outside 0.8–1.2 are ignored.
  - No `trim` means a gain of 1 and an offset of 0.
  - Choosing a different Tilt keeps the trim.
  - The trim belongs to the DAC unit but is stored on the Pico. If the unit moves to another Pico,
    or `DAC.json` is deleted, it must be measured again.

### HTTP API (DAC additions)

All requests are `GET http://<pico_ip_address>/...` and return JSON. Paths are case-sensitive.

#### `/dac`: status

```json
{"dac_found": true, "dac_i2c_address": "0x59", "selection_open": false,
 "dac_tilt": {"color": "BLUE-HD", "mac": "e4afea0ef85d", "trim": [[1.0, 0.0], [1.0, 0.0]]},
 "trim": [[1.0, 0.0], [1.0, 0.0]], "test_mv": null,
 "color": "BLUE-HD", "mac": "e4afea0ef85d", "rssi": -28, "reading_time": 1796594648,
 "temp_f": 59.9, "sg": 1.0572, "v0_temp_mv": 2722.7, "v1_sg_mv": 8046.0,
 "temp_calibrated": false, "sg_calibrated": false,
 "calibration_file": "config-15-BLUE-HD_e4afea0ef85d.json"}
```

| Field | Meaning |
|---|---|
| `dac_found` | The DAC unit is answering on I2C. |
| `selection_open` | A Tilt can still be chosen. `false` means reboot the Pico to change it. |
| `dac_tilt` | The contents of `DAC.json`. `{}` if no Tilt has been chosen. |
| `trim` | Trim in use, `[1.0, 0.0]` per channel if none. |
| `test_mv` | Level held by `/DAC-test-output`. `null` during normal output. |
| `temp_f`, `sg` | Values being output, after calibration. |
| `v0_temp_mv`, `v1_sg_mv` | Requested output voltages, in mV. |
| `temp_calibrated`, `sg_calibrated` | Whether calibration points were applied. |

The reading fields (`color` through `calibration_file`) appear once the DAC Tilt has been heard
since boot.

#### `/DAC-test-output?mv=<level>`: hold a test voltage

Holds **both** V0 and V1 at `<level>` mV (0–10000), with **no trim**, so they can be measured.

- **Ending it:** `mv=off` returns to normal output. Otherwise normal output resumes after 10
  minutes.
- **Reply:** `{"result": "Success: V0 and V1 held at 2000.0 mV (no trim) for up to 600 s",
  "test_mv": 2000.0}`.
- **Errors:** `{"result": "Error: ..."}` if the level is out of range or the DAC isn't found.

#### `/DAC-set-gain`: set the per-unit gain from meter readings

```
/DAC-set-gain?temp-v0-2000=<reading>&temp-v0-8000=<reading>&SG-v1-2000=<reading>&SG-v1-8000=<reading>
```

| Parameter | Reading of |
|---|---|
| `temp-v0-2000` | V0 while `/DAC-test-output?mv=2000` is on |
| `temp-v0-8000` | V0 while `/DAC-test-output?mv=8000` is on |
| `SG-v1-2000` | V1 while `/DAC-test-output?mv=2000` is on |
| `SG-v1-8000` | V1 while `/DAC-test-output?mv=8000` is on |

Parameter names can be any case.

**Readings:**
- **Units:** volts (`2.026`) or millivolts (`2026`). Anything under 20 is taken as volts.
- **Partial requests:** a reading is kept until the other reading for its channel arrives. Any
  subset can be sent per request, and V0 and V1 can be set at separate times.
- **Not saved across reboots:** a reading still waiting for its pair is lost if the Pico reboots.

**Calculation:** once a channel has both readings,
`gain = (reading_8000 − reading_2000) / 6000` and `offset = reading_2000 − gain × 2000` (in mV).
The result is saved to `DAC.json` and used right away.

**Rejected pairs:** a pair giving a gain outside 0.8–1.2 or an offset over ±500 mV isn't saved.
Both readings for that channel are discarded and must be sent again.

**Reset:** `reset=v0`, `reset=v1` or `reset=all` removes the trim, so the channel uses a gain of 1
and an offset of 0.

**Reply:**
```json
{"result": "Success: V0 updated", "updated": ["V0"], "trim": [[1.013, 0.0], [1.0, 0.0]],
 "waiting_for": [], "test_mv": 2000.0}
```

| Field | Meaning |
|---|---|
| `result` | Starts with `Success:` or `Error:`. `Success: reading saved, waiting for the other point` means a pair is incomplete. |
| `updated` | Channels whose trim changed in this request. |
| `trim` | Trim now in use. |
| `waiting_for` | Readings still needed to complete a channel that has only one. |
| `test_mv` | Current test level, or `null`. |

**Example app flow:**
1. `/DAC-test-output?mv=2000`, then measure V0 and V1. Send
   `/DAC-set-gain?temp-v0-2000=…&SG-v1-2000=…`.
2. `/DAC-test-output?mv=8000`, then measure again. Send
   `/DAC-set-gain?temp-v0-8000=…&SG-v1-8000=…`.
3. `/DAC-test-output?mv=off`.
4. Optional: check `/dac` while a known Tilt reading is being output.

Readings must be taken while the matching test level is on. The Pico can't tell where a number
came from.

#### `/info`

`/info` adds two fields on this firmware: `"firmware_variant": "DAC"` and `"dac_tilt"` (the
contents of `DAC.json`).

### Firmware files and building

- **Prebuilt firmware** (MicroPython 1.29), in `micropython/ports/rp2/modules/builds/micropython 1.29/`:
  - Pico W: `tiltpico-firmware-v1009-DAC-picow.uf2`
  - Pico 2 W: `tiltpico-firmware-v1009-DAC-pico2w.uf2`
- **Source:** the DAC code is in `micropython/tilt_pico_app/`: `dac.py` (the driver) and the
  `dac_*` functions in `main.py`. Settings such as the pins, the −28 dBm threshold and the 2-minute
  window are constants near the top of `main.py`.
- **Building:** follow the build instructions above, using a checkout of this branch. To keep the
  standard and DAC builds side by side, give the DAC its own checkout and build folder:
  ```bash
  git -C ~/Tilt-Pico-2 worktree add ~/Tilt-Pico-2-DAC Tilt-Pico-2-DAC   # once
  cd ~/Tilt-Pico-2-DAC && git pull
  cd ~/micropython/ports/rp2
  make -j4 BOARD=$BOARD BUILD=build-DAC-$BOARD FROZEN_MANIFEST=$HOME/Tilt-Pico-2-DAC/manifest.py
  ```
  The output is `build-DAC-$BOARD/firmware.uf2`.
- **Testing without building:** `micropython/dev_deploy.py` runs the app from source on a Pico.
  The Pico must be running **stock** MicroPython 1.29, because a Tilt firmware's frozen `main.py`
  runs instead of the deployed one.
