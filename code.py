import time

import board
import busio
import displayio
import pwmio
import terminalio
import usb_cdc
from adafruit_display_text import label
from adafruit_st7789 import ST7789
from fourwire import FourWire

displayio.release_displays()

spi = busio.SPI(clock=board.GP18, MOSI=board.GP19)
tft_cs = board.GP5
tft_dc = board.GP6


display_bus = FourWire(
    spi,
    command=tft_dc,
    chip_select=tft_cs,
    reset=board.GP9,
    baudrate=30000000,
    polarity=1,
    phase=1,
)

display = ST7789(
    display_bus,
    width=240,
    height=240,
    rowstart=80,
    rotation=180,
    bgr=True,
    invert=True,
)

backlight = pwmio.PWMOut(board.GP16, frequency=5000, duty_cycle=32768)  # 50% brightness


# Helper for 0.0 to 1.0 brightness
def set_brightness(level: float):
    level = max(0.0, min(1.0, level))
    backlight.duty_cycle = int(level * 65535)


splash = displayio.Group()
display.root_group = splash

# Dark background (drawn once, only dirty regions get resent)
bg_bitmap = displayio.Bitmap(240, 240, 1)
bg_palette = displayio.Palette(1)
bg_palette[0] = 0x101020
splash.append(displayio.TileGrid(bg_bitmap, pixel_shader=bg_palette))

# Live FPS counter label
fps_label = label.Label(
    terminalio.FONT, text="FPS: --", color=0xFFFF00, scale=1, x=10, y=20
)
splash.append(fps_label)

time_label = label.Label(
    terminalio.FONT, text="12:34:56", color=0x42E0FF, scale=4, x=10, y=70
)
splash.append(time_label)

frames = 0
last_fps_draw = time.monotonic()
last_debug = time.monotonic()

time_zone_hours = -7
timestamp = 1796234532 + time_zone_hours * 60 * 60
offset = time.time()

while True:
    if usb_cdc.data.in_waiting != 0:
        command: str = usb_cdc.data.readline().decode("utf-8").rstrip()

        parts = command.split(" ")

        code = parts.pop(0)

        if code == "timestamp":  # new timestamp
            timestamp = int(parts.pop(0)) + time_zone_hours * 60 * 60
            offset = time.time()
            print(f"set time to {timestamp}")

        if code == "weather":  # mouse left click
            continue  # TODO: Implement weather logic

    now = time.monotonic()
    
    if (now - last_fps_draw) > 0.2:
        fps_label.text = f"FPS: {frames / (now - last_fps_draw):.1f}"
        print(f"FPS: {frames / (now - last_fps_draw):.1f}")
        last_fps_draw = now
        frames = 0

    current_time = (timestamp + time.time() - offset) % (60 * 60 * 24)
    hours = current_time // (60 * 60)
    minutes = (current_time - 60 * 60 * hours) // 60
    seconds = current_time % 60
    time_label.text = f"{hours}:{minutes:02d}:{seconds:02d}"

    if hours > 0 and hours < 6:
        set_brightness(0.3)
    else:
        set_brightness(1.0)

    if (now - last_debug) > 1:
        print(fps_label.text)
        print(time_label.text)
        last_debug = now

    frames += 1