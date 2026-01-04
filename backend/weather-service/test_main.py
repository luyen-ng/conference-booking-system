from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# healthy check test
def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    # Kiểm tra xem kết quả trả về có đúng như file main.py không
    assert response.json() == {"service": "Weather Service", "status": "Active"}

# test forecast endpoint
def test_forecast():
    payload = {"location_name": "London", "date": "2025-12-26"}
    response = client.post("/forecast", json=payload)
    
    # check if request was successful
    assert response.status_code == 200
    
    # check response content
    data = response.json()
    assert data["location_name"] == "London"
    assert "temperature_celsius" in data
    assert "condition" in data