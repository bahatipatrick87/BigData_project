import json
import os

RESULTS_PATH = "training_results.json"

def main():
    if not os.path.exists(RESULTS_PATH):
        # Checks alternative paths
        if os.path.exists(f"processor/{RESULTS_PATH}"):
            path = f"processor/{RESULTS_PATH}"
        else:
            print("❌ No training results found.")
            return
    else:
        path = RESULTS_PATH

    with open(path, 'r') as f:
        data = json.load(f)
        
    print("=== Model Comparison Report ===")
    comp = data.get('comparison', {})
    
    for metric, details in comp.items():
        print(f"\nMetric: {metric.upper()}")
        print(f"  RF: {details['random_forest']}")
        print(f"  LR: {details['logistic_regression']}")
        print(f"  Winner: {details['winner']}")

    print("\n✅ Comparison Complete.")

if __name__ == "__main__":
    main()
