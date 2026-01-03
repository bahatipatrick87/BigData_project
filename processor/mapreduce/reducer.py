#!/usr/bin/env python3
import sys

# Reducer: Aggregates counts and average amount per Class

def reducer():
    current_class = None
    current_count = 0
    current_amount_sum = 0.0

    for line in sys.stdin:
        try:
            Class, Amount = line.strip().split('\t')
            Amount = float(Amount)
            
            if current_class == Class:
                current_count += 1
                current_amount_sum += Amount
            else:
                if current_class is not None:
                    # Emit result for previous class
                    avg_amount = current_amount_sum / current_count if current_count > 0 else 0
                    print(f"Class: {current_class}, Count: {current_count}, Avg Amount: {avg_amount:.2f}")
                
                current_class = Class
                current_count = 1
                current_amount_sum = Amount
                
        except ValueError:
            continue

    # Emit last class
    if current_class is not None:
        avg_amount = current_amount_sum / current_count if current_count > 0 else 0
        print(f"Class: {current_class}, Count: {current_count}, Avg Amount: {avg_amount:.2f}")

if __name__ == "__main__":
    reducer()
