# Import testing libraries

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# Sample customer data

customer_data = {
    "call_failure": 8,
    "complains": 0,
    "subscription_length": 35,
    "charge_amount": 1,
    "seconds_of_use": 3000,
    "frequency_of_use": 50,
    "frequency_of_sms": 20,
    "distinct_called_numbers": 15,
    "age_group": 3,
    "tariff_plan": 1,
    "status": 1,
    "age": 30,
    "customer_value": 250.5
}


# Test health endpoint

def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# Test prediction endpoint

def test_prediction():
    response = client.post("/predict", json=customer_data)

    assert response.status_code == 200

    result = response.json()

    assert result["churn_prediction"] in [0, 1]
    assert result["churn_status"] in ["Yes", "No"]
    assert 0 <= result["churn_probability"] <= 1


# Test invalid input

def test_invalid_input():
    invalid_data = customer_data.copy()
    invalid_data["age"] = -5

    response = client.post("/predict", json=invalid_data)

    assert response.status_code == 422