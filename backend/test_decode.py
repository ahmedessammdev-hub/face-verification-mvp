from jose import jwt

SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"

token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsImV4cCI6MTc4NDA2OTc1Mn0.l4WU9mqIRD-yr5UUeqj7-z6vNYZaUCMLOGnQenM7E5Y"

try:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    print("Decoded payload:")
    print(payload)
    print(f"\nSubject (sub): {payload.get('sub')}")
except Exception as e:
    print(f"Error: {e}")
