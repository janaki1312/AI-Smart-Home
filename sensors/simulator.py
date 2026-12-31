
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import random
import time
from datetime import datetime

from communication.mqtt_handler import publish_readings


class SmartHomeSensors:
    def __init__(self):
        self.temperature = 27.0
        self.light = 300
        self.sound = 30

    def read_temperature(self):
        self.temperature += random.uniform(-0.5, 0.5)
        self.temperature = max(18, min(40, self.temperature))
        return round(self.temperature, 2)

    def read_motion(self):
        return random.choice([0, 1])

    def read_light(self):
        self.light += random.randint(-40, 40)
        self.light = max(0, min(1000, self.light))
        return self.light

    def read_sound(self):
        self.sound += random.randint(-5, 5)
        self.sound = max(10, min(100, self.sound))
        return self.sound

    def get_all_readings(self):
        return {
            "temperature": self.read_temperature(),
            "motion": self.read_motion(),
            "light": self.read_light(),
            "sound": self.read_sound(),
            "timestamp": datetime.now().isoformat()
        }


if __name__ == "__main__":
    sensors = SmartHomeSensors()

    print("SMART HOME SENSOR SIMULATION STARTED")
    print("------------------------------------")

    try:
        while True:
            data = sensors.get_all_readings()

            print("Generated readings:", data)

            publish_readings(data)

            time.sleep(2)

    except KeyboardInterrupt:
        print("\nSensor simulation stopped.")
