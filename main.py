
from contextlib import asynccontextmanager
import logging
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field

log = logging.getLogger(__name__)

MODEL_PATH = Path(__file__).with_name("fraud-detection.joblib")


# Load ML model
@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        app.state.model = joblib.load(MODEL_PATH)
        log.info("ML Model loaded successfully")
    except Exception:
        log.exception("Model loading failed")
        raise

    yield


app = FastAPI(
    title="UPI Fraud Detection API",
    description="Machine Learning based transaction fraud detection",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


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

KYCStatus = Literal["Verified", "Pending", "Expired"]


class Features(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        allow_inf_nan=False,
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


class Prediction(BaseModel):
    prediction: Literal["Legitimate", "Fraudulent"]
    fraud_probability: float = Field(ge=0, le=1)


# Home route
@app.get("/")
def home():
    return {
        "message": "UPI Fraud Detection API is running"
    }


# Health check
@app.get("/health")
def health():
    return {"status": "ok"}


# Prediction route
@app.post("/predict", response_model=Prediction)
def predict(features: Features) -> Prediction:

    try:
        frame = pd.DataFrame([features.model_dump()])

        model = app.state.model

        fraud_column = list(model.classes_).index(1)

        score = float(
            model.predict_proba(frame)[0, fraud_column]
        )

        result = (
            "Fraudulent"
            if score >= 0.5
            else "Legitimate"
        )

        return Prediction(
            prediction=result,
            fraud_probability=score,
        )

    except Exception:
        log.exception("Fraud prediction failed")

        raise HTTPException(
            status_code=500,
            detail="Prediction unavailable",
        )
