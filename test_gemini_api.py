"""
Test script to verify Gemini API key is working.
Run: python test_gemini_api.py
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Fix Windows console encoding
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Load .env file
env_path = Path(__file__).resolve().parent / '.env'
load_dotenv(env_path)

def test_gemini_api():
    """Test if Gemini API key is valid and working"""
    
    api_key = os.environ.get('GEMINI_API_KEY', '').strip()
    
    print("=" * 50)
    print("[TEST] GEMINI API KEY TEST")
    print("=" * 50)
    
    # Check if key exists
    if not api_key:
        print("[FAILED] No API key found in .env file")
        print("   Please add your GEMINI_API_KEY to the .env file")
        return False
    
    if api_key == 'YOUR_API_KEY_HERE':
        print("[FAILED] API key is still the placeholder value")
        print("   Please replace it with your actual API key")
        return False
    
    print(f"[OK] API Key Found: {api_key[:10]}...{api_key[-4:]}")
    
    # Test the API
    try:
        import google.generativeai as genai
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        print("[INFO] Testing API connection...")
        response = model.generate_content("Say 'Hello! API is working!' in exactly 5 words.")
        
        print(f"[SUCCESS] API Response: {response.text}")
        print("=" * 50)
        print("[OK] Your Gemini API key is working correctly!")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"[FAILED] API Error - {e}")
        print("\nPossible issues:")
        print("  1. Invalid API key")
        print("  2. API key expired or disabled")
        print("  3. Network connection issue")
        print("  4. Missing google-generativeai package (pip install google-generativeai)")
        return False

if __name__ == "__main__":
    test_gemini_api()
