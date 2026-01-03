from pyspark.sql import SparkSession

def get_spark_session(app_name="FraudDetection"):
    return SparkSession.builder \
        .appName(app_name) \
        .getOrCreate()

def quiet_logs(spark):
    spark.sparkContext.setLogLevel("ERROR")
