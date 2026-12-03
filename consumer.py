import time

from produce import generate_sensor_event
from schema_manager import SchemaManager
from transformer import DataTransformer
from warehouse import DataWarehouse
from monitoring import PipelineMonitor


class IngestionConsumer:

    def __init__(self):

        self.schema_manager = SchemaManager()
        self.transformer = DataTransformer()
        self.warehouse = DataWarehouse()
        self.monitor = PipelineMonitor()

    def process_event(self, event):

        try:
            # Step 1: Detect schema
            version, changes = (
                self.schema_manager.detect_schema(event)
            )

            # Step 2: Monitor schema changes
            for change in changes:
                self.monitor.record_schema_change(change)

            # Step 3: Transform the event
            record = self.transformer.normalize(
                event, version
            )

            # Step 4: Store in warehouse
            self.warehouse.insert_record(record)

            # Step 5: Update monitoring
            self.monitor.record_success(version)

            print(
                f"Event {event['event_id']} successfully processed "
                f"| Schema V{version}"
            )

        except Exception as error:

            self.monitor.record_failure(str(error))

            print("Event failed:", error)

    def start_pipeline(self, total_events=15):

        print("\nStarting IoT Ingestion Pipeline...\n")

        for event_id in range(1, total_events + 1):

            event = generate_sensor_event(event_id)

            print("Incoming Event:", event)

            self.process_event(event)

            time.sleep(1)

        # Display final monitoring report
        self.monitor.display_report()

        print("\n========== WAREHOUSE ==========")

        print(
            "Total Stored Records:",
            self.warehouse.get_total_records()
        )

        print("===============================")


if __name__ == "__main__":

    consumer = IngestionConsumer()

    consumer.start_pipeline()
