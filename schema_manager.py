class SchemaManager:

    def __init__(self):

        self.schemas = {
            1: {
                "temperature",
                "humidity"
            },

            2: {
                "temp_c",
                "humidity_pct",
                "battery_level"
            },

            3: {
                "temperature_celsius",
                "humidity",
                "battery_voltage",
                "firmware"
            }
        }

        self.common_fields = {
            "event_id",
            "device_id",
            "timestamp"
        }

        self.detected_changes = []

    def detect_schema(self, event):

        fields = set(event.keys()) - self.common_fields

        for version, expected_fields in self.schemas.items():

            if fields == expected_fields:
                return version, []

        # Find the closest matching schema
        best_version = None
        best_score = -1

        for version, expected_fields in self.schemas.items():

            score = len(fields.intersection(expected_fields))

            if score > best_score:
                best_score = score
                best_version = version

        expected = self.schemas[best_version]

        missing = expected - fields
        new_fields = fields - expected

        changes = []

        if missing:
            changes.append(f"Missing fields: {missing}")

        if new_fields:
            changes.append(f"New fields: {new_fields}")

        self.detected_changes.append({
            "event_id": event.get("event_id"),
            "version": best_version,
            "changes": changes
        })

        return best_version, changes


if __name__ == "__main__":

    manager = SchemaManager()

    test_event = {
        "event_id": 101,
        "device_id": "IOT-101",
        "timestamp": "2026-11-30T08:00:00",
        "temp_c": 32.5,
        "humidity_pct": 65,
        "battery_level": 90
    }

    version, changes = manager.detect_schema(test_event)

    print("Detected Schema Version:", version)
    print("Schema Changes:", changes)
