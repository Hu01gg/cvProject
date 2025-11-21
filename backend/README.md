# 盲人辅助视觉系统 - Flask API 后端

## 📁 项目结构

```
backend/
├── app.py                    # Flask 主程序
├── requirements.txt          # Python 依赖包
├── README.md                # 本文件
└── models/                  # AI 模型模块
    ├── __init__.py
    ├── object_detector.py   # 物体检测（TensorFlow）
    ├── scene_recognizer.py  # 场景识别（PyTorch）
    └── ocr_detector.py      # 文字识别（Tesseract）
```

## 🚀 快速开始

### 1. 安装依赖

**方法 1: 使用现有 conda 环境（推荐）**

```powershell
# 激活你的 conda 环境
conda activate assistive-blind

# 安装 Flask 相关包
pip install flask flask-cors
```

**方法 2: 安装所有依赖**

```powershell
cd backend
pip install -r requirements.txt
```

### 2. 检查模型文件

确保以下文件存在于 **项目根目录**（object_detection/）：

#### TensorFlow 物体检测模型
- `ssd_mobilenet_v2_coco_2018_03_29/frozen_inference_graph.pb`
- `data/mscoco_label_map.pbtxt`

#### PyTorch 场景识别模型
- `resnet18_places365.pth.tar`
- `categories_places365.txt`

#### Tesseract OCR
- 已安装 Tesseract-OCR（通常在 `C:\Program Files\Tesseract-OCR\`）
- 已安装中文语言包 `chi_sim`

### 3. 启动服务器

```powershell
cd backend
python app.py
```

成功启动后，你会看到：

```
🚀 正在加载 AI 模型...
📦 正在加载 TensorFlow 物体检测模型...
✅ 物体检测模型加载完成
🏠 正在加载 PyTorch 场景识别模型...
   使用设备: CPU
✅ 场景识别模型加载完成
📝 正在加载 Tesseract OCR 引擎...
   Tesseract 路径: C:\Program Files\Tesseract-OCR\tesseract.exe
   Tesseract 版本: 5.x.x
✅ OCR 引擎加载完成

✅ 所有模型加载完成！

============================================================
🚀 盲人辅助视觉系统 API 服务器
============================================================

📍 服务地址: http://localhost:5000

📝 可用接口:
   • GET  /api/health          - 健康检查
   • POST /api/detect/text     - 文字识别（OCR）
   • POST /api/detect/objects  - 物体检测
   • POST /api/detect/scene    - 场景识别

============================================================
```

## 📡 API 接口文档

### 1. 健康检查

**请求**
```http
GET /api/health
```

**响应**
```json
{
  "status": "ok",
  "message": "盲人辅助视觉系统运行正常",
  "version": "1.0.0"
}
```

### 2. 文字识别（OCR）

**请求**
```http
POST /api/detect/text
Content-Type: application/json

{
  "imageBase64": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}
```

**响应**
```json
{
  "success": true,
  "data": {
    "text": "识别到的文字内容",
    "confidence": 85.5
  }
}
```

### 3. 物体检测

**请求**
```http
POST /api/detect/objects
Content-Type: application/json

{
  "imageBase64": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}
```

**响应**
```json
{
  "success": true,
  "data": {
    "objects": [
      {
        "name": "person",
        "confidence": 0.95,
        "bbox": [0.1, 0.2, 0.8, 0.9],
        "distance": 0.45,
        "center_x": 0.55,
        "center_y": 0.5
      }
    ],
    "warnings": [
      "⚠️ 警告: person 距离过近！(距离: 0.45)"
    ],
    "count": 1
  }
}
```

### 4. 场景识别

**请求**
```http
POST /api/detect/scene
Content-Type: application/json

{
  "imageBase64": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}
```

**响应**
```json
{
  "success": true,
  "data": {
    "scenes": [
      {
        "name": "living_room",
        "confidence": 0.85,
        "rank": 1
      },
      {
        "name": "bedroom",
        "confidence": 0.12,
        "rank": 2
      }
    ],
    "main_scene": "living_room"
  }
}
```

## 🧪 测试接口

### 使用 PowerShell 测试

```powershell
# 测试健康检查
Invoke-WebRequest -Uri "http://localhost:5000/api/health" -Method GET

# 测试物体检测（需要先准备 Base64 图片）
$base64Image = [Convert]::ToBase64String([IO.File]::ReadAllBytes("test.jpg"))
$body = @{ imageBase64 = $base64Image } | ConvertTo-Json
Invoke-WebRequest -Uri "http://localhost:5000/api/detect/objects" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body
```

### 使用 Python 测试

```python
import requests
import base64

# 读取图片
with open('test.jpg', 'rb') as f:
    image_base64 = base64.b64encode(f.read()).decode('utf-8')

# 调用物体检测 API
response = requests.post(
    'http://localhost:5000/api/detect/objects',
    json={'imageBase64': image_base64}
)

print(response.json())
```

## 🔧 常见问题

### 1. 模型文件缺失

**错误**: `FileNotFoundError: 模型文件不存在`

**解决**: 
- 检查 `ssd_mobilenet_v2_coco_2018_03_29/` 目录是否存在
- 运行原始的 `webcam_blind_voice.py` 会自动下载模型

### 2. Tesseract 未安装

**错误**: `未找到 Tesseract OCR！`

**解决**:
1. 下载安装程序: https://github.com/UB-Mannheim/tesseract/wiki
2. 安装时选择中文语言包（chi_sim）
3. 重启 Flask 服务器

### 3. 端口被占用

**错误**: `Address already in use`

**解决**:
```powershell
# 查找占用 5000 端口的进程
netstat -ano | findstr :5000

# 结束进程（替换 <PID> 为实际进程 ID）
taskkill /PID <PID> /F
```

### 4. CORS 跨域问题

**现象**: 微信开发者工具无法调用接口

**解决**: 已在 `app.py` 中配置 `flask-cors`，允许所有来源访问

## 📝 下一步

1. ✅ 后端 API 已完成
2. ⏳ 修改微信小程序前端（调用 Flask API）
3. ⏳ 本地测试（微信开发者工具 + Flask）
4. ⏳ 云端部署（腾讯云 / 阿里云）

## 💡 技术栈

- **Web 框架**: Flask 2.3.0
- **物体检测**: TensorFlow 2.11.0 + SSD MobileNet V2
- **场景识别**: PyTorch 2.0.0 + ResNet18 Places365
- **文字识别**: Tesseract OCR 5.x
- **跨域支持**: Flask-CORS 4.0.0
