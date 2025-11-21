/**
 * API 配置文件
 * 用于配置后端服务器地址
 */

const config = {
  // 开发环境（本地调试）
  development: {
    baseURL: 'http://172.16.28.239:5000',  // 🔥 真机调试用局域网IP，手机通过WiFi访问
    timeout: 30000 // 30秒超时
  },
  
  // 生产环境（云服务器部署后）
  production: {
    baseURL: 'https://your-domain.com',  // 替换为您的云服务器地址
    timeout: 30000
  }
};

// 当前使用的环境（开发时设为 'development'，部署后改为 'production'）
const currentEnv = 'development';

module.exports = {
  API_BASE_URL: config[currentEnv].baseURL,
  API_TIMEOUT: config[currentEnv].timeout,
  
  // API 端点
  API: {
    HEALTH: '/api/health',
    DETECT_TEXT: '/api/detect/text',
    DETECT_OBJECTS: '/api/detect/objects',
    DETECT_SCENE: '/api/detect/scene'
  }
};
