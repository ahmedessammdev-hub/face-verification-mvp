import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 50)
print("Testing Face Verification MVP Backend")
print("=" * 50)

# Test 1: Import check
print("\n[1/5] Testing imports...")
try:
    from app.config import settings
    print(f"  [OK] Config loaded: {settings.APP_NAME}")
except Exception as e:
    print(f"  [FAIL] Config failed: {e}")
    sys.exit(1)

# Test 2: Database check
print("\n[2/5] Testing database...")
try:
    from app.models.database import init_db, SessionLocal
    from sqlalchemy import text
    init_db()
    db = SessionLocal()
    db.execute(text("SELECT 1"))
    db.close()
    print("  [OK] Database initialized")
except Exception as e:
    print(f"  [FAIL] Database failed: {e}")
    sys.exit(1)

# Test 3: Security check
print("\n[3/5] Testing security...")
try:
    from app.utils.security import get_password_hash, verify_password, create_access_token
    test_password = "test123456"
    hashed = get_password_hash(test_password)
    assert verify_password(test_password, hashed), "Password verification failed"
    token = create_access_token({"sub": 1})
    assert token, "Token creation failed"
    print("  [OK] Password hashing works")
    print("  [OK] Token creation works")
except Exception as e:
    print(f"  [FAIL] Security failed: {e}")
    sys.exit(1)

# Test 4: Auth API check
print("\n[4/5] Testing auth API...")
try:
    from app.api.auth import router as auth_router
    print("  [OK] Auth router imported")
except Exception as e:
    print(f"  [FAIL] Auth router failed: {e}")
    sys.exit(1)

# Test 5: Face API check
print("\n[5/5] Testing face API...")
try:
    from app.api.face import router as face_router
    print("  [OK] Face router imported")
except Exception as e:
    print(f"  [FAIL] Face router failed: {e}")
    sys.exit(1)

print("\n" + "=" * 50)
print("All tests passed!")
print("=" * 50)
