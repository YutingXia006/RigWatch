from pyspark.sql import SparkSession #type: ignore
from pyspark.sql.functions import from_json, col #type: ignore
from pyspark.sql.types import StructType, StructField, StringType, FloatType, DoubleType #type: ignore
import os

spark = SparkSession.builder \
    .appName("BattleMachine Pipeline") \
    .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0") \
    .config("spark.jars", "/opt/jars/postgresql-42.7.3.jar") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

schema = StructType([
    StructField("timestamp", DoubleType()),
    StructField("source", StringType()),
    StructField("cpu_package_temp", DoubleType()),
    StructField("cpu_total_load", DoubleType()),
    StructField("gpu_temperature", DoubleType()),
    StructField("gpu_utilization", DoubleType()),
    StructField("physical_memory_load", DoubleType()),
])

df = spark \
    .readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:9092") \
    .option("kafka.security.protocol", "PLAINTEXT") \
    .option("subscribe", "sensor-data") \
    .load()

parsed = df.select(
    from_json(col("value").cast("string"), schema).alias("data")
).select("data.*")

def write_to_postgres(batch_df, batch_id):
    batch_df.write \
        .format("jdbc") \
        .option("url", "jdbc:postgresql://portfolio-db.ctg4s6gqcy01.eu-central-1.rds.amazonaws.com:5432/portfoliodb") \
        .option("dbtable", "sensor_data") \
        .option("user", "adminuser") \
        .option("password", os.environ["DB_PASSWORD"]) \
        .option("driver", "org.postgresql.Driver") \
        .mode("append") \
        .save()
    print(f"Batch {batch_id} in PostgreSQL geschrieben")

query = parsed \
    .writeStream \
    .foreachBatch(write_to_postgres) \
    .start()

query.awaitTermination()