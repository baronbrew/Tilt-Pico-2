# Driver for the M5Stack DAC 2 Unit (SKU U012-B, chip GP8413): two 15-bit outputs, 0-10V.
# Register map (GP8413): 0x01 = output range (0x11 = 0-10V), 0x02 = channel 0 (V0),
# 0x04 = channel 1 (V1). Each channel takes the 15-bit code shifted left by 1, low byte first.
from machine import I2C, Pin

REG_RANGE = 0x01
RANGE_10V = 0x11
REG_CHANNEL = (0x02, 0x04)
MAX_CODE = 0x7FFF
FULL_SCALE_MV = 10000

# Value -> millivolt mappings (both linear, clamped to 0-10V)
# SG:   0V = 0.789, 9.99V = 1.122  (15 mV per 0.0005 SG  => 30000 mV per 1.000 SG)
# Temp: 0V = 0 F,   10V = 220 F    (15 mV per 0.33 F     => 10000/220 mV per F)
SG_ZERO = 0.789
SG_MV_PER_UNIT = 15 / 0.0005
TEMP_ZERO_F = 0.0
TEMP_MV_PER_F = 15 / 0.33

def clamp_mv(mv):
    if mv < 0:
        return 0
    if mv > FULL_SCALE_MV:
        return FULL_SCALE_MV
    return mv

def sg_to_mv(sg):
    return clamp_mv((sg - SG_ZERO) * SG_MV_PER_UNIT)

def temp_to_mv(temp_f):
    return clamp_mv((temp_f - TEMP_ZERO_F) * TEMP_MV_PER_F)

class DAC2:
    # trim: per channel (gain, offset_mv) measured on this unit: actual = gain * set + offset.
    # set_mv() inverts it so the output matches the requested voltage.
    def __init__(self, i2c_id=0, sda=4, scl=5, freq=100000, trim=None):
        self.i2c = I2C(i2c_id, sda=Pin(sda), scl=Pin(scl), freq=freq)
        # The unit's address is selectable (0x58-0x5F, M5Stack default 0x59): use whichever answers
        found = [a for a in self.i2c.scan() if 0x58 <= a <= 0x5F]
        if not found:
            raise OSError('DAC2 unit not found on I2C')
        self.addr = 0x59 if 0x59 in found else found[0]
        self.i2c.writeto_mem(self.addr, REG_RANGE, bytes((RANGE_10V,)))
        self.mv = [None, None]
        self.set_trim(trim)

    def set_trim(self, trim):
        self.trim = [(1.0, 0.0), (1.0, 0.0)]
        if trim:
            for ch in (0, 1):
                try:
                    gain, offset = float(trim[ch][0]), float(trim[ch][1])
                    if 0.8 < gain < 1.2:  # ignore nonsense rather than drive the output to a rail
                        self.trim[ch] = (gain, offset)
                except Exception:
                    pass

    def set_mv(self, channel, mv, raw=False):
        # raw=True: no trim, for measuring the unit (see /DAC-test-output in main.py)
        mv = clamp_mv(mv)
        gain, offset = (1.0, 0.0) if raw else self.trim[channel]
        raw_mv = clamp_mv((mv - offset) / gain)
        code = int(raw_mv * MAX_CODE / FULL_SCALE_MV + 0.5)
        word = code << 1
        self.i2c.writeto_mem(self.addr, REG_CHANNEL[channel], bytes((word & 0xFF, word >> 8)))
        self.mv[channel] = round(mv, 1)
