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
