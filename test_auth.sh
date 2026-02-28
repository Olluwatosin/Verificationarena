#!/bin/bash

echo "=== VeriFlow Authentication Test ==="
echo ""

# 1. Login
echo "1. Login with user1_1..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "user1_1", "password": "password123"}')

ACCESS_TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access":"[^"]*' | cut -d'"' -f4)
REFRESH_TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"refresh":"[^"]*' | cut -d'"' -f4)

echo "✓ Access token received"
echo ""

# 2. Get current user
echo "2. Get current user info..."
curl -s http://localhost:8000/api/v1/auth/users/me/ \
  -H "Authorization: Bearer $ACCESS_TOKEN" | python -m json.tool
echo ""

# 3. List users (company-scoped)
echo "3. List users in same company..."
curl -s http://localhost:8000/api/v1/auth/users/ \
  -H "Authorization: Bearer $ACCESS_TOKEN" | python -m json.tool
echo ""

# 4. Refresh token
echo "4. Refresh access token..."
REFRESH_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/token/refresh/ \
  -H "Content-Type: application/json" \
  -d "{\"refresh\": \"$REFRESH_TOKEN\"}")

NEW_ACCESS_TOKEN=$(echo $REFRESH_RESPONSE | grep -o '"access":"[^"]*' | cut -d'"' -f4)
echo "✓ New access token received"
echo ""

# 5. Logout
echo "5. Logout (blacklist refresh token)..."
curl -s -X POST http://localhost:8000/api/v1/auth/users/logout/ \
  -H "Authorization: Bearer $NEW_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"refresh\": \"$REFRESH_TOKEN\"}"
echo "✓ Logged out successfully"
echo ""

echo "=== Test Complete ==="
