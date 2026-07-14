import requests

BASE_URL = "http://localhost:8000"

# Login
print("Logging in...")
resp = requests.post(f"{BASE_URL}/api/auth/login", json={
    "email": "test@example.com",
    "password": "test123456"
})
print(f"Login status: {resp.status_code}")
token = resp.json()["access_token"]
print(f"Token: {token[:50]}...")

# Test with token
headers = {"Authorization": f"Bearer {token}"}
print(f"\nHeaders: {headers}")

# Get profile
print("\nGetting profile...")
resp = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
print(f"Status: {resp.status_code}")
print(f"Response: {resp.text[:300]}")
