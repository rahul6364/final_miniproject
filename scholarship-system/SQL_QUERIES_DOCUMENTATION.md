# SQL Queries Documentation - Scholarship Recommendation System

This document explains all SQL queries used in the project, where they're used, and what DBMS concepts they demonstrate.

---

## 📚 Table of Contents

1. [Authentication Queries](#1-authentication-queries)
2. [CRUD Operations](#2-crud-operations)
3. [JOIN Operations](#3-join-operations)
4. [Filtering and WHERE Clauses](#4-filtering-and-where-clauses)
5. [Recommendation Query (Complex JOIN)](#5-recommendation-query-complex-join)
6. [Application Management Queries](#6-application-management-queries)

---

## 1. Authentication Queries

### 1.1 Student Login Query

**SQL Query:**
```sql
SELECT * FROM Student WHERE email = ?
```

**Location:** `src/controllers/authController.js` - `studentLogin()` function  
**Route:** `POST /auth/student/login`

**Purpose:** Authenticate student by checking if email exists in database

**DBMS Concepts Demonstrated:**
- **SELECT Statement**: Retrieves data from Student table
- **WHERE Clause**: Filters records based on email condition
- **Parameterized Query**: Uses `?` placeholder to prevent SQL injection

**How it works:**
1. Takes email from login form
2. Searches Student table for matching email
3. If found, password is verified using bcrypt
4. Creates session if credentials are valid

---

### 1.2 Admin Login Query

**SQL Query:**
```sql
SELECT * FROM Admin WHERE username = ?
```

**Location:** `src/controllers/authController.js` - `adminLogin()` function  
**Route:** `POST /auth/admin/login`

**Purpose:** Authenticate admin user by username

**DBMS Concepts Demonstrated:**
- **SELECT Statement**: Retrieves admin data
- **WHERE Clause**: Filters by username
- **Parameterized Query**: Security best practice

---

### 1.3 Check Email Exists (Registration)

**SQL Query:**
```sql
SELECT student_id FROM Student WHERE email = ?
```

**Location:** `src/controllers/authController.js` - `studentRegister()` function  
**Route:** `POST /auth/student/register`

**Purpose:** Check if email is already registered before creating new account

**DBMS Concepts Demonstrated:**
- **SELECT with Specific Columns**: Only retrieves `student_id` (not all columns)
- **WHERE Clause**: Conditional filtering
- **Data Integrity**: Prevents duplicate email registrations

---

### 1.4 Student Registration (INSERT)

**SQL Query:**
```sql
INSERT INTO Student (name, email, password, gender, community, religion, income, percentage, sports, disability)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
```

**Location:** `src/controllers/authController.js` - `studentRegister()` function  
**Route:** `POST /auth/student/register`

**Purpose:** Create new student account in database

**DBMS Concepts Demonstrated:**
- **INSERT Statement**: Adds new record to Student table
- **Multiple Column Insert**: Inserts data into 10 columns
- **NULL Values**: Optional fields can be NULL
- **Data Types**: Handles VARCHAR, DECIMAL, TINYINT types

**Fields Inserted:**
- `name`, `email`, `password` (required)
- `gender`, `community`, `religion` (optional)
- `income`, `percentage` (numeric, optional)
- `sports`, `disability` (boolean flags)

---

## 2. CRUD Operations

### 2.1 CREATE - Insert Provider

**SQL Query:**
```sql
INSERT INTO Provider (name, type, contact_email) VALUES (?, ?, ?)
```

**Location:** `src/controllers/adminController.js` - `addProvider()` function  
**Route:** `POST /admin/providers`

**Purpose:** Add new scholarship provider (NGO, Government, etc.)

**DBMS Concepts Demonstrated:**
- **INSERT Operation**: Create new record
- **Foreign Key Relationship**: Provider is referenced by Scholarship table

---

### 2.2 CREATE - Insert Scholarship

**SQL Query:**
```sql
INSERT INTO Scholarship (provider_id, name, amount, deadline, description) 
VALUES (?, ?, ?, ?, ?)
```

**Location:** `src/controllers/adminController.js` - `addScholarship()` function  
**Route:** `POST /admin/scholarships`

**Purpose:** Create new scholarship opportunity

**DBMS Concepts Demonstrated:**
- **INSERT Operation**: Create scholarship record
- **Foreign Key**: `provider_id` references Provider table
- **Cascade Operations**: When provider is deleted, scholarship provider_id becomes NULL

**Related Query (Insert Criteria):**
```sql
INSERT INTO Criteria (scholarship_id, min_income, min_percentage, gender, community, sports_required, disability_required) 
VALUES (?, ?, ?, ?, ?, ?, ?)
```

**Purpose:** Create eligibility criteria for the scholarship (one-to-one relationship)

---

### 2.3 READ - Get Student Profile

**SQL Query:**
```sql
SELECT student_id, name, email, gender, community, religion, income, percentage, sports, disability 
FROM Student 
WHERE student_id = ?
```

**Location:** `src/controllers/studentController.js` - `getProfile()` function  
**Route:** `GET /student/profile`

**Purpose:** Retrieve logged-in student's profile information

**DBMS Concepts Demonstrated:**
- **SELECT with Specific Columns**: Retrieves only needed fields
- **WHERE Clause**: Filters by primary key (student_id)
- **Primary Key Lookup**: Fast retrieval using indexed primary key

---

### 2.4 READ - Get All Scholarships

**SQL Query:**
```sql
SELECT s.scholarship_id, s.name, s.amount, s.deadline, s.description, 
       p.name AS provider_name, p.type AS provider_type
FROM Scholarship s
LEFT JOIN Provider p ON p.provider_id = s.provider_id
ORDER BY s.created_at DESC
```

**Location:** `src/controllers/studentController.js` - `getAllScholarships()` function  
**Route:** `GET /student/scholarships`

**Purpose:** List all available scholarships with provider information

**DBMS Concepts Demonstrated:**
- **LEFT JOIN**: Includes scholarships even if provider is NULL
- **Table Aliases**: `s` for Scholarship, `p` for Provider
- **Column Aliases**: `provider_name`, `provider_type` for readability
- **ORDER BY**: Sorts results by creation date (newest first)

---

### 2.5 READ - Get Scholarship by ID

**SQL Query:**
```sql
SELECT s.*, p.name AS provider_name, p.type AS provider_type,
       c.min_income, c.min_percentage, c.gender, c.community, 
       c.sports_required, c.disability_required
FROM Scholarship s
LEFT JOIN Provider p ON p.provider_id = s.provider_id
LEFT JOIN Criteria c ON c.scholarship_id = s.scholarship_id
WHERE s.scholarship_id = ?
```

**Location:** `src/controllers/scholarshipController.js` - `getScholarshipById()` function  
**Route:** `GET /api/scholarships/:id`

**Purpose:** Get complete scholarship details including provider and criteria

**DBMS Concepts Demonstrated:**
- **Multiple LEFT JOINs**: Joins 3 tables (Scholarship, Provider, Criteria)
- **SELECT * with JOIN**: Gets all columns from main table plus specific from joined tables
- **WHERE with Primary Key**: Efficient lookup

---

### 2.6 UPDATE - Update Scholarship

**SQL Query:**
```sql
UPDATE Scholarship 
SET name = ?, amount = ?, deadline = ?, description = ? 
WHERE scholarship_id = ?
```

**Location:** `src/controllers/adminController.js` - `updateScholarship()` function  
**Route:** `PUT /admin/scholarships/:id`

**Purpose:** Modify existing scholarship information

**DBMS Concepts Demonstrated:**
- **UPDATE Statement**: Modifies existing records
- **SET Clause**: Updates multiple columns
- **WHERE Clause**: Ensures only specific record is updated (prevents accidental mass updates)

**Related Query (Update Criteria):**
```sql
UPDATE Criteria 
SET min_income = ?, min_percentage = ?, gender = ?, community = ?, 
    sports_required = ?, disability_required = ? 
WHERE scholarship_id = ?
```

**Purpose:** Update eligibility criteria for the scholarship

---

### 2.7 DELETE - Delete Scholarship

**SQL Query:**
```sql
DELETE FROM Scholarship WHERE scholarship_id = ?
```

**Location:** `src/controllers/adminController.js` - `deleteScholarship()` function  
**Route:** `DELETE /admin/scholarships/:id`

**Purpose:** Remove scholarship from database

**DBMS Concepts Demonstrated:**
- **DELETE Statement**: Removes record from table
- **CASCADE DELETE**: Due to foreign key constraint, related Criteria records are automatically deleted
- **WHERE Clause**: Ensures only specific record is deleted

**Note:** Because of `ON DELETE CASCADE` in Criteria table, deleting a scholarship automatically deletes its criteria.

---

## 3. JOIN Operations

### 3.1 View Student Applications (INNER JOIN)

**SQL Query:**
```sql
SELECT a.application_id, a.status, a.applied_date,
       s.name AS scholarship_name, s.amount,
       p.name AS provider_name
FROM Application a
JOIN Scholarship s ON s.scholarship_id = a.scholarship_id
LEFT JOIN Provider p ON p.provider_id = s.provider_id
WHERE a.student_id = ?
ORDER BY a.applied_date DESC
```

**Location:** `src/controllers/studentController.js` - `viewApplications()` function  
**Route:** `GET /student/applications`

**Purpose:** Show all applications submitted by logged-in student

**DBMS Concepts Demonstrated:**
- **INNER JOIN**: Application must have matching Scholarship
- **LEFT JOIN**: Includes scholarship even if provider is NULL
- **Multiple JOINs**: Joins 3 tables (Application → Scholarship → Provider)
- **Column Aliases**: Renames columns for clarity
- **ORDER BY**: Sorts by application date (newest first)

**Data Flow:**
```
Application → JOIN → Scholarship → LEFT JOIN → Provider
```

---

### 3.2 Admin View All Applications (Multiple JOINs)

**SQL Query:**
```sql
SELECT a.application_id, a.status, a.applied_date,
       st.name AS student_name, st.email AS student_email,
       s.name AS scholarship_name, s.amount
FROM Application a
JOIN Student st ON st.student_id = a.student_id
JOIN Scholarship s ON s.scholarship_id = a.scholarship_id
ORDER BY a.applied_date DESC
```

**Location:** `src/controllers/adminController.js` - `getAllApplications()` function  
**Route:** `GET /admin/applications`

**Purpose:** Display all student applications with student and scholarship details

**DBMS Concepts Demonstrated:**
- **Multiple INNER JOINs**: Joins 3 tables
- **Relationship Navigation**: Application connects Student and Scholarship
- **Aggregated View**: Shows data from multiple tables in one result

**Table Relationships:**
```
Application (student_id) → Student
Application (scholarship_id) → Scholarship
```

---

### 3.3 View All Students (Admin)

**SQL Query:**
```sql
SELECT student_id, name, email, gender, community, income, percentage, sports, disability 
FROM Student 
ORDER BY created_at DESC
```

**Location:** `src/controllers/adminController.js` - `viewStudents()` function  
**Route:** `GET /admin/students`

**Purpose:** List all registered students for admin review

**DBMS Concepts Demonstrated:**
- **SELECT with Specific Columns**: Retrieves only relevant fields
- **ORDER BY**: Sorts by registration date
- **No JOIN Required**: Single table query

---

## 4. Filtering and WHERE Clauses

### 4.1 Check Duplicate Application

**SQL Query:**
```sql
SELECT * FROM Application 
WHERE student_id = ? AND scholarship_id = ?
```

**Location:** `src/controllers/studentController.js` - `applyForScholarship()` function  
**Route:** `POST /student/apply`

**Purpose:** Prevent student from applying to same scholarship twice

**DBMS Concepts Demonstrated:**
- **WHERE with Multiple Conditions**: Uses AND operator
- **Composite Condition**: Checks both student_id AND scholarship_id
- **Data Integrity**: Ensures one application per student per scholarship

---

### 4.2 Apply for Scholarship (INSERT)

**SQL Query:**
```sql
INSERT INTO Application (student_id, scholarship_id, status) 
VALUES (?, ?, 'PENDING')
```

**Location:** `src/controllers/studentController.js` - `applyForScholarship()` function  
**Route:** `POST /student/apply`

**Purpose:** Create new scholarship application

**DBMS Concepts Demonstrated:**
- **INSERT with Default Value**: Status defaults to 'PENDING'
- **Foreign Keys**: References Student and Scholarship tables
- **ENUM Type**: Status is restricted to 'PENDING', 'APPROVED', 'REJECTED'

---

### 4.3 Update Application Status

**SQL Query:**
```sql
UPDATE Application 
SET status = ? 
WHERE application_id = ?
```

**Location:** `src/controllers/adminController.js` - `updateApplicationStatus()` function  
**Route:** `POST /admin/applications/:id/status`

**Purpose:** Admin approves or rejects student application

**DBMS Concepts Demonstrated:**
- **UPDATE Statement**: Modifies single field
- **WHERE with Primary Key**: Updates specific application
- **ENUM Validation**: Status must be 'PENDING', 'APPROVED', or 'REJECTED'

---

## 5. Recommendation Query (Complex JOIN)

### 5.1 Scholarship Recommendation Query ⭐ **MOST IMPORTANT**

**SQL Query:**
```sql
SELECT sc.name, sc.amount, pr.name AS provider
FROM Student st
JOIN Criteria c ON
    st.income <= c.min_income AND
    st.percentage >= c.min_percentage AND
    (c.gender = 'Any' OR c.gender = st.gender) AND
    (c.community = 'Any' OR c.community = st.community) AND
    (c.sports_required = 0 OR st.sports = 1) AND
    (c.disability_required = 0 OR st.disability = 1)
JOIN Scholarship sc ON sc.scholarship_id = c.scholarship_id
JOIN Provider pr ON pr.provider_id = sc.provider_id
WHERE st.student_id = ?
```

**Location:** `src/controllers/recommendController.js` - `getRecommendations()` function  
**Route:** `GET /api/recommend`

**Purpose:** Find scholarships that match student's profile based on multiple criteria

**DBMS Concepts Demonstrated:**
- **Complex JOIN Conditions**: JOIN with multiple AND/OR conditions
- **Comparison Operators**: `<=`, `>=`, `=`
- **Logical Operators**: AND, OR
- **Multiple JOINs**: Joins 4 tables (Student → Criteria → Scholarship → Provider)
- **Conditional Logic**: Handles 'Any' values and boolean flags
- **Filtering Logic**: 
  - Income must be less than or equal to minimum required
  - Percentage must be greater than or equal to minimum required
  - Gender matches or criteria allows 'Any'
  - Community matches or criteria allows 'Any'
  - Sports requirement: either not required OR student has sports
  - Disability requirement: either not required OR student has disability

**Query Breakdown:**

1. **Start with Student**: `FROM Student st WHERE st.student_id = ?`
2. **Join Criteria with Conditions**: 
   - Income check: `st.income <= c.min_income`
   - Percentage check: `st.percentage >= c.min_percentage`
   - Gender flexibility: `(c.gender = 'Any' OR c.gender = st.gender)`
   - Community flexibility: `(c.community = 'Any' OR c.community = st.community)`
   - Sports check: `(c.sports_required = 0 OR st.sports = 1)`
   - Disability check: `(c.disability_required = 0 OR st.disability = 1)`
3. **Join Scholarship**: Get scholarship details
4. **Join Provider**: Get provider information
5. **Select Results**: Return matching scholarships

**Example Scenario:**
- Student: Income = ₹250,000, Percentage = 88%, Gender = Male, Community = General, Sports = 0, Disability = 0
- Criteria: Min Income = ₹500,000, Min Percentage = 85%, Gender = 'Any', Community = 'Any', Sports = 0, Disability = 0
- Result: ✅ Matches (income and percentage meet requirements, other criteria are flexible)

---

## 6. Application Management Queries

### 6.1 Submit Feedback (INSERT)

**SQL Query:**
```sql
INSERT INTO Feedback (student_id, rating, comment) 
VALUES (?, ?, ?)
```

**Location:** `src/controllers/studentController.js` - `submitFeedback()` function  
**Route:** `POST /student/feedback`

**Purpose:** Store student feedback about the system

**DBMS Concepts Demonstrated:**
- **INSERT Operation**: Create feedback record
- **Foreign Key**: References Student table
- **Data Validation**: Rating must be between 1-5 (enforced by CHECK constraint)

---

## 📊 Summary of DBMS Concepts Used

### Query Types:
- ✅ **SELECT** - Data retrieval (READ)
- ✅ **INSERT** - Data creation (CREATE)
- ✅ **UPDATE** - Data modification (UPDATE)
- ✅ **DELETE** - Data removal (DELETE)

### Advanced Concepts:
- ✅ **JOIN Operations**: INNER JOIN, LEFT JOIN
- ✅ **Multiple JOINs**: Joining 3-4 tables
- ✅ **WHERE Clauses**: Filtering with conditions
- ✅ **Complex Conditions**: AND, OR operators
- ✅ **Comparison Operators**: `=`, `<=`, `>=`
- ✅ **ORDER BY**: Sorting results
- ✅ **Column Aliases**: AS keyword
- ✅ **Table Aliases**: Short names for readability
- ✅ **Parameterized Queries**: Prepared statements (security)
- ✅ **Foreign Keys**: Referential integrity
- ✅ **CASCADE Operations**: Automatic deletion
- ✅ **ENUM Types**: Restricted value sets
- ✅ **Primary Keys**: Unique identification
- ✅ **NULL Values**: Optional fields

### Security:
- ✅ **SQL Injection Prevention**: Parameterized queries with `?`
- ✅ **Password Hashing**: bcrypt (not plain text in database)

---

## 🎯 Key Queries for Project Presentation

### Must Explain:

1. **Recommendation Query** (Most Complex)
   - Demonstrates: Complex JOINs, multiple conditions, filtering logic
   - Location: `src/controllers/recommendController.js`

2. **Student Registration** (INSERT)
   - Demonstrates: Data insertion, validation, foreign keys
   - Location: `src/controllers/authController.js`

3. **View Applications with JOINs**
   - Demonstrates: Multiple table joins, data aggregation
   - Location: `src/controllers/studentController.js` and `adminController.js`

4. **CRUD Operations**
   - CREATE: Insert Provider, Scholarship, Criteria
   - READ: Get Scholarships, Applications
   - UPDATE: Update Scholarship, Application Status
   - DELETE: Delete Scholarship

---

## 📝 Notes for Presentation

1. **Explain the Recommendation Query in detail** - It's the most complex and demonstrates advanced SQL
2. **Show JOIN relationships** - Draw the table relationships
3. **Demonstrate CRUD** - Show examples of each operation
4. **Highlight Security** - Parameterized queries prevent SQL injection
5. **Show Data Flow** - How data moves through the system

---

**Total Queries Documented: 20+ SQL queries**

This documentation covers all SQL operations in the Scholarship Recommendation System!

