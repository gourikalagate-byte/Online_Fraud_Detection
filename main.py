

from contextlib import asynccontextmanager
import logging
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field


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


# Load model when application starts
@asynccontextmanager
async def lifespan(app: FastAPI):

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

    yield


# Create FastAPI application
app = FastAPI(
    title="UPI Fraud Detection API",
    description="Machine Learning Based Online Banking Fraud Detection",
    version="1.0.0",
    lifespan=lifespan
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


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

