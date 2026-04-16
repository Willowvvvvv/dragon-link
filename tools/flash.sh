#!/bin/bash
# Dragon Link - Flash firmware to M5StickC Plus2
# Usage: ./tools/flash.sh [serial_port]

set -e

PORT="${1:-$(ls /dev/cu.usbserial-* 2>/dev/null | head -1)}"

if [ -z "$PORT" ]; then
    echo "Error: No serial port found. Connect M5StickC Plus2 via USB."
    echo "Usage: $0 /dev/cu.usbserial-XXXX"
    exit 1
fi

echo "=== Dragon Link Firmware Flasher ==="
echo "Port: $PORT"
echo ""

# Check for mpremote
if ! command -v mpremote &> /dev/null; then
    echo "Installing mpremote..."
    pip install mpremote
fi

echo "Uploading firmware files..."
for f in firmware/*.py; do
    echo "  -> $(basename $f)"
    mpremote connect "$PORT" cp "$f" ":$(basename $f)"
done

echo ""
echo "Resetting device..."
mpremote connect "$PORT" reset

echo ""
echo "Done! Dragon Link firmware deployed."
echo "Check device screen for the dragon."
