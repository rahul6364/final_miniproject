const pool = require('../config/db');
const bcrypt = require('bcryptjs');

// GET Login Choice Page
exports.getLoginPage = (req, res) => {
  res.render('index');
};

// POST Student Login
exports.studentLogin = async (req, res) => {
  const { email, password } = req.body;

  if (!email || !password) {
    return res.status(400).json({ error: 'Email and password are required' });
  }

  try {
    // Note: Using bcrypt for security (production best practice)
    // Original requirement: SELECT * FROM Student WHERE email = ? AND password = ?;
    const [rows] = await pool.query(
      'SELECT * FROM Student WHERE email = ?',
      [email]
    );

    if (rows.length === 0) {
      return res.status(401).json({ error: 'Invalid credentials' });
    }

    const student = rows[0];
    const validPassword = await bcrypt.compare(password, student.password);

    if (!validPassword) {
      return res.status(401).json({ error: 'Invalid credentials' });
    }

    req.session.studentId = student.student_id;
    req.session.studentName = student.name;
    req.session.userType = 'student';

    res.redirect('/student/dashboard');
  } catch (error) {
    console.error('Student login error:', error);
    res.status(500).json({ error: 'Server error during login' });
  }
};

// POST Admin Login
exports.adminLogin = async (req, res) => {
  const { username, password } = req.body;

  console.log('🔐 Admin login attempt:', { username, passwordLength: password?.length });

  if (!username || !password) {
    return res.status(400).json({ error: 'Username and password are required' });
  }

  try {
    // Note: Using bcrypt for security (production best practice)
    // Original requirement: SELECT * FROM Admin WHERE username = ? AND password = ?;
    const [rows] = await pool.query(
      'SELECT * FROM Admin WHERE username = ?',
      [username]
    );

    console.log(`📊 Found ${rows.length} admin(s) with username '${username}'`);

    if (rows.length === 0) {
      console.log(`❌ Admin login failed: User '${username}' not found`);
      // Check if any admins exist
      const [allAdmins] = await pool.query('SELECT username FROM Admin LIMIT 5');
      if (allAdmins.length > 0) {
        console.log(`💡 Available admin usernames: ${allAdmins.map(a => a.username).join(', ')}`);
      }
      return res.status(401).json({ error: 'Invalid username or password' });
    }

    const admin = rows[0];
    console.log(`🔍 Checking password for admin ID: ${admin.admin_id}`);
    
    const validPassword = await bcrypt.compare(password, admin.password);
    console.log(`🔑 Password check result: ${validPassword ? 'VALID' : 'INVALID'}`);

    if (!validPassword) {
      console.log(`❌ Admin login failed: Invalid password for user '${username}'`);
      console.log(`💡 Make sure you're using the correct password. Default is 'password123'`);
      return res.status(401).json({ error: 'Invalid username or password' });
    }

    req.session.adminId = admin.admin_id;
    req.session.adminName = admin.username;
    req.session.userType = 'admin';

    console.log(`✅ Admin login successful: ${admin.username} (ID: ${admin.admin_id})`);
    res.redirect('/admin/dashboard');
  } catch (error) {
    console.error('❌ Admin login error:', error);
    console.error('Error details:', {
      message: error.message,
      code: error.code,
      sqlState: error.sqlState
    });
    res.status(500).json({ error: 'Server error during login. Check server logs for details.' });
  }
};

// GET Registration Page
exports.getRegisterPage = (req, res) => {
  res.render('register');
};

// POST Student Registration
exports.studentRegister = async (req, res) => {
  const { name, email, password, gender, community, religion, income, percentage, sports, disability } = req.body;

  // Validation
  if (!name || !email || !password) {
    return res.status(400).json({ error: 'Name, email, and password are required' });
  }

  if (password.length < 6) {
    return res.status(400).json({ error: 'Password must be at least 6 characters' });
  }

  try {
    // Check if email already exists
    const [existing] = await pool.query(
      'SELECT student_id FROM Student WHERE email = ?',
      [email]
    );

    if (existing.length > 0) {
      return res.status(409).json({ error: 'Email already registered. Please login instead.' });
    }

    // Hash password
    const hashedPassword = await bcrypt.hash(password, 10);

    // Insert new student
    await pool.query(
      `INSERT INTO Student (name, email, password, gender, community, religion, income, percentage, sports, disability)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      [
        name,
        email,
        hashedPassword,
        gender || null,
        community || null,
        religion || null,
        income ? parseFloat(income) : null,
        percentage ? parseFloat(percentage) : null,
        sports ? 1 : 0,
        disability ? 1 : 0
      ]
    );

    // Auto-login after registration
    const [newStudent] = await pool.query(
      'SELECT student_id, name FROM Student WHERE email = ?',
      [email]
    );

    req.session.studentId = newStudent[0].student_id;
    req.session.studentName = newStudent[0].name;
    req.session.userType = 'student';

    res.json({ message: 'Registration successful! Redirecting...', redirect: '/student/dashboard' });
  } catch (error) {
    console.error('Registration error:', error);
    res.status(500).json({ error: 'Server error during registration' });
  }
};

// GET Logout
exports.logout = (req, res) => {
  req.session.destroy((err) => {
    if (err) {
      return res.status(500).json({ error: 'Error during logout' });
    }
    res.redirect('/');
  });
};

