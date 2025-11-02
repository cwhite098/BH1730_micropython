from bh1730 import BH1730
from machine import I2C, Pin

def main():
    # Initialize I2C (adjust pins and frequency as needed)
    i2c = I2C(scl=Pin(17), sda=Pin(16), freq =400000)

    # Create BH1730 instance
    sensor = BH1730(i2c)

    # Set gain to 64x
    sensor.set_gain(BH1730.GAIN_X1)

    while True:
        # Read light intensity
        lux = sensor.read_lux()
        print("Light Intensity: {:.2f} lux".format(lux))


if __name__ == "__main__":
    main()