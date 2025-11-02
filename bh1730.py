from time import sleep_ms
from machine import I2C

class BH1730:

    CMD = 0x80
    CMD_SPECIAL = 0x60
    CMD_SPECIAL_SOFT_RESET = 0x4

    REG_CONTROL = 0x00
    REG_TIMING = 0x01
    REG_GAIN = 0x7
    REG_PART_ID = 0x12
    REG_DATA0_LOW = 0x14
    REG_DATA0_HIGH = 0x15
    REG_DATA1_LOW = 0x16
    REG_DATA1_HIGH = 0x17

    REG_CONTROL_POWER = 0x1
    REG_CONTROL_ADC_EN = 0x2
    REG_CONTROL_ONE_TIME = 0x8
    REG_CONTROL_ADC_VALID = 0x10

    GAIN_X1_MODE = 0x00
    GAIN_X2_MODE = 0x01
    GAIN_X64_MODE = 0x02
    GAIN_X128_MODE = 0x03

    RET_TIMEOUT = 50

    ITIME = 218
    T_INT = 2.8
    ITIME_MS = ((T_INT/1000.0) * 964.0 * (256.0 - ITIME))

    GAIN_X1 = 1
    GAIN_X2 = 2
    GAIN_X64 = 64
    GAIN_X128 = 128

    def __init__(self, i2c: I2C, addr: int = 0x29):
        self.addr = addr
        self.i2c = i2c

        devices = i2c.scan()
        if self.addr not in devices:
            raise ValueError("BH1730 not found. Please check wiring.")
        
        # reset
        self.i2c.writeto(self.addr, bytes([self.CMD_SPECIAL | self.CMD_SPECIAL_SOFT_RESET]))

    def set_gain(self, gain: int):
        if gain == self.GAIN_X1:
            gain_mode = self.GAIN_X1_MODE
        elif gain == self.GAIN_X2:
            gain_mode = self.GAIN_X2_MODE
        elif gain == self.GAIN_X64:
            gain_mode = self.GAIN_X64_MODE
        elif gain == self.GAIN_X128:
            gain_mode = self.GAIN_X128_MODE
        else:
            raise ValueError("Invalid gain value")
        self.gain = gain
        self.i2c.writeto_mem(self.addr, self.CMD | self.REG_GAIN, bytes([gain_mode]))

    def read_lux(self) -> float:
        self.i2c.writeto_mem(self.addr, self.CMD | self.REG_CONTROL, bytes([self.REG_CONTROL_POWER | self.REG_CONTROL_ADC_EN | self.REG_CONTROL_ONE_TIME]))

        # Wait for ADC to be valid
        while self.i2c.readfrom_mem(self.addr, self.CMD | self.REG_CONTROL, 1)[0] & self.REG_CONTROL_ADC_VALID == 0:
            sleep_ms(1)

        data0_low = self.i2c.readfrom_mem(self.addr, self.CMD | self.REG_DATA0_LOW, 1)[0]
        data0_high = self.i2c.readfrom_mem(self.addr, self.CMD | self.REG_DATA0_HIGH, 1)[0]
        data1_low = self.i2c.readfrom_mem(self.addr, self.CMD | self.REG_DATA1_LOW, 1)[0]
        data1_high = self.i2c.readfrom_mem(self.addr, self.CMD | self.REG_DATA1_HIGH, 1)[0]

        if data0_low == 0:
            return 0.0
        
        data0 = (data0_low << 8) | data0_high
        data1 = (data1_low << 8) | data1_high

        div = data1 / data0

        if div < 0.26:
            lux = ((1.29 * data0) - (2.733 * data1)) / self.gain * 102.6 / self.ITIME_MS
        elif div < 0.55:
            lux = ((0.795 * data0) - (0.859 * data1)) / self.gain * 102.6 / self.ITIME_MS
        elif div < 1.09:
            lux = ((0.51 * data0) - (0.345 * data1)) / self.gain * 102.6 / self.ITIME_MS
        elif div < 2.13:
            lux = ((0.276 * data0) - (0.130 * data1)) / self.gain * 102.6 / self.ITIME_MS
        else:
            lux = 0.0 
        return lux
        