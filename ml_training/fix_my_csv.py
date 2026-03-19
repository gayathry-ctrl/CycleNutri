import pandas as pd
import os
import sys

# This tells the script to look one folder 'up' to find the 'modules' folder
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from modules.irregularity_classifier import classify_irregularity
    print("✓ Successfully found your rules in modules/irregularity_classifier.py")
except ImportError as e:
    print(f"× Error: {e}")
    print("I can't see the 'modules' folder. Ensure fix_my_csv.py is inside ml_training.")
    sys.exit()

def fix_dataset():
    # Since the script is in the same folder as the CSV, we just use the name
    file_path = 'menstrual_cycle_dataset_with_factors.csv'
    
    if not os.path.exists(file_path):
        print(f"× Error: Could not find {file_path} in this folder.")
        return

    # 1. Load the data
    df = pd.read_csv(file_path)
    print(f"Reading {len(df)} rows...")

    # 2. Add the 'irregularity' column using your rules
    # This gives the model the "Answer Key" it was missing
    df['irregularity'] = df.apply(
        lambda row: classify_irregularity(row['Cycle Length'], 0), 
        axis=1
    )

    # 3. Save it
    df.to_csv(file_path, index=False)
    
    print("\n--- SUCCESS ---")
    print("The 'irregularity' column has been added to your CSV.")
    print("\nNew Label Counts (The model will now learn these):")
    print(df['irregularity'].value_counts())

if __name__ == "__main__":
    fix_dataset()