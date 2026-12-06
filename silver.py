from pyspark import pipelines as dp
from pyspark.sql.types import *
from pyspark.sql.functions import *


# Payments Schema
payments_schema = StructType([
    StructField("transaction_id", StringType(), True),
    StructField("sender_name", StringType(), True),
    StructField("sender_phone", StringType(), True),
    StructField("receiver_name", StringType(), True),
    StructField("receiver_phone", StringType(), True),
    StructField("bank_id", LongType(), True),
    StructField("wallet_id", LongType(), True),
    StructField("status_id", LongType(), True),
    StructField("type_id", LongType(), True),
    StructField("currency_id", LongType(), True),
    StructField("amount", StringType(), True),
    StructField("transaction_timestamp", TimestampType(), True),
    StructField("reference_number", StringType(), True)
])


# Create Staging Table
dp.create_streaming_table("staging_payments_v2")


# Initial Load
@dp.append_flow(target="staging_payments_v2")
def load_bulk_payments_v2():

    df = spark.readStream.option(
        "skipChangeCommits", "true"
    ).table(
        "amana.bronze.payments_bulk"
    )

    final_df = df.select(*[
        col(field.name).cast(field.dataType).alias(field.name)
        for field in payments_schema.fields
    ])

    return final_df


# Streaming Load
@dp.append_flow(target="staging_payments_v2")
def load_payments_raw_v2():

    df = spark.readStream.table(
        "amana.bronze.payments_raw"
    )

    parsed_df = df.withColumn(
        "parsed_payments",
        from_json(
            col("payments"),
            ArrayType(payments_schema)
        )
    )

    exploded_df = parsed_df.withColumn(
        "payment",
        explode(col("parsed_payments"))
    )

    final_df = exploded_df.select("payment.*")

    return final_df
