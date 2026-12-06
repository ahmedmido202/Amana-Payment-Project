from pyspark import pipelines as dp
import pyspark.sql.types as T
from pyspark.sql.functions import col

# Event Hubs configuration
EH_NAMESPACE = "amana-events-hub"
EH_NAME = "amana-payments"

EH_CONN_STR = spark.conf.get("connection_String")
# Kafka Consumer configuration

KAFKA_OPTIONS = {
    "kafka.bootstrap.servers": f"{EH_NAMESPACE}.servicebus.windows.net:9093",
    "subscribe": EH_NAME,
    "kafka.sasl.mechanism": "PLAIN",
    "kafka.security.protocol": "SASL_SSL",
    "kafka.sasl.jaas.config": f"kafkashaded.org.apache.kafka.common.security.plain.PlainLoginModule required username=\"$ConnectionString\" password=\"{EH_CONN_STR}\";",
    "kafka.request.timeout.ms": 60000,
    "kafka.session.timeout.ms": 30000,
    "maxOffsetsPerTrigger": 1000,
    "failOnDataLoss": True,
    "startingOffsets": "earliest"
}

@dp.table
def payments_raw():
    df = (
        spark.readStream
        .format("kafka")
        .options(**KAFKA_OPTIONS)
        .load()
    )

    df = df.withColumn(
        "payments", col("value").cast("string")
    )

    return df
