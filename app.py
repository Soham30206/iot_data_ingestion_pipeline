import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px

from produce import generate_sensor_event
from consumer import IngestionConsumer


# Page configuration
st.set_page_config(
    page_title="IoT Ingestion Dashboard",
    page_icon="📡",
    layout="wide"
)


# Initialize application
st.title("📡 IoT Data Ingestion Pipeline")

st.markdown(
    "### Real-Time Sensor Monitoring & Schema Drift Detection"
)

st.caption(
    "Streaming simulation | Schema Evolution | Data Quality"
)


# Initialize consumer
if "consumer" not in st.session_state:
    st.session_state.consumer = IngestionConsumer()


consumer = st.session_state.consumer


# Database connection
def load_data():

    connection = sqlite3.connect("iot_warehouse.db")

    df = pd.read_sql_query(
        "SELECT * FROM sensor_records ORDER BY id DESC",
        connection
    )

    connection.close()

    return df


# Generate sensor events
st.sidebar.header("Pipeline Controls")

number_of_events = st.sidebar.slider(
    "Number of sensor events",
    min_value=1,
    max_value=50,
    value=5
)


if st.sidebar.button("▶ Generate Sensor Events"):

    connection = sqlite3.connect("iot_warehouse.db")

    result = connection.execute(
        "SELECT MAX(event_id) FROM sensor_records"
    ).fetchone()

    connection.close()

    start_id = (result[0] or 0) + 1

    progress = st.progress(0)

    for i in range(number_of_events):

        event = generate_sensor_event(start_id + i)

        consumer.process_event(event)

        progress.progress((i + 1) / number_of_events)

    st.sidebar.success("Sensor events processed!")

    st.rerun()


if st.sidebar.button("🔄 Refresh Dashboard"):
    st.rerun()


# Load records
df = load_data()


# Calculate metrics
total_records = len(df)

if total_records > 0:

    avg_temperature = round(
        df["temperature_c"].mean(), 2
    )

    avg_humidity = round(
        df["humidity_pct"].mean(), 2
    )

    quality_score = round(
        (df["quality_status"].eq("Valid").sum()
         / total_records) * 100, 2
    )

    schema_count = df["schema_version"].nunique()

else:

    avg_temperature = 0
    avg_humidity = 0
    quality_score = 100
    schema_count = 0


# Dashboard metrics
st.subheader("Pipeline Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", total_records)

col2.metric("Avg Temperature", f"{avg_temperature} °C")

col3.metric("Avg Humidity", f"{avg_humidity}%")

col4.metric("Data Quality", f"{quality_score}%")


st.divider()


# Sensor analytics
st.subheader("Sensor Analytics")

if total_records > 0:

    chart1, chart2 = st.columns(2)

    with chart1:

        fig = px.line(
            df.sort_values("id"),
            x="id",
            y="temperature_c",
            title="Temperature Monitoring",
            markers=True
        )

        st.plotly_chart(fig, use_container_width=True)

    with chart2:

        fig = px.line(
            df.sort_values("id"),
            x="id",
            y="humidity_pct",
            title="Humidity Monitoring",
            markers=True
        )

        st.plotly_chart(fig, use_container_width=True)


    # Schema distribution
    st.subheader("Schema Version Distribution")

    schema_data = (
        df["schema_version"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    schema_data.columns = ["Schema Version", "Records"]

    fig = px.bar(
        schema_data,
        x="Schema Version",
        y="Records",
        color="Schema Version",
        title="Sensor Schema Evolution"
    )

    st.plotly_chart(fig, use_container_width=True)


    # Device analytics
    st.subheader("Device Monitoring")

    device_data = (
        df.groupby("device_id")
        .agg(
            Total_Records=("event_id", "count"),
            Avg_Temperature=("temperature_c", "mean"),
            Avg_Humidity=("humidity_pct", "mean")
        )
        .reset_index()
    )

    st.dataframe(
        device_data,
        use_container_width=True
    )


    # Database records
    st.subheader("Analytics-Ready Warehouse Records")

    st.dataframe(
        df,
        use_container_width=True
    )


else:

    st.info(
        "No sensor records available. "
        "Click Generate Sensor Events to start."
    )


# Pipeline health
st.divider()

st.subheader("Pipeline Health")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Successful Events",
    consumer.monitor.successful_events
)

col2.metric(
    "Failed Events",
    consumer.monitor.failed_events
)

col3.metric(
    "Schema Changes",
    consumer.monitor.schema_changes
)


if consumer.monitor.failed_events > 0:

    st.error("Pipeline Warning: Data quality failures detected.")

else:

    st.success("Pipeline Status: Healthy")


# Schema and data quality alerts
st.subheader("Monitoring Alerts")

if consumer.monitor.alerts:

    st.warning("Schema or data quality alerts detected.")

    st.json(consumer.monitor.alerts)

else:

    st.success("No monitoring alerts detected.")


st.caption(
    "IoT Data Ingestion Pipeline | Python 3.11 | Streamlit | SQLite"
)
