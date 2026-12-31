import os
from dotenv import load_dotenv

load_dotenv()

MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import json
import paho.mqtt.client as mqtt
from notifications.alert_manager import check_sensor_alerts

from datetime import datetime
from database.database import create_table, save_reading

BROKER = "localhost"
PORT = 8883
TOPIC = "smart_home/sensors"


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connected to MQTT broker!")
        client.subscribe(TOPIC)
        print(f"Listening to topic: {TOPIC}")
    else:
        print("MQTT connection failed:", reason_code)


def on_message(client, userdata, message):
    try:
        data = json.loads(message.payload.decode())

        # Add a timestamp if the publisher did not provide one.
        data.setdefault("timestamp", datetime.now().isoformat())

        save_reading(data)
        check_sensor_alerts(data)

        print("Sensor reading received and saved!")
        print(data)
        print("-" * 40)

    except Exception as error:
        print("Error processing message:", error)


if __name__ == "__main__":
    create_table()

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="smart_home_database_subscriber"
    )

    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.tls_set(ca_certs=r"C:\Program Files\Mosquitto\certs\ca.crt")

    client.on_connect = on_connect
    client.on_message = on_message

    print("Starting MQTT subscriber...")

    client.connect(BROKER, PORT, 60)

    try:
        client.loop_forever()
    except KeyboardInterrupt:
        print("\nSubscriber stopped.")
        client.disconnect()
