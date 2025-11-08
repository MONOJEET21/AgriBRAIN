import time
import json
import random
from datetime import datetime, timezone
from pathlib import Path

OUT = Path("./arduino_output.ndjson")

print(f"Simulator will append to: {OUT.resolve()}")
print("Press Ctrl+C to stop")

try:
    with OUT.open("a", encoding="utf-8") as fh:
        while True:
            # generate plausible sensor values including humidity and air quality
            # generate plausible sensor values including humidity and air quality
            moisture = round(random.uniform(10, 60), 1)
            humidity = round(random.uniform(20, 90), 1)
            temp = round(random.uniform(15, 45), 1)
            air_quality = round(random.uniform(0, 500), 1)
            nitrogen = round(random.uniform(20, 120), 1)

            # Emit a labeled Arduino-style serial line (no JSON) per user request:
            # Example: "MOIST:57.2;HUM:56.7;TEMP:23.5;AQ:114.0;NIT:54.9"
            line = f"MOIST:{moisture};HUM:{humidity};TEMP:{temp};AQ:{air_quality};NIT:{nitrogen}\n"
            fh.write(line)
            fh.flush()
            print("Wrote:", line.strip())
            time.sleep(1)
except KeyboardInterrupt:
    print("Simulator stopped by user")
