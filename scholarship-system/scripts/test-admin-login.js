/**
 * Script to test admin login credentials
 * Run: node scripts/test-admin-login.js
 */

const mysql = require('mysql2/promise');
const bcrypt = require('bcryptjs');
require('dotenv').config();

async function testAdminLogin() {
  let connection;
  
  try {
    // Create connection
    connection = await mysql.createConnection({
      host: process.env.DB_HOST || 'localhost',
      user: process.env.DB_USER || 'root',
      password: process.env.DB_PASSWORD || '',
      port: process.env.DB_PORT || 3306,
      database: process.env.DB_NAME || 'scholarship_db'
    });

    console.log('✅ Connected to database\n');

    // Get all admins
    const [admins] = await connection.query('SELECT * FROM Admin');
    
    if (admins.length === 0) {
      console.log('❌ No admin users found in database!');
      return;
    }

    console.log(`📋 Found ${admins.length} admin user(s):\n`);

    for (const admin of admins) {
      console.log(`Username: ${admin.username}`);
      console.log(`Role: ${admin.role}`);
      console.log(`Password Hash: ${admin.password.substring(0, 20)}...`);
      
      // Test password
      const testPassword = 'password123';
      const isValid = await bcrypt.compare(testPassword, admin.password);
      
      console.log(`Password 'password123' is ${isValid ? '✅ VALID' : '❌ INVALID'}`);
      console.log('---\n');
    }

    // Test specific credentials
    console.log('\n🧪 Testing login credentials:');
    const testUsername = 'admin';
    const testPassword = 'password123';
    
    const [rows] = await connection.query(
      'SELECT * FROM Admin WHERE username = ?',
      [testUsername]
    );

    if (rows.length === 0) {
      console.log(`❌ Username '${testUsername}' not found`);
    } else {
      const admin = rows[0];
      const validPassword = await bcrypt.compare(testPassword, admin.password);
      
      if (validPassword) {
        console.log(`✅ Login would succeed with:`);
        console.log(`   Username: ${testUsername}`);
        console.log(`   Password: ${testPassword}`);
      } else {
        console.log(`❌ Password '${testPassword}' is incorrect for '${testUsername}'`);
        console.log(`   The password hash in DB doesn't match 'password123'`);
        console.log(`   You may need to update the password hash.`);
      }
    }

  } catch (error) {
    console.error('❌ Error:', error.message);
    if (error.code === 'ER_NO_SUCH_TABLE') {
      console.error('\n💡 Make sure you have run the schema.sql file first!');
    } else if (error.code === 'ECONNREFUSED' || error.code === 'ENOTFOUND') {
      console.error('\n💡 Check your .env file and database connection settings!');
    }
  } finally {
    if (connection) {
      await connection.end();
    }
  }
}

testAdminLogin();

