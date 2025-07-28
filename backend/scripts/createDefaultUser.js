const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');
const User = require('../models/User');
require('dotenv').config();

async function createDefaultUser() {
  try {
    // Connect to MongoDB
    await mongoose.connect(process.env.MONGODB_URI || 'mongodb://localhost:27017/labmonitor', {
      useNewUrlParser: true,
      useUnifiedTopology: true,
    });

    // Check if admin user already exists
    const existingAdmin = await User.findOne({ username: 'admin' });
    if (existingAdmin) {
      console.log('✅ Admin user already exists');
      process.exit(0);
    }

    // Create default admin user
    const passwordHash = await bcrypt.hash('admin123', 12); // Higher salt rounds for security
    const adminUser = new User({
      username: 'admin',
      passwordHash: passwordHash,
      role: 'admin'
    });

    await adminUser.save();
    console.log('✅ Default admin user created successfully!');
    console.log('📋 Login credentials:');
    console.log('   Username: admin');
    console.log('   Password: admin123');
    console.log('   Role: admin');
    console.log('');
    console.log('⚠️  IMPORTANT: Change the password after first login!');

  } catch (error) {
    console.error('❌ Error creating default user:', error);
  } finally {
    await mongoose.disconnect();
  }
}

createDefaultUser(); 