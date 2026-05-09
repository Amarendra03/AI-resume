// Environment configuration for production
const ENV = {
  development: {
    API_BASE_URL: 'http://localhost:8000',
    DEBUG: true,
    LOG_LEVEL: 'debug'
  },
  production: {
    API_BASE_URL: process.env.REACT_APP_API_URL || 'https://api.yourproductiondomain.com',
    DEBUG: false,
    LOG_LEVEL: 'error'
  }
};

const currentEnv = process.env.NODE_ENV || 'development';

export const config = {
  ...ENV[currentEnv],
  env: currentEnv,
  isProduction: currentEnv === 'production',
  isDevelopment: currentEnv === 'development'
};

export default config;
