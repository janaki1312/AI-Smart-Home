from automation.device_controller import (
    get_device_state,
    set_device_state
)

from streamlit_autorefresh import st_autorefresh
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from automation.voice_control import process_command

from pathlib import Path
from ai.energy_optimizer import optimize_energy
from ai.occupancy import load_data, train_model

DB_PATH = Path(__file__).resolve().parent / "database" / "smart_home.db"

st.set_page_config(
    page_title="AI Smart Home",
    page_icon="🏠",
    layout="wide"
)

# Automatically refresh dashboard every 2 seconds
st_autorefresh(
    interval=2000,
    key="smart_home_refresh"
)

st.title("🏠 AI-Powered Smart Home")
st.caption("Intelligent Occupancy Monitoring & Energy Optimization")

# Load database
try:
    df = load_data()
except Exception:
    st.error("Database unavailable. Run the sensor simulator first.")
    st.stop()

if df.empty:
    st.warning("No sensor readings available yet.")
    st.stop()

latest = df.iloc[-1]

# Train model
@st.cache_resource
def get_cached_model():
    return train_model()

model = get_cached_model()

if model is None:
    st.warning("Collect more sensor readings before using AI predictions.")
    st.stop()

features = ["temperature", "motion", "light", "sound"]

prediction = model.predict(
    latest[features].to_frame().T
)[0]

occupied = bool(prediction)

readings = {
    "temperature": latest["temperature"],
    "motion": latest["motion"],
    "light": latest["light"],
    "sound": latest["sound"]
}

energy = optimize_energy(readings, occupied)

# Sensor metrics
st.subheader("Live Sensor Readings")

c1, c2, c3, c4 = st.columns(4)

c1.metric("🌡️ Temperature", f"{latest['temperature']} °C")
c2.metric("🚶 Motion", "Detected" if latest["motion"] else "None")
c3.metric("💡 Light", f"{latest['light']} lux")
c4.metric("🔊 Sound", f"{latest['sound']} dB")

st.divider()

# Occupancy and energy
left, right = st.columns(2)

with left:
    st.subheader("AI Occupancy Prediction")

    if occupied:
        st.success("Someone may be home")
    else:
        st.info("House predicted to be unoccupied")

    st.caption(
        "Prediction based on the current simulated sensor readings."
    )

with right:
    st.subheader("Energy Optimization")

    for device, status in energy["energy_status"].items():
        st.write(f"**{device.title()}:** {status}")

    for recommendation in energy["recommendations"]:
        st.info(recommendation)

st.divider()

# Historical sensor readings
st.subheader("Sensor Analytics")

chart_df = df.tail(100).copy()

chart_df["timestamp"] = pd.to_datetime(chart_df["timestamp"])

fig = px.line(
    chart_df,
    x="timestamp",
    y="temperature",
    title="Temperature History",
    markers=True
)

st.plotly_chart(fig, use_container_width=True)

fig2 = px.line(
    chart_df,
    x="timestamp",
    y="light",
    title="Light Intensity History"
)

st.plotly_chart(fig2, use_container_width=True)

# Recent events
st.subheader("Recent Sensor Activity")

st.dataframe(
    df.tail(10).iloc[::-1],
    use_container_width=True
)

if st.button("🔄 Refresh Dashboard"):
    st.rerun()


def optimize_energy(readings, occupied):

    recommendations = []
    energy_status = {}

    temperature = readings["temperature"]
    motion = readings["motion"]
    light = readings["light"]

    # Lighting optimization
    if not occupied and light > 100:
        recommendations.append(
            "Turn off unnecessary lights to save electricity."
        )
        energy_status["lighting"] = "OFF"

    elif occupied and light < 150:
        recommendations.append(
            "Room is occupied and dark. Consider turning on lights."
        )
        energy_status["lighting"] = "ON"

    else:
        energy_status["lighting"] = "NORMAL"

    # Temperature optimization
    if not occupied and temperature > 28:
        recommendations.append(
            "Reduce cooling while the room is unoccupied."
        )
        energy_status["cooling"] = "ENERGY SAVING"

    elif occupied and temperature > 30:
        recommendations.append(
            "Room temperature is high. Consider activating cooling."
        )
        energy_status["cooling"] = "ON"

    else:
        energy_status["cooling"] = "NORMAL"

    if not recommendations:
        recommendations.append(
            "Current conditions look energy efficient."
        )

    return {
        "recommendations": recommendations,
        "energy_status": energy_status
    }


if __name__ == "__main__":

    sample_readings = {
        "temperature": 31,
        "motion": 0,
        "light": 300,
        "sound": 25
    }

    result = optimize_energy(sample_readings, occupied=False)

    print("ENERGY OPTIMIZATION RESULTS")
    print("---------------------------")

    for recommendation in result["recommendations"]:
        print("-", recommendation)

    print("\nEnergy Status:")

    for device, status in result["energy_status"].items():
        print(device, ":", status)



# SMART DEVICE CONTROL
st.divider()
st.subheader("🏠 Smart Device Control")

device_state = get_device_state()

col1, col2 = st.columns(2)

with col1:
    st.write("💡 Lighting")

    if device_state["lighting"] == "ON":
        st.success("Lights are ON")
    else:
        st.info("Lights are OFF")

    if st.button("Turn Lights ON"):
        set_device_state("lighting", "ON")
        st.rerun()

    if st.button("Turn Lights OFF"):
        set_device_state("lighting", "OFF")
        st.rerun()

with col2:
    st.write("❄️ Cooling")

    if device_state["cooling"] == "ON":
        st.success("Cooling is ON")
    else:
        st.info("Cooling is OFF")

    if st.button("Turn Cooling ON"):
        set_device_state("cooling", "ON")
        st.rerun()

    if st.button("Turn Cooling OFF"):
        set_device_state("cooling", "OFF")
        st.rerun()


# VOICE CONTROL
st.divider()
st.subheader("🎙️ Smart Home Voice Control")

audio_data = st.audio_input("Record your voice command")

if audio_data:
    import speech_recognition as sr

    recognizer = sr.Recognizer()

    try:
        audio = sr.AudioFile(audio_data)

        with audio as source:
            recorded_audio = recognizer.record(source)

        command = recognizer.recognize_google(recorded_audio)

        st.write("You said:", command)

        response, device_status = process_command(command)

        # Update persistent device state
        if device_status:
            for device, status in device_status.items():
                if device in ("lighting", "cooling"):
                    set_device_state(device, status)

        st.success(response)

        if device_status:
            st.write("Updated device status:", device_status)

    except Exception as error:
        st.error(f"Could not process audio: {error}")
