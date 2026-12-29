
from pathlib import Path
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

BASE_DIR = Path(__file__).resolve().parent

df = pd.read_csv(BASE_DIR / "upi_fraud_dataset.csv")

# Extract transaction hour
df["hour"] = pd.to_datetime(
    df["timestamp"], errors="coerce"
).dt.hour

# Input features
features = [
    "amount",
    "sender_id",
    "receiver_id",
    "hour",
    "location",
    "merchant_category"
]

X = df[features]
y = df["is_fraud"]

numeric_features = [
    "amount", "sender_id", "receiver_id", "hour"
]

categorical_features = [
    "location", "merchant_category"
]

# Numerical preprocessing
numeric_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="median"))
])

# Categorical preprocessing
categorical_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("num", numeric_transformer, numeric_features),
    ("cat", categorical_transformer, categorical_features)
])

# Complete ML pipeline
model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=250,
        random_state=42,
        class_weight="balanced"
    ))
])

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Train
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, y_pred))
print(classification_report(y_test, y_pred))

# Train final model on complete dataset
model.fit(X, y)

# Save model
joblib.dump(model, BASE_DIR / "model.joblib")

print("Model saved successfully!")
