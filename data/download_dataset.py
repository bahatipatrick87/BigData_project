import os
import sys

DATASET_PATH = "data/raw/creditcard.csv"
KAGGLE_DATASET = "mlg-ulb/creditcardfraud"

def download_data():
    if os.path.exists(DATASET_PATH):
        print(f"✅ Dataset found at {DATASET_PATH}")
        return

    print("⬇️ Dataset not found. Please download it from Kaggle:")
    print(f"   https://www.kaggle.com/datasets/{KAGGLE_DATASET}")
    print("   Place the 'creditcard.csv' file in 'data/raw/'")
    
    # Optional: Use kaggle API if configured
    # import kaggle
    # kaggle.api.dataset_download_files(KAGGLE_DATASET, path='data/raw', unzip=True)

if __name__ == "__main__":
    # Ensure dir exists
    os.makedirs("data/raw", exist_ok=True)
    download_data()
