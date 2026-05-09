# Admin Login Setup Guide

## Problem: Can't Login as Admin

If you can't login as admin, it's likely because:
1. **Admin users don't exist in the database** - You need to run `sample_data.sql` first
2. **Wrong credentials** - Check the default credentials below

## Solution 1: Run Sample Data (Easiest)

In MySQL Workbench (connected to Railway):

1. Make sure you're using the correct database:
   ```sql
   USE scholarship_db;
   ```

2. Run the admin insert from `sample_data.sql`:
   ```sql
   INSERT INTO Admin (username, password, role) VALUES
   ('admin', '$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy', 'admin'),
   ('superadmin', '$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy', 'superadmin');
   ```

3. **Default Admin Credentials:**
   - Username: `admin`
   - Password: `password123`

   OR

   - Username: `superadmin`
   - Password: `password123`

## Solution 2: Use the Create Admin Script

1. Make sure your `.env` file is configured correctly

2. Run the script:
   ```bash
   node scripts/create-admin.js
   ```

3. This will create an admin user with:
   - Username: `admin`
   - Password: `password123`

## Solution 3: Create Admin Manually in MySQL

Run this SQL in MySQL Workbench:

```sql
USE scholarship_db;

-- Create admin with password: password123
INSERT INTO Admin (username, password, role) 
VALUES ('admin', '$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy', 'admin');
```

## Verify Admin Exists

Check if admin users exist:

```sql
USE scholarship_db;
SELECT * FROM Admin;
```

You should see at least one admin user.

## Troubleshooting

**Error: "Invalid credentials"**
- Check that admin users exist: `SELECT * FROM Admin;`
- Verify you're using the correct username (case-sensitive)
- Default password is: `password123`

**Error: "Table Admin doesn't exist"**
- Run `schema.sql` first to create all tables

**Error: Database connection failed**
- Check your `.env` file
- Verify Railway MySQL is running
- Test connection: `npm start` and visit `/api/test-db`

## Test Admin Login

After creating admin:
1. Go to: `http://localhost:5000/auth`
2. Use Admin Login form
3. Enter:
   - Username: `admin`
   - Password: `password123`
4. Click "Admin Login"

You should be redirected to `/admin/dashboard`


