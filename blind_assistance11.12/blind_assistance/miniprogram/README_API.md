# 微信小程序调用 Flask API 配置指南

## 📋 项目结构

```
blind_assistance/
├── miniprogram/
│   ├── config/
│   │   └── api.js           # API 配置文件（后端地址）
│   ├── utils/
│   │   └── api.js           # API 工具函数（封装请求）
│   └── pages/
│       └── index/
│           ├── index.js     # 主页面逻辑（已修改）
│           ├── index.wxml   # 主页面结构（已修改）
│           └── index.wxss   # 主页面样式（已修改）
```

## 🚀 快速开始

### 1. 启动 Flask 后端服务器

在 PowerShell 中运行：

```powershell
cd "d:\1sempolyu\CV\project\addmore\models\research\object_detection\backend"
D:/Miniconda3/envs/assistive-blind/python.exe app_object_only.py
```

确保看到以下输出：
```
✅ TensorFlow 物体检测模型加载完成!
 * Running on http://localhost:5000
```

### 2. 配置微信开发者工具

#### 2.1 允许本地调试

1. 打开微信开发者工具
2. 右上角 **详情** → **本地设置**
3. ✅ 勾选 **不校验合法域名、web-view（业务域名）、TLS 版本以及 HTTPS 证书**
4. ✅ 勾选 **启用本地调试**

#### 2.2 导入项目

1. 选择 **导入项目**
2. 项目目录：`d:\1sempolyu\CV\project\addmore\models\research\object_detection\blind_assistance11.12\blind_assistance`
3. AppID：选择 **测试号** 或使用您的 AppID

### 3. 测试功能

小程序启动后会自动检查后端连接：

- **服务器状态指示器**：右上角显示"已连接"（绿色）或"连接失败"（红色）
- **三种识别模式**：
  - 📝 **文字识别** - OCR 识别图片中的文字
  - 🎯 **物体检测** - 检测图片中的物体（目前可用）
  - 🏠 **场景识别** - 识别场景类型（需要 PyTorch 模块）

### 4. 使用流程

1. **点击"切换模式"** - 选择识别模式
2. **点击"拍照识别"** - 拍摄照片
3. **等待识别结果** - 结果显示在下方
4. **语音播报** - 自动朗读识别结果（需开启 TTS）

## 🔧 API 配置说明

### 配置文件：`miniprogram/config/api.js`

```javascript
const config = {
  development: {
    baseURL: 'http://localhost:5000',  // 本地调试地址
    timeout: 30000
  },
  production: {
    baseURL: 'https://your-domain.com',  // 云服务器地址
    timeout: 30000
  }
};

const currentEnv = 'development';  // 当前环境
```

**本地调试时**：
- `currentEnv = 'development'`
- `baseURL = 'http://localhost:5000'`

**云部署后**：
- `currentEnv = 'production'`
- `baseURL = 'https://您的域名.com'`
- 需要配置微信小程序合法域名（服务器管理 → 开发设置 → 服务器域名）

## 📡 API 接口说明

### 1. 健康检查
```javascript
GET /api/health
响应: { status: 'ok', message: '...', version: '1.0.0' }
```

### 2. 文字识别
```javascript
POST /api/detect/text
请求: { imageBase64: "..." }
响应: { 
  success: true, 
  data: { 
    text: "识别的文字", 
    confidence: 85.5 
  } 
}
```

### 3. 物体检测
```javascript
POST /api/detect/objects
请求: { imageBase64: "..." }
响应: { 
  success: true, 
  data: { 
    objects: [
      { name: 'person', confidence: 0.95, distance: 0.45 }
    ],
    warnings: ["⚠️ 警告: person 距离过近！"],
    count: 1
  } 
}
```

### 4. 场景识别
```javascript
POST /api/detect/scene
请求: { imageBase64: "..." }
响应: { 
  success: true, 
  data: { 
    scenes: [
      { name: 'living_room', confidence: 0.85, rank: 1 }
    ],
    main_scene: 'living_room'
  } 
}
```

## 🐛 常见问题

### 1. 小程序显示"连接失败"

**原因**：Flask 服务器未启动或端口被占用

**解决**：
```powershell
# 检查 Flask 是否运行
tasklist | findstr python

# 如果没有，启动服务器
D:/Miniconda3/envs/assistive-blind/python.exe backend/app_object_only.py
```

### 2. 请求超时或网络错误

**原因**：微信开发者工具未允许本地调试

**解决**：
1. 详情 → 本地设置
2. ✅ 不校验合法域名
3. ✅ 启用本地调试

### 3. 图片识别失败

**原因**：模型加载失败或图片格式错误

**解决**：
- 检查 Flask 控制台是否有错误信息
- 确认模型文件存在（`ssd_mobilenet_v2_coco_2018_03_29/frozen_inference_graph.pb`）
- 查看小程序控制台的网络请求详情

### 4. 场景识别报错

**原因**：PyTorch 模块加载失败

**解决**：
- 暂时只使用物体检测功能
- 或解决 PyTorch 兼容性问题后使用场景识别

## 📝 代码修改说明

### 主要修改：

1. **`config/api.js`** - 新增 API 配置
2. **`utils/api.js`** - 新增 API 工具函数
3. **`pages/index/index.js`** - 替换云函数调用为 HTTP 请求
4. **`pages/index/index.wxml`** - 添加模式切换和状态显示
5. **`pages/index/index.wxss`** - 优化界面样式

### 核心变化：

**之前（云函数）**：
```javascript
const uploadRes = await wx.cloud.uploadFile({ cloudPath, filePath });
const ocrRes = await wx.cloud.callFunction({ name: 'OCR', data: { fileID } });
```

**现在（HTTP API）**：
```javascript
const api = require('../../utils/api.js');
const result = await api.detectObjects(filePath);  // 直接传本地文件路径
```

## 🌐 云部署步骤（后续）

1. **租用云服务器**（腾讯云/阿里云）
2. **部署 Flask 应用**（使用 Gunicorn + Nginx）
3. **配置 HTTPS**（Let's Encrypt 免费证书）
4. **修改小程序配置**：
   - `config/api.js` 中 `currentEnv = 'production'`
   - `baseURL = 'https://您的域名.com'`
5. **微信公众平台配置服务器域名**

## 📞 技术支持

如遇问题，请检查：
1. Flask 服务器是否正常运行
2. 微信开发者工具是否允许本地调试
3. 网络请求是否成功（查看控制台）
4. 后端日志是否有错误信息
