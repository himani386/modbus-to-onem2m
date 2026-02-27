import time
import json
import requests
from pymodbus.client import ModbusTcpClient

CSE_BASE = "http://localhost:8080/~/id-in/cse-in"
AE_NAME = "ModbusIPE"
ORIGINATOR = "CModbus"
RVI = "5"


def create_ae():
    headers = {
        "X-M2M-Origin": ORIGINATOR,
        "X-M2M-RI": "req1",
        "X-M2M-RVI": RVI,
        "Content-Type": "application/json;ty=2",
    }

    payload = {
        "m2m:ae": {"rn": AE_NAME, "api": "N.ModbusIPE", "rr": True, "srv": ["5"]}
    }
    r = requests.post(CSE_BASE, headers=headers, data=json.dumps(payload))
    print("AE:", r.status_code)


def create_container(parent, name):
    headers = {
        "X-M2M-Origin": ORIGINATOR,
        "X-M2M-RI": "req2",
        "X-M2M-RVI": RVI,
        "Content-Type": "application/json;ty=3",
    }

    payload = {"m2m:cnt": {"rn": name}}
    requests.post(parent, headers=headers, data=json.dumps(payload))


def create_structure():
    base = f"{CSE_BASE}/{AE_NAME}"
    create_container(base, "HVAC")
    create_container(f"{base}/HVAC", "temperature")
    create_container(f"{base}/HVAC", "actuator")
    create_container(base, "PowerMeter")
    create_container(f"{base}/PowerMeter", "power")


def create_cin(path, value):
    headers = {
        "X-M2M-Origin": ORIGINATOR,
        "X-M2M-RI": "req3",
        "X-M2M-RVI": RVI,
        "Content-Type": "application/json;ty=4",
    }

    payload = {"m2m:cin": {"con": str(value)}}
    requests.post(path, headers=headers, data=json.dumps(payload))


def read_actuator():
    headers = {
        "X-M2M-Origin": ORIGINATOR,
        "X-M2M-RI": "req4",
        "X-M2M-RVI": RVI,
    }

    r = requests.get(f"{CSE_BASE}/{AE_NAME}/HVAC/actuator/la", headers=headers)

    if r.status_code == 200:
        return int(float(r.json()["m2m:cin"]["con"]))
    return None


def bridge_loop():
    client = ModbusTcpClient("127.0.0.1", port=5020)
    client.connect()

    while True:
        rr = client.read_input_registers(address=0, count=2)

        if not rr.isError():
            temp = rr.registers[0] / 100
            power = rr.registers[1]

            print(f"[IPE] Temp={temp} Power={power}")

            create_cin(f"{CSE_BASE}/{AE_NAME}/HVAC/temperature", temp)
            create_cin(f"{CSE_BASE}/{AE_NAME}/PowerMeter/power", power)

        cmd = read_actuator()
        if cmd is not None:
            client.write_coil(address=0, value=bool(cmd))
        time.sleep(3)


if __name__ == "__main__":
    print("Creating AE and structure...")
    create_ae()
    time.sleep(1)
    create_structure()
    time.sleep(1)

    print("Starting IPE Bridge...")
    bridge_loop()