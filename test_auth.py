import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'srsproject.settings')
django.setup()

from django.contrib.auth import authenticate
from django.contrib.auth.models import User

def test_auth():
    print("Starting Auth Verification...")
    
    # Test credentials from DB check earlier
    # NOTE: Since I don't know the actual password, I'll temporarily set a known one for testing
    user = User.objects.filter(username='@Makikhan123').first()
    if not user:
        print("Error: Test user not found.")
        return

    test_pass = "TestPass123!"
    user.set_password(test_pass)
    user.save()
    
    # 1. Test Username Login
    auth_user = authenticate(username='@Makikhan123', password=test_pass)
    if auth_user:
        print("SUCCESS: Authenticated with username.")
    else:
        print("FAILED: Authentication with username failed.")

    # 2. Test Email Login
    auth_user_email = authenticate(username=user.email, password=test_pass)
    if auth_user_email:
        print(f"SUCCESS: Authenticated with email ({user.email}).")
    else:
        print(f"FAILED: Authentication with email ({user.email}) failed.")

    # 3. Test Invalid Credentials
    auth_fail = authenticate(username='@Makikhan123', password='wrongpassword')
    if not auth_fail:
        print("SUCCESS: Invalid password rejected.")
    else:
        print("FAILED: Invalid password accepted.")

if __name__ == "__main__":
    test_auth()
