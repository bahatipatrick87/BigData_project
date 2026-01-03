from pyspark.sql import SparkSession
import sys

def main():
    spark = SparkSession.builder.appName("01_EDA").getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    
    # Try multiple paths for robustness
    paths = ["data/raw/creditcard.csv", "data/creditcard.csv", "/app/data/creditcard.csv"]
    df = None
    for p in paths:
        try:
            df = spark.read.csv(p, header=True, inferSchema=True)
            print(f"✅ Loaded data from {p}")
            break
        except:
            continue
            
    if df is None:
        print("❌ Data not found.")
        return

    print("--- Schema ---")
    df.printSchema()
    
    print("--- Class Distribution ---")
    df.groupBy("Class").count().show()
    
    print("--- Summary Statistics ---")
    df.select("Amount", "Time").describe().show()

if __name__ == "__main__":
    main()
