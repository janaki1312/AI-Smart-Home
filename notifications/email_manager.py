
import time
from notifications.email_alerts import send_email_alert

ALERT_COOLDOWN = 300  # 5 minutes

last_alert_time = {}
active_alerts = set()


def trigger_alert(alert_type, subject, message):
    current_time = time.time()

    if alert_type in active_alerts:
        return

    last_sent = last_alert_time.get(alert_type, 0)

    if current_time - last_sent < ALERT_COOLDOWN:
        return

    print(f"Sending alert: {subject}")

    if send_email_alert(subject, message):
        last_alert_time[alert_type] = current_time
        active_alerts.add(alert_type)


def check_sensor_alerts(data):
    temperature = data.get("temperature", 0)
    motion = data.get("motion", 0)

    # High temperature alert
    if temperature >= 35:
        trigger_alert(
            "high_temperature",
            "Smart Home: High Temperature Alert",
            f"Warning! Room temperature has reached {temperature}°C."
        )
    else:
        active_alerts.discard("high_temperature")

    # Motion detection alert
    if motion == 1:
        trigger_alert(
            "motion_detected",
            "Smart Home: Motion Detected",
            "Motion has been detected in your smart home."
        )
    else:
        active_alerts.discard("motion_detected")
