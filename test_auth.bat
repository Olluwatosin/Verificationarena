@echo off
echo === VeriFlow Authentication Test ===
echo.

echo 1. Login with user1_1...
curl -X POST http://localhost:8000/api/v1/auth/token/ -H "Content-Type: application/json" -d "{\"username\": \"user1_1\", \"password\": \"password123\"}" > temp_login.json
echo.

echo Copy the access token from temp_login.json and use it in the next commands:
echo.
type temp_login.json
echo.
echo.

echo 2. Get current user (replace YOUR_TOKEN):
echo curl http://localhost:8000/api/v1/auth/users/me/ -H "Authorization: Bearer YOUR_TOKEN"
echo.

echo 3. List users in company (replace YOUR_TOKEN):
echo curl http://localhost:8000/api/v1/auth/users/ -H "Authorization: Bearer YOUR_TOKEN"
echo.

echo 4. Change password (replace YOUR_TOKEN):
echo curl -X POST http://localhost:8000/api/v1/auth/users/change_password/ -H "Authorization: Bearer YOUR_TOKEN" -H "Content-Type: application/json" -d "{\"old_password\": \"password123\", \"new_password\": \"newpass123\"}"
echo.

pause
