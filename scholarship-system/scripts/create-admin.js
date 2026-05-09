/**
 * Script to create an admin user
 * Run: node scripts/create-admin.js
 */

const mysql = require('mysql2/promise');
const bcrypt = require('bcryptjs');
require('dotenv').config();

async function createAdmin() {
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

    console.log('✅ Connected to database');

    // Check if admin already exists
    const [existing] = await connection.query(
      'SELECT * FROM Admin WHERE username = ?',
      ['admin']
    );

    if (existing.length > 0) {
      console.log('⚠️  Admin user already exists!');
      console.log('Username: admin');
      console.log('To reset password, delete the admin and run this script again.');
      return;
    }

    // Create admin
    const password = 'password123';
    const hashedPassword = await bcrypt.hash(password, 10);

    await connection.query(
      'INSERT INTO Admin (username, password, role) VALUES (?, ?, ?)',
      ['admin', hashedPassword, 'admin']
    );

    console.log('✅ Admin user created successfully!');
    console.log('\n📋 Login Credentials:');
    console.log('   Username: admin');
    console.log('   Password: password123');
    console.log('\n⚠️  Please change the password after first login!');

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

createAdmin();

