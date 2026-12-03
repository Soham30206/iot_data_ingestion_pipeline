class PipelineMonitor:

    def __init__(self):

        self.total_events = 0
        self.successful_events = 0
        self.failed_events = 0
        self.schema_changes = 0

        self.schema_versions = {
            1: 0,
            2: 0,
            3: 0
        }

        self.alerts = []

    def record_success(self, version):

        self.total_events += 1
        self.successful_events += 1

        self.schema_versions[version] += 1

    def record_failure(self, message):

        self.total_events += 1
        self.failed_events += 1

        self.alerts.append({
            "type": "Data Quality Failure",
            "message": str(message)
        })

    def record_schema_change(self, message):

        self.schema_changes += 1

        self.alerts.append({
            "type": "Schema Drift",
            "message": str(message)
        })

    def get_quality_score(self):

        if self.total_events == 0:
            return 100

        return round(
            (self.successful_events / self.total_events) * 100,
            2
        )

    def get_health_status(self):

        if self.failed_events > 0:
            return "WARNING"

        return "HEALTHY"

    def display_report(self):

        print("\n========== MONITORING REPORT ==========")

        print("Total Events:", self.total_events)

        print("Successful Events:", self.successful_events)

        print("Failed Events:", self.failed_events)

        print("Schema Changes:", self.schema_changes)

        print("Data Quality Score:", self.get_quality_score(), "%")

        print("Pipeline Status:", self.get_health_status())

        print("Schema Versions:", self.schema_versions)

        print("Alerts:", self.alerts)

        print("=======================================")


if __name__ == "__main__":

    monitor = PipelineMonitor()

    monitor.record_success(1)
    monitor.record_success(2)
    monitor.record_success(3)

    monitor.record_failure("Invalid temperature value")

    monitor.record_schema_change("New sensor field detected")

    monitor.display_report()
