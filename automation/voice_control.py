
import speech_recognition as sr


def listen_for_command(audio_data):
    recognizer = sr.Recognizer()

    try:
        command = recognizer.recognize_google(audio_data)
        return command.lower()

    except sr.UnknownValueError:
        return "Could not understand the command."

    except sr.RequestError:
        return "Speech recognition service unavailable."


def process_command(command):
    command = command.lower()

    # Lighting commands
    if "turn on" in command and "light" in command:
        return "Lights turned ON", {"lighting": "ON"}

    elif "turn off" in command and "light" in command:
        return "Lights turned OFF", {"lighting": "OFF"}

    # Cooling commands
    elif "turn on" in command and (
        "cooling" in command or "ac" in command
    ):
        return "Cooling turned ON", {"cooling": "ON"}

    elif "turn off" in command and (
        "cooling" in command or "ac" in command
    ):
        return "Cooling turned OFF", {"cooling": "OFF"}

    # Information commands
    elif "temperature" in command:
        return "Checking current room temperature.", {}

    elif "energy" in command:
        return "Checking energy status.", {}

    elif "home" in command or "occupancy" in command:
        return "Checking occupancy status.", {}

    else:
        return "Sorry, I don't recognize that command.", {}
