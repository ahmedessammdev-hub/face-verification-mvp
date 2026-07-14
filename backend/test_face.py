import requests
import base64
import numpy as np
from PIL import Image
import io

BASE_URL = "http://localhost:8000"

# Create a simple test image with a face-like pattern
def create_face_image():
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    img[100:380, 170:470] = [200, 180, 160]  # Face oval
    img[150:180, 220:280] = [50, 50, 50]  # Left eye
    img[150:180, 360:420] = [50, 50, 50]  # Right eye
    img[250:320, 280:360] = [150, 100, 100]  # Mouth
    img = Image.fromarray(img)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG")
    return base64.b64encode(buffer.getvalue()).decode()

# Login
print("1. Logging in...")
resp = requests.post(f"{BASE_URL}/api/auth/login", json={
    "email": "test@example.com",
    "password": "test123456"
})
if resp.status_code != 200:
    print(f"Login failed: {resp.text}")
    exit(1)
token = resp.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print("   [OK] Logged in")

# Register face
print("\n2. Registering face...")
face_image = create_face_image()
resp = requests.post(f"{BASE_URL}/api/face/register", 
    json={"image": face_image},
    headers=headers
)
print(f"   Status: {resp.status_code}")
print(f"   Response: {resp.json()}")

# Verify face
print("\n3. Verifying face...")
resp = requests.post(f"{BASE_URL}/api/face/verify",
    json={"image": face_image},
    headers=headers
)
print(f"   Status: {resp.status_code}")
print(f"   Response: {resp.json()}")

print("\nDone!")
