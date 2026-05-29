from kafka import KafkaConsumer
import json

consumer = KafkaConsumer(
    'sensor-topic',
    bootstrap_servers='localhost:9092',
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

print("Consumer gestartet, warte auf Nachrichten...")

for message in consumer:
    print(f"Empfangen: {message.value}")