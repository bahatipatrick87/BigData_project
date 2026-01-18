"""
Feature Engineering Module
--------------------------
This utility module centralizes the transformation logic for the Fraud Detection pipeline.
It ensures that Training and Streaming jobs use the exact same feature structure.
"""

from pyspark.ml.feature import VectorAssembler, StandardScaler

def get_feature_pipeline(columns):
    """
    Creates the feature engineering stages for a Spark ML Pipeline.
    
    Logic:
    1. EXCLUDE 'Class' (Target Label)
    2. EXCLUDE 'Time' (Seconds since start - usually non-predictive in raw form)
    3. INCLUDE V1-V28 and 'Amount'
    """
    # Filter columns to get only the independent variables
    feature_cols = [c for c in columns if c not in ['Class', 'Time']]
    
    # Stage 1: Assembler - Combine individual columns into a single 'Vector'
    # Machine Learning models in Spark require a single column called 'features'
    assembler = VectorAssembler(inputCols=feature_cols, outputCol="features_raw")
    
    # Stage 2: Scaler - Standardize features (Mean=0, StdDev=1)
    # This prevents the 'Amount' column from dominating smaller values like 'V1'
    scaler = StandardScaler(inputCol="features_raw", outputCol="features")
    
    return [assembler, scaler]

if __name__ == "__main__":
    print("✅ Feature Engineering Utility: LOADED")
    print("This module is utilized by 03_model_training.py and 05_streaming_prediction.py")
