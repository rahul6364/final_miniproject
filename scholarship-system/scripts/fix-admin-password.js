/**
 * Script to fix admin passwords
 * This will update all admin passwords to 'password123' with correct bcrypt hash
 * Run: node scripts/fix-admin-password.js
 */

const mysql = require('mysql2/promise');
const bcrypt = require('bcryptjs');
require('dotenv').config();

async function fixAdminPasswords() {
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

    // Generate correct password hash for 'password123'
    const password = 'password123';
    const hashedPassword = await bcrypt.hash(password, 10);
    
    console.log('🔑 Generated password hash for "password123"');
    console.log(`Hash: ${hashedPassword}\n`);

    // Update all admin passwords
    const [result] = await connection.query(
      'UPDATE Admin SET password = ?',
      [hashedPassword]
    );

    console.log(`✅ Updated ${result.affectedRows} admin user(s)\n`);

    // Verify the update
    const [admins] = await connection.query('SELECT username, role FROM Admin');
    
    console.log('📋 Updated admin users:');
    for (const admin of admins) {
      console.log(`   - ${admin.username} (${admin.role})`);
    }

    console.log('\n✅ All admin passwords have been updated!');
    console.log('\n📋 Login Credentials:');
    console.log('   Username: admin (or superadmin)');
    console.log('   Password: password123');
    console.log('\n🎉 You can now login with these credentials!');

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

fixAdminPasswords();


