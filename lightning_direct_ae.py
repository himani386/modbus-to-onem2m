import time
import json
import requests
import random

CSE_BASE = "http://localhost:8080/~/id-in/cse-in"
AE_NAME = "LightingAE"
ORIGINATOR = "CLight"
RVI = "5"


def create_ae():
    headers = {
        "X-M2M-Origin": ORIGINATOR,
        "X-M2M-RI": "req5",
        "X-M2M-RVI": RVI,
        "Content-Type": "application/json;ty=2",
    }

    payload = {"m2m:ae": {"rn": AE_NAME, "api": "N.Lighting", "rr": True, "srv": ["5"]}}
    requests.post(CSE_BASE, headers=headers, data=json.dumps(payload))


def create_container():
    headers = {
        "X-M2M-Origin": ORIGINATOR,
        "X-M2M-RI": "req6",
        "X-M2M-RVI": RVI,
        "Content-Type": "application/json;ty=3",
    }

    payload = {"m2m:cnt": {"rn": "brightness"}}
    requests.post(f"{CSE_BASE}/{AE_NAME}", headers=headers, data=json.dumps(payload))


def create_cin(value):
    headers = {
        "X-M2M-Origin": ORIGINATOR,
        "X-M2M-RI": "req7",
        "X-M2M-RVI": RVI,
        "Content-Type": "application/json;ty=4",
    }

    payload = {"m2m:cin": {"con": str(value)}}
    requests.post(
        f"{CSE_BASE}/{AE_NAME}/brightness", headers=headers, data=json.dumps(payload)
    )


def simulate():
    while True:
        brightness = random.randint(300, 800)
        print(f"[LIGHT] Brightness={brightness}")
        create_cin(brightness)
        time.sleep(4)


if __name__ == "__main__":
    create_ae()
    time.sleep(1)
    create_container()
    time.sleep(1)
    simulate()