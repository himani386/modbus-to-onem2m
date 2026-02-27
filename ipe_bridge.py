import time
import json
import requests
from pymodbus.client import ModbusTcpClient

# oneM2M CSE configuration (ACME IN-CSE)
CSE_BASE = "http://localhost:8080/~/id-in/cse-in"
AE_NAME = "ModbusIPE"

CNT_THERM = "deviceThermometer"
FC_TEMP = "temperatureSensor"

# oneM2M headers
COMMON_RVI = "5"
ADMIN_ORIGINATOR = "CAdmin"
AE_ORIGINATOR = "CModbus"  # distinct from CAdmin


def register_ae():
    payload = {
        "m2m:ae": {
            "rn": AE_NAME,
            "api": "N.ModbusIPE",
            "rr": True,
            "poa": ["http://localhost:9999"],
            "srv": ["5"],  # supported release versions
        }
    }
    r = requests.post(
        CSE_BASE,
        headers={
            "X-M2M-Origin": AE_ORIGINATOR,  # "CModbus"
            "X-M2M-RI": "req-ae",
            "X-M2M-RVI": COMMON_RVI,  # "5"
            "Content-Type": "application/json;ty=2",
        },
        data=json.dumps(payload),
        timeout=5,
    )
    print("AE create status:", r.status_code, r.text)


def create_temp_flexcontainer():
    # Parent Container for the device
    payload = {
        "m2m:cnt": {
            "rn": CNT_THERM,
        }
    }
    r = requests.post(
        f"{CSE_BASE}/{AE_NAME}",
        headers={
            "X-M2M-Origin": AE_ORIGINATOR,
            "X-M2M-RI": "req-cnt1",
            "X-M2M-RVI": COMMON_RVI,
            "Content-Type": "application/json;ty=3",  # Container
        },
        data=json.dumps(payload),
        timeout=5,
    )
    print("deviceThermometer status:", r.status_code, r.text)

    # Child Container for the temperature sensor
    payload = {
        "m2m:cnt": {
            "rn": FC_TEMP,
        }
    }
    r = requests.post(
        f"{CSE_BASE}/{AE_NAME}/{CNT_THERM}",
        headers={
            "X-M2M-Origin": AE_ORIGINATOR,
            "X-M2M-RI": "req-cnt2",
            "X-M2M-RVI": COMMON_RVI,
            "Content-Type": "application/json;ty=3",
        },
        data=json.dumps(payload),
        timeout=5,
    )
    print("temperatureSensor status:", r.status_code, r.text)


def loop_read_and_update():
    client = ModbusTcpClient("127.0.0.1", port=5020)
    if not client.connect():
        print("Cannot connect to Modbus server")
        return

    while True:
        rr = client.read_input_registers(0, 1)
        if not rr.isError():
            raw = rr.registers[0]
            temp_c = raw / 100.0
            print("Read temperature:", temp_c)

            payload = {"m2m:cin": {"con": str(temp_c)}}
            r = requests.post(
                f"{CSE_BASE}/{AE_NAME}/{CNT_THERM}/{FC_TEMP}",
                headers={
                    "X-M2M-Origin": AE_ORIGINATOR,
                    "X-M2M-RI": "req-cin1",
                    "X-M2M-RVI": COMMON_RVI,
                    "Content-Type": "application/json;ty=4",  # contentInstance
                },
                data=json.dumps(payload),
                timeout=5,
            )
            print("Create CIN status:", r.status_code, r.text)
        else:
            print("Modbus error", rr)

        time.sleep(3)


if __name__ == "__main__":
    # Run these in order, one at a time, checking ACME UI after each step.

    # Step 1: create AE once (expect 201, and AE: ModbusIPE appears in UI)
    register_ae()

    # Step 2: after AE exists, create flexContainers once (expect 201 for both)
    create_temp_flexcontainer()

    # Step 3: after flexContainers exist, run bridge loop
    loop_read_and_update()
