
from pathlib import Path
import pandas as pd
import joblib

<<<<<<< HEAD
=======
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
    precision_score,
    recall_score,
    f1_score,
)

>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

<<<<<<< HEAD
BASE_DIR = Path(__file__).resolve().parent
=======

# 1. Load dataset
BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = BASE_DIR / "indian_banking_transactions.csv"
MODEL_PATH = BASE_DIR / "fraud-detection.joblib"
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488

df = pd.read_csv(BASE_DIR / "upi_fraud_dataset.csv")

<<<<<<< HEAD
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
=======
# 2. Select features
NUMERIC = [
    "transaction_amount",
    "account_balance",
    "credit_score",
    "has_loan",
    "emi_amount",
    "transaction_hour",
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488
]

X = df[features]
y = df["is_fraud"]

numeric_features = [
    "amount", "sender_id", "receiver_id", "hour"
]

<<<<<<< HEAD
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
=======
FEATURES = NUMERIC + CATEGORICAL
TARGET = "is_fraud"

# 3. Check required columns
missing_columns = set(FEATURES + [TARGET]) - set(df.columns)

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")

# 4. Prepare data
df = df[FEATURES + [TARGET]].copy()

print("Dataset shape:", df.shape)

print("Duplicate rows:", df.duplicated().sum())

df[TARGET] = pd.to_numeric(df[TARGET], errors="coerce")

df = df.dropna(subset=[TARGET])

if not df[TARGET].isin([0, 1]).all():
    raise ValueError("Target must contain only 0 and 1.")

df[TARGET] = df[TARGET].astype(int)

# Check both classes
if df[TARGET].nunique() != 2:
    raise ValueError("Dataset must contain both 0 and 1 classes.")

# 5. Separate input and output
X = df[FEATURES]
y = df[TARGET]

print("\nFraud distribution:")
print(y.value_counts())

print("\nFraud percentage:")
print(y.value_counts(normalize=True) * 100)

# 6. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    stratify=y,
    random_state=42,
)

# 7. Numerical preprocessing
numeric = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
])

# 8. Categorical preprocessing
categorical = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore")),
])

# 9. Combine preprocessing
preprocess = ColumnTransformer([
    ("numeric", numeric, NUMERIC),
    ("categorical", categorical, CATEGORICAL),
])

# 10. Create ML model
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488
model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=250,
        random_state=42,
        class_weight="balanced"
    ))
])

<<<<<<< HEAD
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
=======
# 11. Train model
print("\nTraining model...")

model.fit(X_train, y_train)

print("Training completed!")

# 12. Prediction
predicted = model.predict(X_test)

# 13. Model evaluation
print("\nMODEL EVALUATION")
print("----------------------------")

print(f"Accuracy:  {accuracy_score(y_test, predicted):.4f}")

print(f"Precision: {precision_score(y_test, predicted, zero_division=0):.4f}")

print(f"Recall:    {recall_score(y_test, predicted, zero_division=0):.4f}")

print(f"F1 Score:  {f1_score(y_test, predicted, zero_division=0):.4f}")

print("\nConfusion Matrix:")

print(confusion_matrix(y_test, predicted, labels=[0, 1]))

print("\nClassification Report:")

print(classification_report(
    y_test,
    predicted,
    target_names=["Legitimate", "Fraudulent"],
    zero_division=0,
))

# 14. Save trained model
joblib.dump(model, MODEL_PATH)

print("\nModel saved successfully!")

print("Saved file:", MODEL_PATH)

print("\nModel classes:", model.classes_)

print("Saved file:", MODEL_PATH)
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488
