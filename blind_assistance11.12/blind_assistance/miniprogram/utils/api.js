/**
 * API 工具类
 * 封装与 Flask 后端的通信
 */

const { API_BASE_URL, API_TIMEOUT, API } = require('../config/api.js');

/**
 * 将图片文件路径转换为 Base64
 * @param {String} filePath - 微信临时文件路径
 * @returns {Promise<String>} Base64 字符串
 */
function imageToBase64(filePath) {
  return new Promise((resolve, reject) => {
    wx.getFileSystemManager().readFile({
      filePath: filePath,
      encoding: 'base64',
      success: res => {
        resolve(res.data);
      },
      fail: err => {
        reject(err);
      }
    });
  });
}

/**
 * 发送 HTTP 请求到 Flask API
 * @param {String} endpoint - API 端点（如 '/api/detect/text'）
 * @param {Object} data - 请求数据
 * @param {String} method - 请求方法（默认 POST）
 * @returns {Promise<Object>} 响应数据
 */
function request(endpoint, data = {}, method = 'POST') {
  return new Promise((resolve, reject) => {
    wx.request({
      url: API_BASE_URL + endpoint,
      method: method,
      data: data,
      header: {
        'Content-Type': 'application/json'
      },
      timeout: API_TIMEOUT,
      success: res => {
        console.log(`API ${endpoint} 响应:`, res);
        
        if (res.statusCode === 200) {
          resolve(res.data);
        } else {
          reject(new Error(`HTTP ${res.statusCode}: ${res.data.error || '请求失败'}`));
        }
      },
      fail: err => {
        console.error(`API ${endpoint} 失败:`, err);
        reject(new Error(`网络请求失败: ${err.errMsg || '未知错误'}`));
      }
    });
  });
}

/**
 * 测试后端连接
 * @returns {Promise<Object>} 健康检查结果
 */
function healthCheck() {
  return request(API.HEALTH, {}, 'GET');
}

/**
 * OCR 文字识别（调用云函数）
 * @param {String} imagePath - 图片临时路径
 * @returns {Promise<Object>} { success, data: { text, confidence } }
 */
async function detectText(imagePath) {
  try {
    console.log('📤 调用云函数OCR，图片路径:', imagePath);
    
    // 上传图片到云存储
    const uploadResult = await wx.cloud.uploadFile({
      cloudPath: `ocr-temp/${Date.now()}-${Math.random().toString(36).slice(2)}.jpg`,
      filePath: imagePath
    });
    
    const fileID = uploadResult.fileID;
    console.log('☁️ 图片已上传到云存储:', fileID);
    
    // 调用云函数OCR
    const res = await wx.cloud.callFunction({
      name: 'OCR',
      data: { fileID }
    });
    
    console.log('✅ 云函数OCR返回:', res);
    
    if (res.result.error) {
      throw new Error(res.result.error);
    }
    
    // 返回统一格式
    return {
      success: true,
      data: {
        text: res.result.text || '未识别到文字',
        confidence: 0.9 // 云函数OCR默认高置信度
      }
    };
  } catch (err) {
    console.error('❌ 云函数OCR调用失败:', err);
    return {
      success: false,
      error: err.message || '文字识别失败'
    };
  }
}

/**
 * 物体检测
 * @param {String} imagePath - 图片临时路径
 * @returns {Promise<Object>} { success, data: { objects, warnings, count } }
 */
async function detectObjects(imagePath) {
  const imageBase64 = await imageToBase64(imagePath);
  return request(API.DETECT_OBJECTS, { imageBase64 });
}

/**
 * 场景识别
 * @param {String} imagePath - 图片临时路径
 * @returns {Promise<Object>} { success, data: { scenes, main_scene } }
 */
async function detectScene(imagePath) {
  const imageBase64 = await imageToBase64(imagePath);
  return request(API.DETECT_SCENE, { imageBase64 });
}

/**
 * 场景识别（别名）
 * @param {String} imagePath - 图片临时路径
 * @returns {Promise<Object>} { success, data: { scene } }
 */
async function recognizeScene(imagePath) {
  return detectScene(imagePath);
}

module.exports = {
  healthCheck,
  detectText,
  detectObjects,
  detectScene,
  recognizeScene  // 添加别名导出
};
