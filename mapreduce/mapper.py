#!/usr/bin/env python3
import sys
import csv

# Mapper: Reads credit card transactions and emits (Class, Amount)
# Input format: Time,V1,...V28,Amount,Class

def mapper():
    reader = csv.reader(sys.stdin)
    try:
        header = next(reader) # Skip header
    except StopIteration:
        return

    for row in reader:
        if len(row) < 31: 
            continue
        try:
            # Class is the last column (index 30), Amount is second to last (index 29)
            # Adjust indices if needed based on exact CSV structure
            # Standard CreditCard.csv: Time (0), V1-V28 (1-28), Amount (29), Class (30)
            Class = row[30]
            Amount = row[29]
            print(f"{Class}\t{Amount}")
        except ValueError:
            continue

if __name__ == "__main__":
    mapper()
