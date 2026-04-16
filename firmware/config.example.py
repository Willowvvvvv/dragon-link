"""Dragon Link - Device configuration template.

Copy this file to config.py and fill in your values.
"""

WIFI_SSID = "YOUR_WIFI_SSID"
WIFI_PASS = "YOUR_WIFI_PASSWORD"

SERVER_HOST = "192.168.x.x"  # your Mac's local IP
SERVER_PORT = 9527
WS_URL = "ws://{}:{}/dragon".format(SERVER_HOST, SERVER_PORT)

DRAGON_ID = "dragon-001"
DRAGON_COLOR = 0xF986  # #FF3333 in RGB565

SCREEN_W = 135
SCREEN_H = 240

MIC_SAMPLE_RATE = 16000
MIC_BUFFER_MS = 30000

IMU_POLL_HZ = 10
STATE_REPORT_INTERVAL_S = 30
HEARTBEAT_INTERVAL_S = 5
