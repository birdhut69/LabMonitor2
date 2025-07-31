const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');
const User = require('../models/User');
require('dotenv').config();

const setupDefaultUsers = async () => {
  try {
    // Connect to MongoDB
    const mongoURI = process.env.MONGODB_URI || 'mongodb://localhost:27017/labmonitor';
    await mongoose.connect(mongoURI, {
      useNewUrlParser: true,
      useUnifiedTopology: true,
    });
    
    console.log('✅ Connected to MongoDB');

    // Check if users already exist
    const existingUsers = await User.countDocuments();
    
    if (existingUsers > 0) {
      console.log('ℹ️  Users already exist, skipping setup');
      return;
    }

    // Create default users
    const defaultUsers = [
      {
        username: 'admin',
        password: 'admin123',
        name: 'System Administrator',
        email: 'admin@labmonitor.com',
        role: 'admin',
        isActive: true,
      },
      {
        username: 'assistant',
        password: 'assistant123',
        name: 'Lab Assistant',
        email: 'assistant@labmonitor.com',
        role: 'assistant',
        isActive: true,
      },
      {
        username: 'demo',
        password: 'demo123',
        name: 'Demo User',
        email: 'demo@labmonitor.com',
        role: 'assistant',
        isActive: true,
      }
    ];

    console.log('📝 Creating default users...');

    for (const userData of defaultUsers) {
      // Hash password
      const saltRounds = 12;
      const hashedPassword = await bcrypt.hash(userData.password, saltRounds);

      // Create user
      const user = new User({
        username: userData.username,
        passwordHash: hashedPassword,
        name: userData.name,
        email: userData.email,
        role: userData.role,
        isActive: userData.isActive,
        createdAt: new Date(),
        lastLogin: null,
      });

      await user.save();
      console.log(`✅ Created user: ${userData.username} (${userData.role})`);
    }

    console.log('\n🎉 Default users setup completed!');
    console.log('\n📋 Default Credentials:');
    console.log('┌─────────────┬─────────────┬─────────────┐');
    console.log('│ Username    │ Password    │ Role        │');
    console.log('├─────────────┼─────────────┼─────────────┤');
    console.log('│ admin       │ admin123    │ admin       │');
    console.log('│ assistant   │ assistant123│ assistant   │');
    console.log('│ demo        │ demo123     │ assistant   │');
    console.log('└─────────────┴─────────────┴─────────────┘');
    console.log('\n⚠️  Remember to change these passwords in production!');

  } catch (error) {
    console.error('❌ Error setting up default users:', error);
  } finally {
    await mongoose.connection.close();
    console.log('✅ Database connection closed');
  }
};

// Run the setup
setupDefaultUsers(); 