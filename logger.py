#!/usr/bin/env python3
import serial
import serial.tools.list_ports
import csv
import sys
import time
from datetime import datetime

BAUD = 9600
OUTPUT_FILE = "sensor_log.csv"
RECONNECT_DELAY = 3  # seconds between reconnect attempts


def find_port():
    """Find ttyUSB* port, return first match or None."""
    candidates = sorted(
        p.device for p in serial.tools.list_ports.comports()
        if "ttyUSB" in p.device
    )
    return candidates[0] if candidates else None


def open_serial(preferred_port=None):
    """Try to open serial port, auto-discovering ttyUSB* if needed."""
    port = preferred_port or find_port()
    if not port:
        return None, None
    try:
        ser = serial.Serial(port, BAUD, timeout=2)
        return ser, port
    except serial.SerialException:
        return None, None


def main():
    preferred_port = sys.argv[1] if len(sys.argv) > 1 else None

    print(f"Looking for Arduino (ttyUSB*)...")
    ser, port = open_serial(preferred_port)

    while ser is None:
        print(f"  Not found, retrying in {RECONNECT_DELAY}s...")
        time.sleep(RECONNECT_DELAY)
        ser, port = open_serial(preferred_port)

    print(f"Connected on {port} at {BAUD} baud.")
    print(f"Logging to {OUTPUT_FILE}, press Ctrl+C to stop.\n")

    with open(OUTPUT_FILE, "a", newline="") as csvfile:
        writer = csv.writer(csvfile)

        if csvfile.tell() == 0:
            writer.writerow(["timestamp", "value"])

        while True:
            try:
                line = ser.readline().decode("utf-8").strip()
                if not line:
                    continue
                timestamp = datetime.now().isoformat(timespec="milliseconds")
                writer.writerow([timestamp, line])
                csvfile.flush()
                print(f"{timestamp}  {line}")

            except (serial.SerialException, OSError):
                print(f"\nUSB disconnected. Waiting for reconnect...")
                ser.close()
                ser = None

                while ser is None:
                    time.sleep(RECONNECT_DELAY)
                    ser, port = open_serial(preferred_port)
                    if ser:
                        print(f"Reconnected on {port}.")
                    else:
                        print(f"  Still not found, retrying...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
