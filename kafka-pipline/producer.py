import mmap
import struct
import json
import time
from kafka import KafkaProducer

HWINFO_SENSORS_SM2_SIZE = 1024 * 1024
VALUE_OFFSET = 284  # Current value, double precision

SENSORS = {
    "cpu_package_temp":      168,
    "cpu_total_load":         92,
    "gpu_temperature":       430,
    "gpu_utilization":       457,
    "physical_memory_load":    5,
}

producer = KafkaProducer(
    bootstrap_servers='localhost:29092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

print("BattleMachine Producer gestartet 🚀")

while True:
    with mmap.mmap(-1, HWINFO_SENSORS_SM2_SIZE, "Global\\HWiNFO_SENS_SM2") as mm:
        header = mm.read(64)
        reading_offset = struct.unpack_from('I', header, 32)[0]
        reading_size = struct.unpack_from('I', header, 36)[0]

        data = {"timestamp": time.time(), "source": "battlemachine"}

        for name, index in SENSORS.items():
            mm.seek(reading_offset + index * reading_size)
            raw = mm.read(reading_size)
            value = struct.unpack_from('d', raw, VALUE_OFFSET)[0]  # double!
            data[name] = round(value, 2)

    producer.send('sensor-data', data)
    print(data)
    time.sleep(2)