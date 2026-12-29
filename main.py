
<<<<<<< HEAD
=======

>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488
from contextlib import asynccontextmanager
from pathlib import Path
import os

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

MODEL_PATH = Path(__file__).with_name("model.joblib")

model = None


<<<<<<< HEAD
class Transaction(BaseModel):
    amount: float = Field(ge=0)
    sender_id: int = Field(ge=0)
    receiver_id: int = Field(ge=0)
    hour: int = Field(ge=0, le=23)
    location: str
    merchant_category: str
=======
# Logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


# Model file path
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "fraud-detection.joblib"


# Input categories
AccountType = Literal[
    "Savings", "Current", "Salary", "NRI", "Fixed Deposit"
]

TransactionType = Literal[
    "UPI", "IMPS", "NEFT", "POS", "ATM_Withdrawal",
    "Net_Banking", "RTGS", "Auto_Debit", "Cheque",
    "Credit_Card"
]

Direction = Literal["Debit", "Credit"]

MerchantCategory = Literal[
    "Retail", "Food & Dining", "E-Commerce", "Travel",
    "Salary", "Peer Transfer", "Utilities", "Healthcare",
    "Entertainment", "Government", "Investment",
    "Education", "Insurance", "Fuel", "Real Estate"
]

State = Literal[
    "Maharashtra", "Karnataka", "Tamil Nadu", "Delhi",
    "Gujarat", "Telangana", "West Bengal", "Rajasthan",
    "UP", "Punjab"
]

LoanType = Literal[
    "Personal", "Home", "Auto", "Business",
    "Education", "Gold"
]

TransactionStatus = Literal[
    "Success", "Failed", "Reversed", "Pending"
]

Channel = Literal[
    "Mobile_App", "Web", "ATM", "POS_Terminal",
    "Branch", "API"
]

KYCStatus = Literal[
    "Verified", "Pending", "Expired"
]


# Input validation
class Features(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False
    )

    transaction_amount: float = Field(ge=0)
    account_balance: float = Field(ge=0)
    credit_score: int = Field(ge=0, le=1000)

    has_loan: Literal[0, 1]

    emi_amount: float = Field(ge=0)
    transaction_hour: int = Field(ge=0, le=23)

    account_type: AccountType
    transaction_type: TransactionType
    transaction_direction: Direction
    merchant_category: MerchantCategory
    state: State

    loan_type: LoanType | None

    transaction_status: TransactionStatus
    channel: Channel
    kyc_status: KYCStatus


# Prediction response
class Prediction(BaseModel):

    prediction: Literal["Legitimate", "Fraudulent"]
    fraud_probability: float = Field(ge=0, le=1)
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488


# Load model when application starts
@asynccontextmanager
async def lifespan(app: FastAPI):
<<<<<<< HEAD
    global model

    if not MODEL_PATH.exists():
        raise RuntimeError("Run train.py first")

    model = joblib.load(MODEL_PATH)
=======

    try:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model file not found: {MODEL_PATH}"
            )

        app.state.model = joblib.load(MODEL_PATH)

        log.info("Fraud detection model loaded successfully")

    except Exception:
        log.exception("Failed to load model")
        raise
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488

    yield

    model = None


# Create FastAPI application
app = FastAPI(
    title="UPI Fraud Detection API",
<<<<<<< HEAD
    lifespan=lifespan
)

FRONTEND_ORIGIN = os.getenv(
    "FRONTEND_ORIGIN",
    "http://localhost:8080"
=======
    description="Machine Learning Based Online Banking Fraud Detection",
    version="1.0.0",
    lifespan=lifespan
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
<<<<<<< HEAD
    allow_origins=[
        x.strip() for x in FRONTEND_ORIGIN.split(",")
    ],
    allow_credentials=True,
=======
    allow_origins=["*"],
>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488
    allow_methods=["*"],
    allow_headers=["*"]
)


<<<<<<< HEAD
@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_loaded": model is not None
    }


@app.post("/predict")
def predict(data: Transaction):

    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded"
        )

    try:
        input_data = pd.DataFrame([
            data.model_dump()
        ])

        prediction = int(model.predict(input_data)[0])

        probability = float(
            model.predict_proba(input_data)[0][1]
        )

        return {
            "prediction": prediction,
            "label": "Fraud" if prediction == 1 else "Not Fraud",
            "fraud_probability": round(probability, 4)
        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
=======
# Home route
@app.get("/")
def home():

    return {
        "message": "UPI Fraud Detection API is running",
        "status": "success"
    }


# Health route
@app.get("/health")
def health():

    return {
        "status": "ok",
        "model_loaded": hasattr(app.state, "model")
    }


# Prediction route
@app.post("/predict", response_model=Prediction)
def predict(features: Features):

    try:

        # Convert input into DataFrame
        frame = pd.DataFrame([
            features.model_dump()
        ])

        # Get trained model
        model = app.state.model

        # Check fraud class
        classes = list(model.classes_)

        if 1 not in classes:
            raise ValueError("Fraud class not found in model")

        fraud_column = classes.index(1)

        # Calculate fraud probability
        score = float(
            model.predict_proba(frame)[0, fraud_column]
        )

        # Classification
        result = (
            "Fraudulent"
            if score >= 0.5
            else "Legitimate"
        )

        # Return result
        return Prediction(
            prediction=result,
            fraud_probability=score
        )

    except Exception:

        log.exception("Fraud prediction failed")

        raise HTTPException(
            status_code=500,
            detail="Prediction unavailable"
        )

>>>>>>> 8a7ef904b0013ccfeb384068d9ea310a307e8488
