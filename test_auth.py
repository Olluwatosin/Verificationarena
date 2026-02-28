"""
Test script for VeriFlow authentication endpoints.
Run: python test_auth.py
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1/auth"

def print_response(title, response):
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)

def main():
    print("\n=== VeriFlow Authentication Test ===\n")
    
    # 1. Login
    print("[1] Login with user1_1...")
    login_data = {
        "username": "user1_1",
        "password": "password123"
    }
    response = requests.post(f"{BASE_URL}/token/", json=login_data)
    print_response("LOGIN", response)
    
    if response.status_code != 200:
        print("\n[ERROR] Login failed!")
        return
    
    tokens = response.json()
    access_token = tokens["access"]
    refresh_token = tokens["refresh"]
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # 2. Get current user
    print("\n[2] Get current user info...")
    response = requests.get(f"{BASE_URL}/users/me/", headers=headers)
    print_response("CURRENT USER", response)
    
    # 3. List users (company-scoped)
    print("\n[3] List users in same company...")
    response = requests.get(f"{BASE_URL}/users/", headers=headers)
    print_response("USER LIST", response)
    
    # 4. Refresh token
    print("\n[4] Refresh access token...")
    response = requests.post(f"{BASE_URL}/token/refresh/", json={"refresh": refresh_token})
    print_response("TOKEN REFRESH", response)
    
    if response.status_code == 200:
        new_tokens = response.json()
        new_access_token = new_tokens["access"]
        new_refresh_token = new_tokens.get("refresh", refresh_token)
        headers = {"Authorization": f"Bearer {new_access_token}"}
    
    # 5. Test invalid credentials (brute force protection)
    print("\n[5] Test brute force protection (wrong password)...")
    bad_login = {
        "username": "user1_1",
        "password": "wrongpassword"
    }
    response = requests.post(f"{BASE_URL}/token/", json=bad_login)
    print_response("FAILED LOGIN", response)
    
    # 6. Logout
    print("\n[6] Logout (blacklist refresh token)...")
    response = requests.post(f"{BASE_URL}/users/logout/", 
                            headers=headers, 
                            json={"refresh": new_refresh_token})
    print_response("LOGOUT", response)
    
    print("\n[SUCCESS] Test Complete!\n")

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Cannot connect to backend. Is it running?")
        print("Run: docker-compose up -d")
    except Exception as e:
        print(f"\n[ERROR] {e}")
