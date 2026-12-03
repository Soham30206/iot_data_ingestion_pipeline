import json
import random
from datetime import datetime, timezone


def generate_sensor_event(event_id):
    """Generate IoT sensor data with changing schemas."""

    schema_version = (event_id % 3) + 1

    event = {
        "event_id": event_id,
        "device_id": f"IOT-{random.randint(100, 105)}",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    if schema_version == 1:
        event.update({
            "temperature": round(random.uniform(20, 40), 2),
            "humidity": round(random.uniform(30, 80), 2)
        })

    elif schema_version == 2:
        event.update({
            "temp_c": round(random.uniform(20, 40), 2),
            "humidity_pct": round(random.uniform(30, 80), 2),
            "battery_level": random.randint(40, 100)
        })

    else:
        event.update({
            "temperature_celsius": round(random.uniform(20, 40), 2),
            "humidity": round(random.uniform(30, 80), 2),
            "battery_voltage": round(random.uniform(3.2, 4.2), 2),
            "firmware": "3.0"
        })

    return event


if __name__ == "__main__":
    for i in range(1, 6):
        event = generate_sensor_event(i)
        print(json.dumps(event, indent=4))
