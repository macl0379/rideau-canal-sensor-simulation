import json
import os
import random
import time
from datetime import datetime, timezone

from azure.iot.device import IoTHubDeviceClient, Message
from dotenv import load_dotenv

load_dotenv()

# Use to ensure functionality of dashboard is tested
# Location, device ID, environment variable, ice range, surface range.
# DEVICES = [
#     ("dows-lake", "dows-lake-device", "DOWS_LAKE_CONNECTION_STRING", (32, 36), (-6, -3)),
#     ("fifth-avenue", "fifth-avenue-device", "FIFTH_AVENUE_CONNECTION_STRING", (26, 29), (-1.5, -0.5)),
#     ("nac", "nac-device", "NAC_CONNECTION_STRING", (20, 24), (0, 2)),
# ]

# Use to ensure refresh functionality is properly tested
# Location, device ID, environment variable, ice range, surface range.
DEVICES = [
    ("dows-lake", "dows-lake-device", "DOWS_LAKE_CONNECTION_STRING", (20, 35), (-15, -3)),
    ("fifth-avenue", "fifth-avenue-device", "FIFTH_AVENUE_CONNECTION_STRING", (24, 35), (-15, -0.5)),
    ("nac", "nac-device", "NAC_CONNECTION_STRING", (20, 34), (-12, 2)),
]


def create_reading(location, device_id, ice_range, surface_range):
    return {
        "location": location,
        "deviceId": device_id,
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "iceThickness": round(random.uniform(*ice_range), 2),
        "surfaceTemperature": round(random.uniform(*surface_range), 2),
        "snowAccumulation": round(random.uniform(0, 6), 2),
        "externalTemperature": round(random.uniform(-10, -2), 2),
    }


def main():
    clients = []
    try:
        # Create one IoT Hub connection for each registered device.
        for device in DEVICES:
            client = IoTHubDeviceClient.create_from_connection_string(os.environ[device[2]])
            clients.append(client)
            client.connect()

        # Send one reading from each location every ten seconds.
        while True:
            start = time.monotonic()
            for device, client in zip(DEVICES, clients):
                location, device_id, _, ice_range, surface_range = device
                reading = create_reading(location, device_id, ice_range, surface_range)
                message = Message(json.dumps(reading))
                message.content_type = "application/json"
                message.content_encoding = "utf-8"
                try:
                    client.send_message(message)
                    print(json.dumps(reading), flush=True)
                except Exception as error:
                    print(f"{location}: send failed ({type(error).__name__})")
            time.sleep(max(0, 10 - (time.monotonic() - start)))

    except KeyboardInterrupt:
        print("Stopping simulator.")
    finally:
        for client in clients:
            client.shutdown()


if __name__ == "__main__":
    main()