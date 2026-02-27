import asyncio
from pymodbus.server import StartAsyncTcpServer
from pymodbus.datastore import ModbusSequentialDataBlock
from pymodbus.datastore import ModbusDeviceContext
from pymodbus.datastore import ModbusServerContext

# Registers:
# IR[0] = Temperature (°C *100)
# IR[1] = Power consumption
# CO[0] = HVAC valve

store = ModbusDeviceContext(
    di=ModbusSequentialDataBlock(0, [0] * 10),
    co=ModbusSequentialDataBlock(0, [0] * 10),
    hr=ModbusSequentialDataBlock(0, [0] * 10),
    ir=ModbusSequentialDataBlock(0, [0] * 10),
)

context = ModbusServerContext(devices=store, single=True)

temperature = 26.0


async def physical_simulation():
    global temperature

    while True:
        valve = context[0x00].getValues(1, 0, count=1)[0]  # pyright: ignore
        if valve == 1:
            temperature -= 0.15
            power = 1500
        else:
            temperature += 0.05
            power = 300

        temperature = max(18, min(35, temperature))

        context[0x00].setValues(4, 0, [int(temperature * 100)])
        context[0x00].setValues(4, 1, [power])

        print(f"[FIELD] Temp={temperature:.2f}°C Valve={valve} Power={power}")

        await asyncio.sleep(2)


async def run():
    asyncio.create_task(physical_simulation())
    print("Starting Modbus Field Simulator on port 5020")
    await StartAsyncTcpServer(context=context, address=("127.0.0.1", 5020))


if __name__ == "__main__":
    asyncio.run(run())