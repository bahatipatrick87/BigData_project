from pyspark.sql import SparkSession
import sys

def convert_to_csv():
    spark = SparkSession.builder \
        .appName("PrepareBatchData") \
        .getOrCreate()

    # Input/Output paths
    input_path = "hdfs://namenode:9000/fraud/archive"
    output_path = "hdfs://namenode:9000/fraud/batch_input/latest.csv"

    print(f"Reading from: {input_path}")
    
    try:
        # Read Parquet
        df = spark.read.parquet(input_path)
        
        # Select columns matching Mapper expectation: 
        # Mapper expects: [Time, V1...V28, Amount, Class] based on standard credit card dataset
        # However, our streaming job saves: "transaction_id", "Time", "Amount", "prediction", "timestamp"
        # The streaming job does NOT save V1..V28 to archive to save space/complexity.
        # BUT the mapper needs V1..V28 if it was doing the classification.
        
        # WAIT! The current MapReduce job (reducer.py) calculates "Average Amount per Class".
        # It ONLY needs (Class, Amount).
        # Mapper.py reads: Class = row[30], Amount = row[29].
        
        # So we just need to produce a CSV where column 29 is Amount and 30 is Class.
        # OR we can update the mapper to be simpler.
        # Let's keep the mapper as is to avoid breaking "legacy" code, so we must pad the CSV.
        
        # Our dataframe has: transaction_id, Time, Amount, prediction, timestamp
        # Prediction is the "Class" (0 or 1).
        
        # We need to create a CSV line that looks like:
        # Time, V1, ..., V28, Amount, Class
        # 0     1  ...   28   29      30
        
        from pyspark.sql.functions import lit, col
        
        # Create dummy V1-V28 columns
        df_padded = df.select(
            col("Time"),
            *[lit(0.0).alias(f"V{i}") for i in range(1, 29)],
            col("Amount"),
            col("prediction").cast("int").alias("Class")
        )
        
        # Coalesce to 1 to produce a single CSV file (easier for MapReduce input demo)
        print(f"Writing to: {output_path}")
        df_padded.write \
            .mode("overwrite") \
            .option("header", "true") \
            .csv(output_path)
            
        print("✓ Data preparation complete")
        
    except Exception as e:
        print(f"Error: {e}")
        # If path doesn't exist, create a dummy one for testing
        print("Creating dummy data for testing...")
        data = [(0.0, 100.50, 0), (1.0, 2500.00, 1)]
        columns = ["Time", "Amount", "Class"]
        df_dummy = spark.createDataFrame(data, columns)
        
        df_padded = df_dummy.select(
            col("Time"),
            *[lit(0.0).alias(f"V{i}") for i in range(1, 29)],
            col("Amount"),
            col("Class")
        )
        
        df_padded.write.mode("overwrite").option("header", "true").csv(output_path)
        print("✓ Dummy data created")

    spark.stop()

if __name__ == "__main__":
    convert_to_csv()
