import time

import serial

pico = serial.Serial('/dev/ttyACM1', 115200, timeout=1)

pico.write(f"timestamp {int(time.time())}\n".encode())
