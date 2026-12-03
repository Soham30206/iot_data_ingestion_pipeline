from datetime import datetime, timezone


class DataTransformer:

    def normalize(self, event, schema_version):

        # Identify temperature field
        temperature = (
            event.get("temperature")
            if "temperature" in event
            else event.get("temp_c")
            if "temp_c" in event
            else event.get("temperature_celsius")
        )

        # Identify humidity field
        humidity = event.get(
            "humidity",
            event.get("humidity_pct")
        )

        # Convert values into numeric types
        try:
            temperature = float(temperature)
            humidity = float(humidity)

            battery_level = event.get("battery_level")
            if battery_level is not None:
                battery_level = int(battery_level)

            battery_voltage = event.get("battery_voltage")
            if battery_voltage is not None:
                battery_voltage = float(battery_voltage)

        except (ValueError, TypeError):
            raise ValueError("Invalid sensor data types")

        # Data quality validation
        if not -50 <= temperature <= 100:
            raise ValueError("Temperature out of range")

        if not 0 <= humidity <= 100:
            raise ValueError("Humidity out of range")

        if battery_level is not None:
            if not 0 <= battery_level <= 100:
                raise ValueError("Invalid battery level")

        if battery_voltage is not None:
            if not 0 <= battery_voltage <= 10:
                raise ValueError("Invalid battery voltage")

        # Create standardized record
        record = {
            "event_id": int(event["event_id"]),
            "device_id": str(event["device_id"]),
            "timestamp": event["timestamp"],
            "temperature_c": temperature,
            "humidity_pct": humidity,
            "battery_level": battery_level,
            "battery_voltage": battery_voltage,
            "firmware": event.get("firmware", "Unknown"),
            "schema_version": schema_version,
            "ingestion_timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "quality_status": "Valid"
        }

        return record


if __name__ == "__main__":

    transformer = DataTransformer()

    sample_event = {
        "event_id": 101,
        "device_id": "IOT-101",
        "timestamp": "2026-11-30T08:00:00",
        "temp_c": 32.5,
        "humidity_pct": 65,
        "battery_level": 90
    }

    result = transformer.normalize(sample_event, 2)

    print("Transformed Analytics Record:")
    print(result)
