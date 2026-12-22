"""Record readings from any number of LoRa receivers at known transmitter positions.

Usage:  python collection/logger.py COM11 COM12 COM13 [more ports ...]
"""
import csv
import sys
import time
from datetime import datetime
from pathlib import Path

import serial

BAUD = 115200
PACKETS = 50                 # distinct packets to record per position
TIMEOUT_S = PACKETS * 5 * 2  # give up if packets stop arriving
OUTFILE = Path(__file__).resolve().parent.parent / "data" / "measurements.csv"
HEADER = ["time", "session", "x_m", "y_m", "rx_id", "seq",
          "rssi_dbm", "snr_db", "esp_dbm"]


def parse(line):
    """Return (rx_id, seq, rssi, snr, esp), or None for headers and noise."""
    parts = line.strip().split(",")
    if len(parts) != 5:
        return None
    try:
        rx_id, seq, rssi = int(parts[0]), int(parts[1]), int(parts[2])
        snr, esp = float(parts[3]), float(parts[4])
    except ValueError:
        return None
    return (rx_id, seq, rssi, snr, esp) if rx_id > 0 else None


def record(ports, x, y, session, writer, file):
    buffers = {}
    for port in ports:
        port.reset_input_buffer()   # drop readings taken while moving
        buffers[port] = b""
    seqs, counts = set(), {}
    heard = set()   # ports that delivered at least one reading
    start = time.time()

    while len(seqs) < PACKETS and time.time() - start < TIMEOUT_S:
        for port in ports:
            buffers[port] += port.read(port.in_waiting)
            *lines, buffers[port] = buffers[port].split(b"\n")
            for raw in lines:
                row = parse(raw.decode("ascii", errors="ignore"))
                if row is None:
                    continue
                writer.writerow([datetime.now().isoformat(timespec="seconds"),
                                 session, x, y, *row])
                seqs.add(row[1])
                counts[row[0]] = counts.get(row[0], 0) + 1
                heard.add(port)
                print(f"\rpackets {len(seqs)}/{PACKETS}  per receiver {dict(sorted(counts.items()))}",
                      end="")
        file.flush()
        time.sleep(0.05)
    print()
    silent = [port.port for port in ports if port not in heard]
    if silent:
        print(f"WARNING: nothing received on {', '.join(silent)}")


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python collection/logger.py PORT [PORT ...]")
    ports = [serial.Serial(name, BAUD, timeout=0) for name in sys.argv[1:]]
    time.sleep(3)   # the Mega resets when its port is opened

    OUTFILE.parent.mkdir(exist_ok=True)
    new_file = not OUTFILE.exists()
    session = datetime.now().strftime("%Y%m%d_%H%M")

    with OUTFILE.open("a", newline="") as file:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(HEADER)
        while True:
            text = input("\nTransmitter position 'x y' in metres (q to quit): ")
            if text.strip().lower() == "q":
                break
            try:
                x, y = (float(v) for v in text.split())
            except ValueError:
                print("Enter two numbers, for example: 1.5 2.0")
                continue
            record(ports, x, y, session, writer, file)

    for port in ports:
        port.close()


if __name__ == "__main__":
    main()