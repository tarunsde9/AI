# Import required libraries

from fastapi import FastAPI
import joblib
import pandas as pd

from app.schemas import CustomerData

import logging
import time
from fastapi import Request

# Initialize FastAPI

app = FastAPI(
    title="Customer Churn Prediction API",
    description="API for predicting customer churn",
    version="1.0.0"
)

# Configure application logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


# Load trained model

model = joblib.load("app/model.pkl")

# Log incoming requests and their processing time

@app.middleware("http")
async def log_requests(request: Request, call_next):

    start_time = time.time()

    response = await call_next(request)

    duration = round(time.time() - start_time, 3)

    logger.info(
        "%s %s - Status: %s - Time: %s seconds",
        request.method,
        request.url.path,
        response.status_code,
        duration
    )

    return response

# Health endpoint

@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Prediction endpoint

@app.post("/predict")
def predict_churn(customer: CustomerData):

    # Convert input into DataFrame
    input_data = pd.DataFrame([{
        "Call  Failure": customer.call_failure,
        "Complains": customer.complains,
        "Subscription  Length": customer.subscription_length,
        "Charge  Amount": customer.charge_amount,
        "Seconds of Use": customer.seconds_of_use,
        "Frequency of use": customer.frequency_of_use,
        "Frequency of SMS": customer.frequency_of_sms,
        "Distinct Called Numbers": customer.distinct_called_numbers,
        "Age Group": customer.age_group,
        "Tariff Plan": customer.tariff_plan,
        "Status": customer.status,
        "Age": customer.age,
        "Customer Value": customer.customer_value
    }])

    # Generate prediction
    prediction = int(model.predict(input_data)[0])

    probability = float(model.predict_proba(input_data)[0][1])

    return {
        "churn_prediction": prediction,
        "churn_status": "Yes" if prediction == 1 else "No",
        "churn_probability": round(probability, 4)
    }