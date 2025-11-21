# 🎥 摄像头访问问题解决指南

## ✅ 你的摄像头

**设备**: BisonCam, NB Pro  
**状态**: 硬件正常，系统已识别

## ⚠️ 当前问题

Python 无法访问摄像头，可能是 Windows 隐私设置限制。

## 🔧 解决步骤

### 步骤 1: 设置 Windows 摄像头权限（最重要！）

1. 按 **Win + I** 打开 Windows 设置
2. 点击 **隐私和安全性** (Privacy & Security)
3. 在左侧找到并点击 **相机** (Camera)
4. 确保以下三个选项全部打开：
   - ✅ **相机访问权限** (Camera access)
   - ✅ **允许应用访问你的相机** (Let apps access your camera)
   - ✅ **允许桌面应用访问你的相机** (Let desktop apps access your camera)

⚠️ **特别重要**: 第三个选项 "允许桌面应用访问你的相机" 必须打开！

### 步骤 2: 关闭占用摄像头的程序

检查并关闭以下程序：
- ❌ Microsoft Teams
- ❌ Zoom
- ❌ Skype
- ❌ Discord（视频通话）
- ❌ 浏览器中的视频会议标签页
- ❌ Windows Camera 应用
- ❌ 其他 Python 测试窗口

### 步骤 3: 重启程序

完成上述步骤后，运行：

```powershell
D:/Miniconda3/envs/assistive-blind/python.exe start_program.py
```

### 步骤 4: 如果仍然无法访问

尝试重启电脑，然后直接运行程序（不要先打开其他程序）。

## 📝 测试命令

### 快速测试摄像头是否可用：

```powershell
D:/Miniconda3/envs/assistive-blind/python.exe test_camera_advanced.py
```

如果这个可以打开摄像头画面，说明摄像头正常，只需要：
1. 关闭测试窗口（按 Q 键）
2. 运行主程序

## 🎯 完整运行流程

1. **确认隐私设置**（见步骤 1）
2. **关闭所有使用摄像头的程序**
3. **打开 PowerShell**，进入目录：
   ```powershell
   cd "d:\1sempolyu\CV\project\addmore\models\research\object_detection"
   ```
4. **运行程序**：
   ```powershell
   D:/Miniconda3/envs/assistive-blind/python.exe start_program.py
   ```
5. **等待摄像头窗口出现**
6. **使用按键**：
   - [b] = 场景识别
   - [r] = 文字识别
   - [t] = 退出

## 🆘 如果以上都不行

作为最后手段，可以：

1. 在 Windows 搜索栏搜索 "设备管理器"
2. 展开 "相机" 或 "图像设备"
3. 右键点击你的摄像头
4. 选择 "禁用设备"，然后再 "启用设备"
5. 重启电脑
6. 重新尝试运行程序

## ✅ 成功标志

程序成功运行时，你会看到：
```
✓ Tesseract OCR found
✓ Model already exists
✓ 摄像头已成功打开
```
然后会弹出摄像头窗口，显示实时检测画面。
