import time
import board
import busio
import usb_cdc
import displayio
import terminalio
from adafruit_display_text import label
from fourwire import FourWire
from adafruit_st7789 import ST7789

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


splash = displayio.Group()
display.root_group = splash

# Dark background (drawn once, only dirty regions get resent)
bg_bitmap = displayio.Bitmap(240, 240, 1)
bg_palette = displayio.Palette(1)
bg_palette[0] = 0x101020
splash.append(displayio.TileGrid(bg_bitmap, pixel_shader=bg_palette))

# Live FPS counter label
fps_label = label.Label(terminalio.FONT, text="FPS: --", color=0xFFFF00, scale=1, x=10, y=20)
splash.append(fps_label)

time_label = label.Label(terminalio.FONT, text="12:34:56", color=0x42e0ff, scale=4, x=10, y=70)
splash.append(time_label)

last_frame_time = time.monotonic() + 0.01
last_fps_draw = time.monotonic()
last_debug = time.monotonic()

time_zone_hours = -7
timestamp = 1796199321 + time_zone_hours * 60 * 60
offset = time.time()

while True:
    if usb_cdc.data.in_waiting != 0:
        command: str = usb_cdc.data.readline().decode("utf-8").rstrip()
        
        parts = command.split(" ")

        code = parts.pop(0)

        if code == "timestamp": # new timestamp
            timestamp = int(parts.pop(0)) + time_zone_hours * 60 * 60
            offset = time.time()
            print(f"set time to {timestamp}")

        if code == "weather": # mouse left click
            continue # TODO: Implement weather logic


    # Update FPS readout once per second
    now = time.monotonic()
    fps = 1 / (now - last_frame_time)
    fps_label.text = f"FPS: {fps:.1f}"
    last_frame_time = now

        
    current_time = (timestamp + time.time() - offset) % (60 * 60 * 24)
    hours = current_time // (60 * 60)
    minutes = (current_time - 60 * 60 * hours) // 60
    seconds = current_time % 60
    time_label.text = f"{hours}:{minutes:02d}:{seconds:02d}"
    
    if (now - last_debug) > 1:
        print(fps_label.text)
        print(time_label.text)
        last_debug = now
    

