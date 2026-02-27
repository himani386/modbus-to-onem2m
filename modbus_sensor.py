from pymodbus.server import StartTcpServer
from pymodbus.datastore import ModbusSlaveContext, ModbusServerContext
from pymodbus.datastore import ModbusSequentialDataBlock
import random
import time
import threadingc

# Input registers: start at 0, 100 registers
store = ModbusSlaveContext(
    di=ModbusSequentialDataBlock(0, [0] * 100),
    co=ModbusSequentialDataBlock(0, [0] * 100),
    hr=ModbusSequentialDataBlock(0, [0] * 100),
    ir=ModbusSequentialDataBlock(0, [0] * 100),  # input registers
)
context = ModbusServerContext(slaves=store, single=True)


def update_temperature():
    while True:
        temp_c = random.uniform(25.0, 30.0)  # 25–30 °C
        raw = int(temp_c * 100)  # encode as int *100
        context[0x00].setValues(4, 0, [raw])  # fc=4, address 0
        print("Sensor updated raw value:", raw)
        time.sleep(2)


if __name__ == "__main__":
    t = threading.Thread(target=update_temperature, daemon=True)
    t.start()
    print("Starting Modbus TCP sensor on 127.0.0.1:5020")
    # Use keyword arguments only
    StartTcpServer(context=context, address=("127.0.0.1", 5020))
