"""Dragon Link - Boot: WiFi connection and hardware init."""

import network
import time

try:
    import M5
    M5.begin()
except ImportError:
    pass

from config import WIFI_SSID, WIFI_PASS

wlan = network.WLAN(network.STA_IF)
wlan.active(True)

if not wlan.isconnected():
    print("[boot] Connecting to WiFi:", WIFI_SSID)
    wlan.connect(WIFI_SSID, WIFI_PASS)
    t0 = time.ticks_ms()
    while not wlan.isconnected():
        if time.ticks_diff(time.ticks_ms(), t0) > 15000:
            print("[boot] WiFi timeout, continuing offline")
            break
        time.sleep_ms(500)

if wlan.isconnected():
    ip = wlan.ifconfig()[0]
    print("[boot] WiFi connected:", ip)
else:
    print("[boot] WiFi not connected, will retry in main loop")
