
import json
from pathlib import Path

STATE_FILE = Path(__file__).resolve().parent / "device_state.json"

DEFAULT_STATE = {
    "lighting": "OFF",
    "cooling": "OFF"
}


def get_device_state():
    if not STATE_FILE.exists():
        save_device_state(DEFAULT_STATE)

    with open(STATE_FILE, "r") as file:
        return json.load(file)


def save_device_state(state):
    with open(STATE_FILE, "w") as file:
        json.dump(state, file, indent=4)


def set_device_state(device, status):
    state = get_device_state()
    state[device] = status
    save_device_state(state)
    return state
