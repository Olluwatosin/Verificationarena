"""
Test script for dynamic permission engine.
Run: python test_permissions.py
"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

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
    print("\n=== VeriFlow Permission System Test ===\n")
    
    # 1. Login
    print("[1] Login with user1_1...")
    login_data = {
        "username": "user1_1",
        "password": "password123"
    }
    response = requests.post(f"{BASE_URL}/auth/token/", json=login_data)
    print_response("LOGIN", response)
    
    if response.status_code != 200:
        print("\n[ERROR] Login failed!")
        return
    
    tokens = response.json()
    access_token = tokens["access"]
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # 2. Get my permissions
    print("\n[2] Get my permissions...")
    response = requests.get(f"{BASE_URL}/permissions/permissions/my_permissions/", headers=headers)
    print_response("MY PERMISSIONS", response)
    
    # 3. List all permissions in company
    print("\n[3] List all permissions in company...")
    response = requests.get(f"{BASE_URL}/permissions/permissions/", headers=headers)
    print_response("COMPANY PERMISSIONS", response)
    
    # 4. Get available roles
    print("\n[4] Get available roles...")
    response = requests.get(f"{BASE_URL}/permissions/permissions/roles/", headers=headers)
    print_response("AVAILABLE ROLES", response)
    
    # 5. Get feature flags
    print("\n[5] Get feature flags...")
    response = requests.get(f"{BASE_URL}/permissions/permissions/feature_flags/", headers=headers)
    print_response("FEATURE FLAGS", response)
    
    print("\n[SUCCESS] Permission system test complete!\n")

if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n[ERROR] Cannot connect to backend. Is it running?")
        print("Run: docker-compose up -d")
    except Exception as e:
        print(f"\n[ERROR] {e}")
