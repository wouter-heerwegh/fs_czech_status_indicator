#!/usr/bin/env python3
from datetime import datetime
from random import random
import time
import gi, os
gi.require_version('Gtk', '3.0')
gi.require_version('AppIndicator3', '0.1')
from gi.repository import Gtk, GLib, AppIndicator3
from PIL import Image, ImageDraw
import requests, json

TEAM_NUMBER = "4117"  # Example car number, replace with actual if needed

print("Starting website status indicator...")
# Use a fixed icon path in your home directory
ICON_DIR = os.path.expanduser("/tmp/website-indicator")
os.makedirs(ICON_DIR, exist_ok=True)
ICON_PATH = os.path.join(ICON_DIR, "website-indicator.png")
print(f"Icon will be saved to: {ICON_PATH}")

# Create the indicator
indicator = AppIndicator3.Indicator.new(
    "website-indicator",
    ICON_PATH,
    AppIndicator3.IndicatorCategory.APPLICATION_STATUS
)
indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
print("Indicator created.")
# Optional: hide dropdown menu (empty menu)
menu = Gtk.Menu()

labels = {}
indicator.set_menu(menu)
status_list = {}
selected_status = "tis_fse_accucheck"


def make_icon(color):
    """Create a 32x32 colored circle and save it to ICON_PATH."""
    global ICON_PATH
    img = Image.new('RGBA', (32, 32), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    draw.ellipse([4,4,28,28], fill=color)

    make_icon.counter = (make_icon.counter + 1) % 2
    print(f"Creating icon with color {color} (counter: {make_icon.counter})")
    ICON_PATH = os.path.join(ICON_DIR, f"website-indicator{make_icon.counter}.png")
    img.save(ICON_PATH)
make_icon.counter = 0  # Initialize counter for icon naming

def check_website():
    """Update icon based on website state."""
    global status_list
    try:
        print("\n\n\nChecking website status...")
        fe_typo_user = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpZGVudGlmaWVyIjoiZDc5NTNlOGM0ZTliYWIxOWFkODJmN2FiMDc1NTczNzAiLCJ0aW1lIjoiMjAyNS0wOC0xOVQwOToxMToxNSswMjowMCIsInNjb3BlIjp7ImRvbWFpbiI6Ind3dy5mb3JtdWxhc3R1ZGVudC5kZSIsImhvc3RPbmx5Ijp0cnVlLCJwYXRoIjoiLyJ9fQ.QHyjaPHtZQFzVd-HEj22xptoZckT3KE2LID0pM4TBHw"
        r = requests.get("https://www.formulastudent.de/index.php?fsgeID=user_fsgevents_ajax&hash=db3e5897f13cdcd71891cee6d0a084a1&action=technical_inspection_status_overview_getupdate&tstamp=&no_cache=1", headers = {"User-Agent": "Mozilla/5.0", "X-Requested-With": "XMLHttpRequest"}, cookies={"fe_typo_user": fe_typo_user})
        jsondata = json.loads(r.text)["data"]
        for key, item in jsondata["teams"].items():
            if key != TEAM_NUMBER:
                continue

            print(f"All status items: {item}")
            for key,value in item.items():
                if "tis" in key:
                    status_list[key] = value

                if key in labels:
                    labels[key].set_label(f"{key}: {value}")

            print(f"Status list: {status_list}")
            print(f"Selected status: {selected_status}")
            print(f"Current status: {item[selected_status]}")

            state = str(item[selected_status])
            print(state)

            if state == "1":
                if "tis_fsd_brake" in selected_status:
                    make_icon((255, 255, 0, 255))
                else:
                    make_icon((0,255,0,255))  # Green
            elif state == "0":
                make_icon((255,0,0,255))  # Red
            elif state == "2":
                make_icon((0,255,0,255))  # Green
            else:
                make_icon((128,128,128,255))  # Gray
    except Exception as e:
        print("Error checking website, using default icon. Error:", e)
        make_icon((128,128,128,255))  # Gray

    indicator.set_icon_full(ICON_PATH, "Website Status Indicator")
    return True

def on_text_item_activate(menu_item):
    global selected_status
    for key, item in labels.items():
        if item == menu_item:
            selected_status = key
            print(f"Selected status: {selected_status}")
            break
    check_website()

# Initial check and repeat every 30s
check_website()
for key,value in status_list.items():
    label_item = Gtk.MenuItem(label="{}: {}".format(key, value))
    label_item.connect("activate", on_text_item_activate)
    menu.append(label_item)
    labels[key] = label_item

menu.show_all()

GLib.timeout_add_seconds(30, check_website)

Gtk.main()
