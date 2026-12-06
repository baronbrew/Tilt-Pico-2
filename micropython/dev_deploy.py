#!/usr/bin/env python3
"""Run the app from micropython/tilt_pico_app on a Pico W without building firmware.

main.py is now too large for the Pico to compile from source and still reserve the 32 KB
TLS block it needs for HTTPS, so syncing the source folder with MicroPico and resetting
fails at boot with a MemoryError. This script instead:
  1. precompiles main.py on the PC with mpy-cross into tilt_app.mpy,
  2. copies the other modules (as source), tilt_app.mpy and a one-line main.py
     ("import tilt_app") to the Pico,
  3. resets the Pico so the app starts.
Files already on the Pico (wifi.json, config-*.json, DAC.json, log.csv) are left alone.
Don't upload main.py from MicroPico afterwards: it would replace the one-line stub.

Firmware builds are unaffected: there main.py is frozen into flash.
The Pico must be running stock MicroPython: on a Tilt Pico firmware the frozen main.py runs in
place of the one on the filesystem, so the deployed app never starts. Flash stock MicroPython
1.29 first, or rebuild the firmware instead.

Setup (once):  pip install mpremote mpy-cross==1.29.0.post2
  (mpy-cross must match the MicroPython version on the Pico: 1.29 here)
Usage:         python micropython/dev_deploy.py [--port COM3] [--march armv6m]
  --port   serial port of the Pico (default: auto-detect)
  --march  armv6m for Pico W (RP2040, default); armv7emsp for Pico 2 W (RP2350)
  --clean  remove the dev files from the Pico instead, so the firmware's frozen app runs again
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, 'tilt_pico_app')


def run(args):
    print('> ' + ' '.join(args))
    subprocess.run(args, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--port', default='auto')
    parser.add_argument('--march', default='armv6m')
    parser.add_argument('--clean', action='store_true')
    args = parser.parse_args()

    modules = sorted(f for f in os.listdir(APP) if f.endswith('.py') and f != 'main.py')
    mpremote = [sys.executable, '-m', 'mpremote', 'connect', args.port]

    if args.clean:
        cmd = list(mpremote)
        for name in modules + ['main.py', 'tilt_app.mpy']:
            # rm fails on a missing file, so check first
            cmd += ['exec', "import os\ntry:\n    os.remove('%s')\nexcept OSError:\n    pass" % name, '+']
        cmd += ['exec', 'import os; print(os.listdir())', '+', 'reset']
        run(cmd)
        return

    tmp = tempfile.mkdtemp()
    try:
        src = os.path.join(tmp, 'tilt_app.py')
        mpy = os.path.join(tmp, 'tilt_app.mpy')
        stub = os.path.join(tmp, 'main.py')
        shutil.copy(os.path.join(APP, 'main.py'), src)
        run([sys.executable, '-m', 'mpy_cross', '-march=' + args.march, src, '-o', mpy])
        with open(stub, 'w') as f:
            f.write('import tilt_app\n')
        cmd = list(mpremote)
        for name in modules:
            cmd += ['cp', os.path.join(APP, name), ':' + name, '+']
        cmd += ['cp', mpy, ':tilt_app.mpy', '+', 'cp', stub, ':main.py', '+', 'reset']
        run(cmd)
        print('Deployed. The Pico is restarting with the app from ' + APP)
    finally:
        shutil.rmtree(tmp)


if __name__ == '__main__':
    main()
