# VeriFlow Demo Users Guide

## 🎭 Test Different User Roles

I've created 4 demo users with different roles and permissions so you can test the dashboard from different perspectives.

### 🔐 Login Credentials

#### 1. **CEO** (Full Access)
```
Username: ceo
Password: password123
```
**Permissions:**
- ✅ View Financial Data
- ✅ Set Payment Amounts
- ✅ Mark as Paid
- ✅ Export Financial Data
- ✅ Assign Cases
- ✅ Approve Submissions
- ✅ Reopen Cases
- ✅ Generate Reports

**What to expect:**
- Full dashboard with all stats
- Financial section visible
- All action buttons enabled
- Can see revenue and payment data

---

#### 2. **Admin** (Full Access)
```
Username: admin_user
Password: password123
```
**Permissions:**
- ✅ Same as CEO (all permissions)

**What to expect:**
- Identical to CEO dashboard
- Full access to all features

---

#### 3. **Operations Manager** (No Financial Access)
```
Username: operations
Password: password123
```
**Permissions:**
- ❌ View Financial Data
- ❌ Set Payment Amounts
- ❌ Mark as Paid
- ❌ Export Financial Data
- ✅ Assign Cases
- ✅ Approve Submissions
- ✅ Reopen Cases
- ❌ Generate Reports

**What to expect:**
- Dashboard WITHOUT financial section
- No "Financial" menu item in sidebar
- Can manage cases but not payments
- Cannot see revenue/payment data

---

#### 4. **Freelancer/Agent** (Limited Access)
```
Username: freelancer
Password: password123
```
**Permissions:**
- ❌ All permissions disabled

**What to expect:**
- Basic dashboard view
- Can only see assigned cases
- No financial data
- No admin actions
- Read-only access

---

## 📊 Sample Data Created

### 7 Test Cases:
1. **CASE-0001** - NEW (High Priority)
2. **CASE-0002** - ASSIGNED to Freelancer (Medium)
3. **CASE-0003** - IN_PROGRESS by Freelancer (High)
4. **CASE-0004** - SUBMITTED (Urgent)
5. **CASE-0005** - APPROVED (Medium)
6. **CASE-0006** - COMPLETED - $150 payment (Low)
7. **CASE-0007** - PAID - $200 payment (Medium)

All cases belong to **Demo Company**

---

## 🧪 How to Test

### 1. Test CEO Dashboard
```bash
# Login at http://localhost:5173
Username: ceo
Password: password123
```
**Check:**
- ✅ See all 4 stat cards (Total/Active/Completed/Revenue)
- ✅ Financial menu item visible in sidebar
- ✅ Can click on Financial section
- ✅ See payment amounts on cases
- ✅ All action buttons enabled

### 2. Test Operations Dashboard
```bash
# Logout and login as:
Username: operations
Password: password123
```
**Check:**
- ✅ See 3 stat cards (Total/Active/Completed)
- ❌ NO Financial menu item in sidebar
- ❌ NO Revenue card on dashboard
- ✅ Can assign and approve cases
- ❌ Cannot see payment amounts

### 3. Test Freelancer Dashboard
```bash
# Logout and login as:
Username: freelancer
Password: password123
```
**Check:**
- ✅ See basic dashboard
- ✅ Only see assigned cases (CASE-0002, CASE-0003)
- ❌ No admin actions
- ❌ No financial data
- ✅ Can view case details

---

## 🎨 Visual Differences

### CEO/Admin View:
```
Dashboard
├── Total Cases: 7
├── Active Cases: 3
├── Completed Cases: 2
└── Total Revenue: $350.00  ← VISIBLE

Sidebar:
├── Dashboard
├── Cases
├── Financial  ← VISIBLE
├── Permissions
└── Documents
```

### Operations View:
```
Dashboard
├── Total Cases: 7
├── Active Cases: 3
└── Completed Cases: 2
    (No Revenue card)  ← HIDDEN

Sidebar:
├── Dashboard
├── Cases
├── Permissions  ← No Financial menu
└── Documents
```

### Freelancer View:
```
Dashboard
├── My Cases: 2
└── In Progress: 1
    (Limited stats)

Sidebar:
├── Dashboard
└── Cases
    (Minimal menu)
```

---

## 🔄 Reset Demo Data

If you need to reset or recreate demo users:

```bash
docker-compose exec backend python manage.py seed_demo_users
```

This command is **idempotent** - it won't create duplicates if users already exist.

---

## 📝 Notes

- All users belong to the same company: **Demo Company**
- CEO role has **override logic** - bypasses all permission checks
- Operations role demonstrates **permission-based rendering**
- Freelancer role shows **limited access** scenario
- Financial section is **conditionally rendered** based on `can_view_financial` permission

---

## 🚀 Quick Test Flow

1. **Login as CEO** → See everything
2. **Check Financial menu** → Should be visible
3. **Logout**
4. **Login as Operations** → Financial menu disappears
5. **Try to access /financial** → Should redirect or show error
6. **Logout**
7. **Login as Freelancer** → Minimal access

This demonstrates the **permission-based rendering** working correctly! ✅

---

**Frontend URL:** http://localhost:5173  
**Backend API:** http://localhost:8000/api/v1/
