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
