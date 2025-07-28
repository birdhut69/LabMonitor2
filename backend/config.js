require('dotenv').config();

module.exports = {
  mongodb: {
    uri: process.env.MONGODB_URI || 'mongodb://localhost:27017/labmonitor'
  },
  jwt: {
    secret: process.env.JWT_SECRET || 'your-super-secret-jwt-key-change-this-in-production'
  },
  server: {
    port: process.env.PORT || 4000,
    env: process.env.NODE_ENV || 'development'
  }
}; 