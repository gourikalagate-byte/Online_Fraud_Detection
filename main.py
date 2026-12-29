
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


class Transaction(BaseModel):
    amount: float = Field(ge=0)
    sender_id: int = Field(ge=0)
    receiver_id: int = Field(ge=0)
    hour: int = Field(ge=0, le=23)
    location: str
    merchant_category: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    global model

    if not MODEL_PATH.exists():
        raise RuntimeError("Run train.py first")

    model = joblib.load(MODEL_PATH)

    yield

    model = None


app = FastAPI(
    title="UPI Fraud Detection API",
    lifespan=lifespan
)

FRONTEND_ORIGIN = os.getenv(
    "FRONTEND_ORIGIN",
    "http://localhost:8080"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        x.strip() for x in FRONTEND_ORIGIN.split(",")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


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
