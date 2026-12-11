import pandas as pd

# Load the Superstore dataset
df = pd.read_csv("Superstore.csv", encoding="latin1")

# Display dataset information
print("DATASET LOADED SUCCESSFULLY")
print("----------------------------")

print("Total rows:", df.shape[0])
print("Total columns:", df.shape[1])

print("\nCOLUMN NAMES:")
print(df.columns.tolist())

print("\nFIRST 5 RECORDS:")
print(df.head())

print("\nMISSING VALUES:")
print(df.isnull().sum())
