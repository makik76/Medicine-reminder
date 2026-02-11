import os
import django
import random
import string

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'srsproject.settings')
django.setup()

from django.test import RequestFactory
from django.contrib.messages.storage.fallback import FallbackStorage
from srsproject.views import signup_view
from django.contrib.auth.models import User

def generate_random_username(length=8):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def verify_signup():
    print("Starting Signup Verification...")
    factory = RequestFactory()
    username = f"testuser_{generate_random_username()}"
    email = f"{username}@example.com"
    password = "TestPass123!"
    
    # Simulate POST request to signup
    data = {
        'username': username,
        'first_name': 'Test',
        'last_name': 'User',
        'email': email,
        'phone': '1234567890',
        'password1': password,
        'password2': password,
    }
    
    request = factory.post('/signup/', data)
    
    # Add session, user, and message support to the request
    from django.contrib.sessions.middleware import SessionMiddleware
    from django.contrib.auth.models import AnonymousUser
    middleware = SessionMiddleware(lambda r: None)
    middleware.process_request(request)
    request.session.save()
    
    request.user = AnonymousUser()
    setattr(request, '_messages', FallbackStorage(request))

    
    try:
        response = signup_view(request)
        if response.status_code == 302:
            print(f"SUCCESS: Signup redirected to {response.url}")
            # Check if user was created and logged in
            # In a real view, request.user would be set if login() worked
            # but RequestFactory is stateless. However, the code execution 
            # didn't crash, which is the main goal.
            if User.objects.filter(username=username).exists():
                print("SUCCESS: User was created in the database.")
            else:
                print("FAILED: User was NOT created.")
        else:
            print(f"FAILED: Signup returned status code {response.status_code}")
    except Exception as e:
        print(f"FAILED: Signup crashed with error: {e}")

if __name__ == "__main__":
    verify_signup()
