import pandas as pd

df = pd.read_csv("dataset/creditcard.csv")

# Display the first 5 rows
print("First 5 Rows:")
print(df.head())

# Display dataset shape
print("\nShape of Dataset:")
print(df.shape)

# Display column names
print("\nColumns:")
print(df.columns)

# Display information about the dataset
print("\nDataset Information:")
print(df.info())

# Check for missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Display class distribution
print("\nClass Distribution:")
print(df["Class"].value_counts())

print(df[df["Class"]==0].head(1))

print(df[df["Class"]==1].head(1))

print(df[df["Class"] == 0].head(1).to_dict("records")[0])

print(df[df["Class"] == 1].head(1).to_dict("records")[0])