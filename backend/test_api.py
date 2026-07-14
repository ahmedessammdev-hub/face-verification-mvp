import requests
import json
import base64
import numpy as np
from PIL import Image
import io

BASE_URL = "http://localhost:8000"

def create_test_image():
    img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    img = Image.fromarray(img)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG")
    return base64.b64encode(buffer.getvalue()).decode()

print("=" * 50)
print("Testing Face Verification MVP API")
print("=" * 50)

# Test 1: Health check
print("\n[1/8] Health check...")
try:
    resp = requests.get(f"{BASE_URL}/health")
    assert resp.status_code == 200
    print("  [OK] Server is running")
except Exception as e:
    print(f"  [FAIL] Server not running: {e}")
    exit(1)

# Test 2: Register
print("\n[2/8] Register new user...")
test_email = "test@example.com"
test_password = "test123456"
test_name = "Test User"

try:
    resp = requests.post(f"{BASE_URL}/api/auth/register", json={
        "email": test_email,
        "password": test_password,
        "full_name": test_name
    })
    if resp.status_code == 200:
        print("  [OK] User registered")
    elif resp.status_code == 400 and "already registered" in resp.json().get("detail", ""):
        print("  [OK] User already exists")
    else:
        print(f"  [FAIL] Registration failed: {resp.status_code} - {resp.text}")
except Exception as e:
    print(f"  [FAIL] Registration error: {e}")

# Test 3: Login
print("\n[3/8] Login...")
token = None
try:
    resp = requests.post(f"{BASE_URL}/api/auth/login", json={
        "email": test_email,
        "password": test_password
    })
    print(f"  [DEBUG] Status: {resp.status_code}")
    print(f"  [DEBUG] Response: {resp.text[:200]}")
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    print("  [OK] Login successful")
except Exception as e:
    print(f"  [FAIL] Login failed: {e}")
    exit(1)

headers = {"Authorization": f"Bearer {token}"}

# Test 4: Get profile
print("\n[4/8] Get profile...")
try:
    resp = requests.get(f"{BASE_URL}/api/auth/me", headers=headers)
    print(f"  [DEBUG] Status: {resp.status_code}")
    print(f"  [DEBUG] Response: {resp.text[:200]}")
    assert resp.status_code == 200
    print(f"  [OK] Profile: {resp.json()['full_name']}")
except Exception as e:
    print(f"  [FAIL] Profile failed: {e}")

# Test 5: Check face status
print("\n[5/8] Check face status...")
try:
    resp = requests.get(f"{BASE_URL}/api/face/status", headers=headers)
    print(f"  [DEBUG] Status: {resp.status_code}")
    print(f"  [DEBUG] Response: {resp.text[:200]}")
    assert resp.status_code == 200
    has_face = resp.json()["has_face_registered"]
    print(f"  [OK] Face registered: {has_face}")
except Exception as e:
    print(f"  [FAIL] Face status failed: {e}")

# Test 6: Register face
print("\n[6/8] Register face (with test image)...")
try:
    test_image = create_test_image()
    resp = requests.post(f"{BASE_URL}/api/face/register", 
        json={"image": test_image},
        headers=headers
    )
    result = resp.json()
    print(f"  [OK] Face registration: {result.get('message', 'Unknown')}")
except Exception as e:
    print(f"  [FAIL] Face registration failed: {e}")

# Test 7: Verify face
print("\n[7/8] Verify face...")
try:
    test_image = create_test_image()
    resp = requests.post(f"{BASE_URL}/api/face/verify",
        json={"image": test_image},
        headers=headers
    )
    result = resp.json()
    print(f"  [OK] Verification: {result.get('message', 'Unknown')}")
    print(f"       Similarity: {result.get('similarity', 0):.4f}")
except Exception as e:
    print(f"  [FAIL] Verification failed: {e}")

# Test 8: List lectures
print("\n[8/8] List lectures...")
try:
    resp = requests.get(f"{BASE_URL}/api/lectures/")
    assert resp.status_code == 200
    lectures = resp.json()
    print(f"  [OK] Found {len(lectures)} lectures")
    for lec in lectures[:3]:
        print(f"       - {lec['title']}")
except Exception as e:
    print(f"  [FAIL] Lectures failed: {e}")

print("\n" + "=" * 50)
print("API Tests Completed!")
print("=" * 50)
