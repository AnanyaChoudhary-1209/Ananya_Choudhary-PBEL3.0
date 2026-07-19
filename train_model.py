import joblib
from sklearn.model_selection import train_test_split
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Load dataset
df = pd.read_csv("dataset/creditcard.csv")

# Separate features and target
X = df.drop("Class", axis=1)
y = df["Class"]

# Split the dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Create the model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# Train the model
model.fit(X_train, y_train)

# Save the trained model
joblib.dump(model, "model/fraud_model.pkl")

print("Model saved successfully!")

print("Model training completed!")

print("Training Features:", X_train.shape)
print("Testing Features:", X_test.shape)

print("Training Labels:", y_train.shape)
print("Testing Labels:", y_test.shape)

print("Features Shape:", X.shape)
print("Target Shape:", y.shape)

print("\nFirst 5 Target Values:")
print(y.head())

print("###################################")

# Predict on test data
y_pred = model.predict(X_test)

# Accuracy
accuracy = accuracy_score(y_test, y_pred)
print("\nAccuracy:", accuracy)

# Confusion Matrix
print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Classification Report
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Find one fraud sample correctly predicted as fraud
fraud_samples = X_test[(y_test == 1) & (y_pred == 1)]

print("\nCorrectly Predicted Fraud Sample:")
print(fraud_samples.head(1).to_dict("records")[0])