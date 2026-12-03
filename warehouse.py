import sqlite3


class DataWarehouse:

    def __init__(self, database="iot_warehouse.db"):
        self.database = database
        self.create_table()

    def create_table(self):

        connection = sqlite3.connect(self.database)

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sensor_records (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                event_id INTEGER,

                device_id TEXT,

                timestamp TEXT,

                temperature_c REAL,

                humidity_pct REAL,

                battery_level INTEGER,

                battery_voltage REAL,

                firmware TEXT,

                schema_version INTEGER,

                ingestion_timestamp TEXT,

                quality_status TEXT
            )
        """)

        connection.commit()
        connection.close()

    def insert_record(self, record):

        connection = sqlite3.connect(self.database)

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO sensor_records (
                event_id,
                device_id,
                timestamp,
                temperature_c,
                humidity_pct,
                battery_level,
                battery_voltage,
                firmware,
                schema_version,
                ingestion_timestamp,
                quality_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record["event_id"],
            record["device_id"],
            record["timestamp"],
            record["temperature_c"],
            record["humidity_pct"],
            record["battery_level"],
            record["battery_voltage"],
            record["firmware"],
            record["schema_version"],
            record["ingestion_timestamp"],
            record["quality_status"]
        ))

        connection.commit()
        connection.close()

    def fetch_records(self):

        connection = sqlite3.connect(self.database)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM sensor_records
            ORDER BY id DESC
        """)

        records = cursor.fetchall()

        connection.close()

        return records

    def get_total_records(self):

        connection = sqlite3.connect(self.database)

        cursor = connection.cursor()

        cursor.execute(
            "SELECT COUNT(*) FROM sensor_records"
        )

        total = cursor.fetchone()[0]

        connection.close()

        return total


if __name__ == "__main__":

    warehouse = DataWarehouse()

    print("Database initialized successfully!")

    print(
        "Total stored records:",
        warehouse.get_total_records()
    )
