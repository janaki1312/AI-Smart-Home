import os
from dotenv import load_dotenv

load_dotenv()

MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

import json
import paho.mqtt.client as mqtt

BROKER = "localhost"
PORT = 8883
TOPIC = "smart_home/sensors"


def publish_readings(data):
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="smart_home_sensor_test"
    )

    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.tls_set(ca_certs=r"C:\Program Files\Mosquitto\certs\ca.crt")
    try:
        print("Connecting to MQTT broker...", flush=True)

        client.connect(BROKER, PORT, 60)

        print("Connected! Starting network loop...", flush=True)

        client.loop_start()

        message = json.dumps(data)

        print("Publishing sensor data...", flush=True)

        result = client.publish(TOPIC, message, qos=1)

        result.wait_for_publish(timeout=5)

        if not result.is_published():
            raise TimeoutError("MQTT publish timed out.")

        print("MQTT: Sensor data published successfully!")

    finally:
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    sample = {
        "temperature": 28.5,
        "motion": 1,
        "light": 250,
        "sound": 40
    }

    publish_readings(sample)