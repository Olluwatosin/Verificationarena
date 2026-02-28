# VeriFlow Authentication & Security

## Overview

VeriFlow implements enterprise-grade authentication with multi-tenant data isolation, JWT tokens, and comprehensive security features.

## Security Features

### 1. Password Security
- **Argon2 Hashing**: Most secure password hashing algorithm
- **Minimum Length**: 8 characters
- **Complexity Requirements**: 
  - Cannot be similar to username/email
  - Cannot be common password
  - Cannot be entirely numeric
  - Must pass Django validators

### 2. JWT Authentication
- **Access Tokens**: 60 minutes lifetime (configurable)
- **Refresh Tokens**: 24 hours lifetime (configurable)
- **Token Rotation**: New refresh token on every refresh
- **Token Blacklisting**: Old tokens invalidated after rotation
- **Company Scoping**: company_id embedded in token claims

### 3. Brute Force Protection (Django Axes)
- **Failure Limit**: 5 failed attempts
- **Lockout Duration**: 1 hour
- **Tracking**: By combination of user + IP
- **Reset**: Automatic reset on successful login

### 4. Rate Limiting
- **Login**: 5 attempts/minute per IP
- **Token Refresh**: 10 attempts/minute per IP
- **Password Change**: 3 attempts/hour per user

### 5. Multi-Tenant Isolation
- **CompanyScopingMiddleware**: Enforces company context on every request
- **Automatic Filtering**: All queries filtered by company_id
- **No Cross-Company Access**: 403 error if company context missing
- **Superuser Override**: Admins can access all companies

### 6. CORS Protection
- **Allowed Origins**: Configured per environment
- **Credentials**: Allowed for authenticated requests
- **Methods**: GET, POST, PUT, PATCH, DELETE, OPTIONS
- **Headers**: Authorization, Content-Type

### 7. CSRF Protection
- **Enabled**: For all state-changing operations
- **Token Required**: For non-API requests
- **Exempt**: API endpoints use JWT instead

## Authentication Flow

### 1. Login (Obtain Tokens)

**Endpoint**: `POST /api/v1/auth/token/`

**Request**:
```json
{
  "username": "user@example.com",
  "password": "securepassword"
}
```

**Response**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "company_id": "company-uuid"
  }
}
```

**Token Claims**:
```json
{
  "token_type": "access",
  "exp": 1234567890,
  "iat": 1234567890,
  "jti": "unique-token-id",
  "user_id": "user-uuid",
  "company_id": "company-uuid",
  "email": "user@example.com"
}
```

### 2. Refresh Token

**Endpoint**: `POST /api/v1/auth/token/refresh/`

**Request**:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response**:
```json
{
  "access": "new-access-token",
  "refresh": "new-refresh-token"
}
```

**Note**: Old refresh token is blacklisted after use.

### 3. Authenticated Requests

**Headers**:
```
Authorization: Bearer <access-token>
Content-Type: application/json
```

**Example**:
```bash
curl -X GET http://localhost:8000/api/v1/cases/ \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..." \
  -H "Content-Type: application/json"
```

### 4. Logout

**Endpoint**: `POST /api/v1/auth/users/logout/`

**Request**:
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

**Response**:
```json
{
  "message": "Logout successful"
}
```

**Note**: Blacklists the refresh token.

### 5. Change Password

**Endpoint**: `POST /api/v1/auth/users/change_password/`

**Request**:
```json
{
  "old_password": "currentpassword",
  "new_password": "newsecurepassword"
}
```

**Response**:
```json
{
  "message": "Password changed successfully"
}
```

**Rate Limit**: 3 attempts per hour per user.

### 6. Get Current User

**Endpoint**: `GET /api/v1/auth/users/me/`

**Response**:
```json
{
  "id": "uuid",
  "username": "user@example.com",
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "company": "company-uuid",
  "company_name": "Test Company",
  "is_active": true
}
```

## Company Scoping

### How It Works

1. **JWT Token Contains company_id**:
   - Embedded during login
   - Extracted by CompanyScopingMiddleware
   - Attached to request.company_id

2. **Middleware Enforcement**:
   - Runs on every request
   - Validates company context
   - Rejects requests without company_id (403)

3. **Service Layer Filtering**:
   - All queries filter by company_id
   - No cross-company data access
   - Automatic in views using request.company_id

### Exempt Endpoints

These endpoints don't require company context:
- `/api/v1/auth/token/` - Login
- `/api/v1/auth/token/refresh/` - Token refresh
- `/api/v1/health/` - Health check
- `/admin/` - Django admin
- `/api/docs/` - API documentation

### Example: Company-Scoped Query

```python
# In views.py
def get_queryset(self):
    if self.request.user.is_superuser:
        return Case.objects.all()
    
    return Case.objects.filter(
        company_id=self.request.company_id
    )
```

## Permission Classes

### Built-in Permissions

1. **IsCompanyMember**:
   - Checks if user belongs to a company
   - Required for most endpoints

2. **HasCompanyPermission**:
   - Checks specific company permissions
   - Based on UserCompanyPermission model

3. **IsSameCompany**:
   - Object-level permission
   - Ensures object belongs to user's company

4. **IsOwnerOrReadOnly**:
   - Object-level permission
   - Only owner can edit

### Specific Permissions

- `CanCreateCases`
- `CanEditCases`
- `CanDeleteCases`
- `CanAssignCases`
- `CanViewFinancial`
- `CanManageUsers`
- `CanViewReports`
- `CanExportData`

### Usage in Views

```python
from apps.core.permissions import IsCompanyMember, CanCreateCases

class CaseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, IsCompanyMember, CanCreateCases]
```

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden (No Company Context)
```json
{
  "error": "Forbidden",
  "detail": "Company context required for this endpoint"
}
```

### 403 Forbidden (No Permission)
```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 429 Too Many Requests
```json
{
  "detail": "Request was throttled. Expected available in X seconds."
}
```

## Security Best Practices

### For Developers

1. **Always Use Permissions**:
   ```python
   permission_classes = [IsAuthenticated, IsCompanyMember]
   ```

2. **Filter by Company**:
   ```python
   queryset = Model.objects.filter(company_id=request.company_id)
   ```

3. **Validate Company Ownership**:
   ```python
   if obj.company_id != request.company_id:
       raise PermissionDenied()
   ```

4. **Use Rate Limiting**:
   ```python
   @method_decorator(ratelimit(key='user', rate='10/h'))
   def sensitive_action(self, request):
       pass
   ```

### For Frontend

1. **Store Tokens Securely**:
   - Use httpOnly cookies (recommended)
   - Or localStorage with XSS protection

2. **Refresh Tokens Proactively**:
   - Refresh before expiration
   - Handle 401 responses

3. **Include Authorization Header**:
   ```javascript
   headers: {
     'Authorization': `Bearer ${accessToken}`,
     'Content-Type': 'application/json'
   }
   ```

4. **Handle Errors**:
   - 401: Redirect to login
   - 403: Show permission denied
   - 429: Show rate limit message

## Testing Authentication

### Get Token
```bash
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "user1_1", "password": "password123"}'
```

### Use Token
```bash
TOKEN="your-access-token"
curl -X GET http://localhost:8000/api/v1/cases/ \
  -H "Authorization: Bearer $TOKEN"
```

### Refresh Token
```bash
curl -X POST http://localhost:8000/api/v1/auth/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh": "your-refresh-token"}'
```

## Configuration

### Environment Variables

```env
# JWT Settings
JWT_ACCESS_TOKEN_LIFETIME=60  # minutes
JWT_REFRESH_TOKEN_LIFETIME=1440  # minutes (24 hours)
JWT_ALGORITHM=HS256

# CORS Settings
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

# Django Secret Key
DJANGO_SECRET_KEY=your-secret-key-here
```

### Settings Files

- `config/settings/base.py` - Base authentication settings
- `config/settings/dev.py` - Development overrides
- `config/settings/prod.py` - Production security settings

## Troubleshooting

### Token Expired
**Error**: `Token is invalid or expired`
**Solution**: Refresh the token or login again

### No Company Context
**Error**: `Company context required for this endpoint`
**Solution**: Ensure user has company assigned

### Account Locked
**Error**: `Account locked: too many login attempts`
**Solution**: Wait 1 hour or contact admin

### Rate Limited
**Error**: `Request was throttled`
**Solution**: Wait and retry after cooldown period

## Security Checklist

- [x] Argon2 password hashing
- [x] JWT with token rotation
- [x] Token blacklisting
- [x] Brute force protection
- [x] Rate limiting
- [x] Company-scoped data isolation
- [x] CORS protection
- [x] CSRF protection
- [x] Secure password policy
- [x] Permission-based access control
- [x] Audit logging (via AuditLog model)

---

**Authentication is production-ready and secure!** 🔒
