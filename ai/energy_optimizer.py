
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