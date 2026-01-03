from pyspark.ml.feature import VectorAssembler, StandardScaler

def get_feature_pipeline(columns):
    feature_cols = [c for c in columns if c not in ['Class', 'Time']]
    
    assembler = VectorAssembler(inputCols=feature_cols, outputCol="features_raw")
    scaler = StandardScaler(inputCol="features_raw", outputCol="features")
    
    return [assembler, scaler]

if __name__ == "__main__":
    print("This module defines feature transformations.")
