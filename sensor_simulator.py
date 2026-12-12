"""Simulate the three Rideau Canal IoT devices; all readings are fictional."""
import json
import os
import random
import sys
import threading
import time
from datetime import datetime, timezone
from uuid import uuid4

from azure.iot.device import IoTHubDeviceClient, Message
from dotenv import load_dotenv

load_dotenv()

# Separate starting profiles make the three locations easy to distinguish.
DEVICES = {
    "dows-lake": ("dows-lake-device", "DOWS_LAKE_CONNECTION_STRING", (34.5, -5.0, 2.0, -8.0)),
    "fifth-avenue": ("fifth-avenue-device", "FIFTH_AVENUE_CONNECTION_STRING", (28.0, -1.0, 3.0, -4.0)),
    "nac": ("nac-device", "NAC_CONNECTION_STRING", (22.0, 1.0, 4.0, -1.0)),
}

FIELDS = ("iceThickness", "surfaceTemperature", "snowAccumulation", "externalTemperature")
LIMITS = ((20, 40), (-12, 2), (0, 12), (-20, 5))
CHANGES = (0.15, 0.2, 0.1, 0.3)


def generate_sensor_readings(previous):
    """Make small bounded changes rather than generating unrelated values."""
    return tuple(
        round(max(low, min(high, value + random.uniform(-change, change))), 2)
        for value, (low, high), change in zip(previous, LIMITS, CHANGES)
    )


def create_event(location, device_id, readings):
    return {
        "eventId": str(uuid4()),
        "deviceId": device_id,
        "location": location,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        **dict(zip(FIELDS, readings)),
    }


def run_device(location, device_id, connection, readings, stop, interval):
    """Run each location independently so one connection cannot block all devices."""
    client = None
    next_send = time.monotonic()
    try:
        client = IoTHubDeviceClient.create_from_connection_string(connection)
        while not stop.is_set():
            try:
                readings = generate_sensor_readings(readings)
                event = create_event(location, device_id, readings)
                message = Message(json.dumps(event))
                message.content_type = "application/json"
                message.content_encoding = "utf-8"
                client.send_message(message)
                print(f"{location}: {json.dumps(event)}", flush=True)
            except Exception as error:
                # Avoid printing SDK error text that may include secrets.
                print(f"{location}: send failed ({type(error).__name__}); retrying", file=sys.stderr, flush=True)
            next_send += interval
            now = time.monotonic()
            if next_send < now:
                next_send = now + interval
            stop.wait(max(0, next_send - now))
    except Exception as error:
        print(f"{location}: initialization failed ({type(error).__name__})", file=sys.stderr, flush=True)
    finally:
        if client is not None:
            try:
                client.shutdown()
            except Exception:
                pass


def main():
    try:
        interval = float(os.getenv("SEND_INTERVAL_SECONDS", "10"))
        if not 0 < interval < 3600:
            raise ValueError
    except ValueError:
        print("SEND_INTERVAL_SECONDS must be a positive number below 3600.", file=sys.stderr)
        return 1

    connections = {}
    for location, (_, env_name, _) in DEVICES.items():
        connection = os.getenv(env_name, "").strip()
        if not connection or connection.startswith("YOUR_"):
            print(f"Missing {env_name} in .env.", file=sys.stderr)
            return 1
        connections[location] = connection

    stop = threading.Event()
    threads = [
        threading.Thread(
            target=run_device,
            name=location,
            args=(location, device_id, connections[location], readings, stop, interval),
        )
        for location, (device_id, _, readings) in DEVICES.items()
    ]

    try:
        for thread in threads:
            thread.start()
        while any(thread.is_alive() for thread in threads):
            stop.wait(0.5)
    except KeyboardInterrupt:
        print("\nStopping simulator...")
    finally:
        stop.set()
        for thread in threads:
            if thread.ident is not None:
                thread.join()
    return 0


if __name__ == "__main__":
    sys.exit(main())
