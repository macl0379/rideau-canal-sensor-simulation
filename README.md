# Rideau Canal Device Simulator

## Student Information
- **Name:** Your Full Name
- **Student ID:** 123456789
- **Course:** CST8916 - Fall 2025

---

## Overview

### How the Simulator Generates Data

For the purpose of the project, simulated data that would be sent from a sensor was implemented to test the functionality of the system. Data is sent in three objects every 10 seconds. Each object includes the following data:

- `location`
- `deviceId`
- `timestamp`
- `iceThickness`
- `surfaceTemperature`
- `snowAccumulation`
- `externalTemperature`

This mimics the object that a sensor would send in the real world.

To create these packages, Python was used. The list of devices is included, which for the purpose of giving a predictable display was initially given a range to test the response of the dashboard. using this data, a function creates objects for each device in the array to be sent.

### How the Connection is Made

This object is sent in an expected format through the use of Azure IoT SDK with the use of Python libraries `azure-iot-device` and `python-dotenv`. The Azure IoT SDK allows for persitent connections with each device, that defaults to MQTT protocol. When `create_from_connection_string()` is called, three connections are authenticated with a symmetric key from the three device endpoints which are held in the environment variables. The SDK then generates an SAS token for each device to open the connections. While these connections are open, built in functionality from the SDK allows for the created sensor data objects to be put in an expected message format to be published at each endpoint. If there is a disruption in the connection, a graceful exit is complete through calling `shutdown`.

### Prerequisites

For this simulator to be integrated into the system, software, services and configuration settings are needed.

To set up the simulator, Python 3.12 and a pip packager manager are used to download the required libraries `azure-iot-device` and `python-dotenv` which are found in `requirements.txt`.

Once the software is downloaded, an IoT Hub needs to be created. Three devices will also be created to provide the different endpoints for each sensor. From here, the Primary connection string will be taken from each devicee to be used as environmental variables to protect connection to the devices from exposure to the public.

---

## Installation

1. Fork and clone this [this repository](https://github.com/macl0379/rideau-canal-sensor-simulation)

2. Ensure Python 3.12 is downloaded, then create a virtual environment and download the required libraries by calling:

MacOS & Linux:
``` python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows:
```python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## Configuration

These steps are to create and connect the devices only, the rest of the system installation will be covered the [Submission Repository](https://github.com/macl0379/rideau-canal-monitoring).

1. If not already created, create Azure Resource Group

| Setting | Value |
| --- | --- |
| Subscription | `YOUR_SUBSCRIPTION` |
| Resource group | `YOUR_RESOURCE_GROUP` |
| Region | Canada Central |

2. Creat an IoT Hub

| Setting | Value |
| --- | --- |
| Subscription | `YOUR_SUBSCRIPTION` |
| Resource group | `YOUR_RESOURCE_GROUP` |
| IoT Hub name | `YOUR_IOT_HUB` |
| Region | Canada Central |
| Pricing tier | Free (F1) |
| IoT Hub units | 1 |
| Authentication | Shared access policies |
| Public network access | Enabled |
| Consumer group | `asa-consumer` |

3. Create the IoT Devices for each sensor `dows-lake`, `nac`, `fifth-avenue`

| Setting | Value |
| --- | --- |
| Name | Name of location |
| Authentication type | Symmetric key |
| Auto-generate keys | Enabled |
| Connect device to IoT Hub | Enabled |

4. Access the primary connection string for each device and assign them in the appropriate environmental variables

| Environment Variable | Value |
| --- | --- |
| `DOWS_LAKE_CONNECTION_STRING` | `YOUR_DOWS_LAKE_CONNECTION_STRING` |
| `FIFTH_AVENUE_CONNECTION_STRING` | `YOUR_FIFTH_AVENUE_CONNECTION_STRING` |
| `NAC_CONNECTION_STRING` | `YOUR_NAC_CONNECTION_STRING` |

---

## Usage

When you want to start generating data, ensure that you are in the virtual environment created in the folder and call:


``` 
source .venv/bin/activate
python sensor_simulator.py 
```

Device info will be generated in you terminal which you can validate by looking at the Metrics found on the IoT Hub page.

To close the connection and exit gracefully, call:

``` ^C ```

---

## Code Structure

### Main components explained

To ensure this works effectively as a simulator in this situation, there are two main components:

- the ability to generate a json with randomized data
- the ability to manage a connection to each of the IoT device endpoints

To generate a jsons representing the three devices, the devices are first established with determined values corresponding to each device and simulated ranges for ice thickness and surface temperature. Then `create_reading()` to take the device info, and create a Python dictionary appending the sensor readings generated through randomized numbers and the predetermined ranges. This functionality is called every 10 seconds.

This dictionary is serialized into a json and then sent with the use of the Azure IoT SDKs. An MQTT connection is created for each of the devices and while true, readings are created and transmitted in a continuous loop. If an interuption occurs, a graceful connection closure is performed.

### Key functions

- `load_dotenv()`: load environmental variables
-  `create_from_connection_strings()`: establish connection to each of the devices using the connection strings
- `connect()`: establish an MQTT connection to the IoT Hub
- `create_reading()`: generate a Python dictionary for a device including device info and generated data
- `json.dumps()`: serializes the python dictionary
- `Message()`: Creates an Azure IoT SDK message using the json created
- `send_message()`: Transmits the message
- `shutdown()`: performs graceful exit of connection

### Sensor Data Format

#### JSON schema

| Field | Data Type | Description | Unit |
| --- | --- | --- | --- |
| `location` | String | Location of the simulated sensor. | N/A |
| `deviceId` | String | Unique identifier of the registered IoT device. | N/A |
| `timestamp` | String (ISO 8601) | UTC timestamp indicating when the reading was generated. | UTC |
| `iceThickness` | Number | Simulated thickness of the ice. | cm |
| `surfaceTemperature` | Number | Simulated temperature of the ice surface. | °C |
| `snowAccumulation` | Number | Simulated amount of accumulated snow. | cm |
| `externalTemperature` | Number | Simulated external air temperature. | °C |

#### Example

This is the example of the jsons sent from each device, it includes device information, a timestamp and the generated sensor readings:

{"location": "dows-lake", "deviceId": "dows-lake-device", "timestamp": "2026-12-12T18:47:57.083Z", "iceThickness": 33.94, "surfaceTemperature": -4.78, "snowAccumulation": 4.16, "externalTemperature": -4.65}

{"location": "fifth-avenue", "deviceId": "fifth-avenue-device", "timestamp": "2026-12-12T18:47:57.264Z", "iceThickness": 26.37, "surfaceTemperature": -1.48, "snowAccumulation": 0.42, "externalTemperature": -7.19}

{"location": "nac", "deviceId": "nac-device", "timestamp": "2026-12-12T18:47:57.437Z", "iceThickness": 22.09, "surfaceTemperature": 1.22, "snowAccumulation": 0.06, "externalTemperature": -9.65}

## Troubleshooting

While I was luckily not encumbered by any errors there are a few places to double check to ensure smooth operation:

- Ensure Python and requirements are downloaded and simulator is started while in the virtual environment (if used)
- Ensure Primary connection string is used and not the key variable


## AI Disclosure

ChatGPT was used to create the python code used by this device simulator and for querying setup.