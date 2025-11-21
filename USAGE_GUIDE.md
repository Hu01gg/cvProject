# 盲人辅助系统 - 使用指南

## ✨ 系统状态

**🎉 所有功能已启用!**

- ✅ 物体检测 (TensorFlow SSD MobileNet V2)
- ✅ 场景识别 (PyTorch ResNet18 Places365)
- ✅ 文字识别 (Tesseract OCR)

## 🚀 如何使用

### 步骤1: 启动后端服务器

打开PowerShell,运行:

```powershell
cd d:\1sempolyu\CV\project\addmore\models\research\object_detection\backend
D:/Miniconda3/envs/assistive-blind/python.exe app_full.py
```

看到以下输出表示成功:

```
============================================================
正在初始化盲人辅助AI后端服务器...
============================================================

[1/3] 加载物体检测模型 (TensorFlow)...
✅ 物体检测模型加载成功

[2/3] 加载场景识别模型 (PyTorch)...
✅ 场景识别模型加载成功

[3/3] 初始化OCR检测器 (Tesseract)...
✅ OCR检测器初始化成功

============================================================
服务器初始化完成!
============================================================

启动Flask服务器...
访问地址: http://localhost:5000
```

**⚠️ 保持此窗口打开!服务器需要一直运行**

### 步骤2: 打开微信小程序

1. 打开微信开发者工具
2. 导入项目: `d:\1sempolyu\CV\project\addmore\models\research\object_detection\blind_assistance11.12\blind_assistance`
3. **重要**: 点击右上角"详情" → "本地设置" → ✅ 勾选"不校验合法域名"
4. 编译并运行

### 步骤3: 使用小程序

#### 切换功能模式

点击"切换模式"按钮在三种功能间循环:

1. **📝 文字识别** - 识别图片中的文字(中英文)
2. **📦 物体检测** - 检测并标注图片中的物体
3. **🏠 场景识别** - 判断图片的场景类型(海滩、办公室等)

#### 拍照识别

1. 确认当前模式
2. 点击"拍照"按钮
3. 等待识别结果(通常1-2秒)
4. 结果会显示在屏幕上
5. 如果开启了语音播报,会自动朗读结果

#### 开启语音播报

点击"语音播报"开关,识别结果会自动朗读

## 📱 功能详解

### 📝 文字识别 (OCR)

**适用场景:**
- 阅读书籍、报纸
- 识别标识牌
- 读取药品说明书

**使用技巧:**
- 确保光线充足
- 文字尽量清晰
- 避免倾斜角度

**返回信息:**
- 识别出的完整文字内容
- 置信度分数

### 📦 物体检测

**适用场景:**
- 寻找物品
- 识别障碍物
- 了解周围环境

**可检测物体:**
80种常见物体,包括:
- 人物: person
- 交通工具: car, bus, truck, bicycle
- 动物: dog, cat, bird, horse
- 家具: chair, sofa, bed, table
- 电子设备: laptop, mouse, keyboard, tv
- 日用品: bottle, cup, fork, knife
- 等等...

**返回信息:**
- 物体名称
- 置信度(百分比)
- 数量统计
- 危险物体警告(如scissors, knife)

### 🏠 场景识别

**适用场景:**
- 判断当前位置类型
- 了解周围环境
- 导航辅助

**可识别场景:**
365种场景类型,包括:
- 室外: beach, forest, mountain, street, park
- 室内: bedroom, kitchen, office, classroom
- 公共场所: restaurant, hospital, library, gym
- 等等...

**返回信息:**
- 主要场景(最可能的)
- Top 5 场景列表
- 每个场景的置信度

## 🔧 快速测试

### 测试后端API(无需小程序)

```powershell
# 进入backend目录
cd d:\1sempolyu\CV\project\addmore\models\research\object_detection\backend

# 测试物体检测
D:/Miniconda3/envs/assistive-blind/python.exe test_simple.py 1

# 测试场景识别
D:/Miniconda3/envs/assistive-blind/python.exe test_simple.py 2

# 测试文字识别
D:/Miniconda3/envs/assistive-blind/python.exe test_simple.py 3
```

### 健康检查

```powershell
D:/Miniconda3/envs/assistive-blind/python.exe -c "import requests; print(requests.get('http://localhost:5000/api/health').json())"
```

应该显示:
```json
{
  "status": "ok",
  "services": {
    "object_detection": true,
    "scene_recognition": true,
    "ocr": true
  }
}
```

## ❗ 常见问题

### 1. 小程序显示"后端连接失败"

**解决方案:**
- 检查后端服务器是否运行
- 确保服务器显示 `Running on http://127.0.0.1:5000`
- 确认已勾选"不校验合法域名"
- 重启小程序

### 2. 服务器启动后立即关闭

**可能原因:**
- 端口5000被占用

**解决方案:**
```powershell
# 查找占用进程
netstat -ano | findstr ":5000"

# 结束进程(替换<PID>为实际进程ID)
taskkill /PID <PID> /F

# 重新启动服务器
D:/Miniconda3/envs/assistive-blind/python.exe app_full.py
```

### 3. 识别速度慢

**正常情况:**
- 物体检测: 0.5-1秒
- 场景识别: 0.3-0.5秒
- 文字识别: 0.5-2秒

**如果超过5秒:**
- CPU性能限制(正常,所有模型运行在CPU上)
- 第一次识别会稍慢(模型预热)
- 后续识别会加快

### 4. OCR识别不准确

**改进方法:**
- 保证光线充足
- 文字与背景对比度高
- 相机距离适中
- 避免抖动

### 5. 场景识别结果不符合预期

**说明:**
- Places365数据集包含365种特定场景
- 某些中间场景可能分类不准确
- 查看Top 5结果获取更多信息

## 📊 系统架构

```
┌─────────────────┐
│  微信小程序      │  前端UI
│  (WeChat Mini)  │  拍照、显示结果、语音播报
└────────┬────────┘
         │ HTTP POST (base64图片)
         ↓
┌─────────────────┐
│  Flask 服务器   │  http://localhost:5000
│  (app_full.py)  │  接口路由、请求处理
└────────┬────────┘
         │
    ┌────┴─────┬─────────┐
    ↓          ↓         ↓
┌────────┐ ┌──────────┐ ┌─────┐
│TensorFlow│ │PyTorch  │ │Tessr│
│物体检测  │ │场景识别  │ │OCR │
└─────────┘ └──────────┘ └─────┘
```

## 📂 项目文件

### 后端
- `backend/app_full.py` - 完整服务器(推荐使用)
- `backend/models/` - AI模型模块
- `backend/test_*.py` - 测试脚本

### 前端  
- `miniprogram/pages/index/` - 主页面
- `miniprogram/config/api.js` - API配置
- `miniprogram/utils/api.js` - API调用工具

## 🎯 下一步

### 功能增强
- [ ] 添加结果历史记录
- [ ] 支持相册选图
- [ ] 优化语音播报(使用微信TTS)
- [ ] 添加离线模式

### 性能优化
- [ ] 使用GPU加速(如果可用)
- [ ] 模型量化压缩
- [ ] 批量处理优化

### 部署
- [ ] 云服务器部署
- [ ] HTTPS配置
- [ ] 添加用户认证

---

**享受你的盲人辅助AI系统!** 🎉
