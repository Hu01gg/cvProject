# 🎯 程序运行总结

## ✅ 已完成的配置

1. **Python 环境**: assistive-blind (Python 3.9.24)
2. **已安装依赖**: TensorFlow 2.11.0, OpenCV, PyTorch, NumPy 等
3. **Tesseract OCR**: 已检测到并配置
4. **模型文件**: SSD MobileNet V2 已存在

## ⚠️ 遇到的问题

当前遇到 **Protocol Buffers 版本兼容性问题**：
- 项目中的 `.proto` 文件是用新版本 protoc 编译的
- 与当前 TensorFlow 2.11 + protobuf 3.19.6 不兼容

## 🔧 解决方案

### 方案 1: 重新编译 Proto 文件（推荐）

需要安装 Protocol Buffer 编译器并重新编译：

```powershell
# 1. 安装 protoc 编译器
# 下载: https://github.com/protocolbuffers/protobuf/releases
# 下载 protoc-3.19.6-win64.zip

# 2. 解压并添加到 PATH

# 3. 重新编译 proto 文件
cd d:\1sempolyu\CV\project\addmore\models\research

# 编译所有 proto 文件
protoc object_detection/protos/*.proto --python_out=.
```

### 方案 2: 使用预编译的 TensorFlow Object Detection API（推荐）

```powershell
D:/Miniconda3/envs/assistive-blind/python.exe -m pip install tensorflow-object-detection-api
```

或者

```powershell
# 克隆官方仓库的兼容版本
git clone https://github.com/tensorflow/models.git
cd models/research
# 复制已编译好的文件到你的项目
```

### 方案 3: 升级到 TensorFlow 2.x 新版本

```powershell
D:/Miniconda3/envs/assistive-blind/python.exe -m pip install --upgrade tensorflow
D:/Miniconda3/envs/assistive-blind/python.exe -m pip install --upgrade protobuf
```

### 方案 4: 使用我创建的简化启动脚本

我已经创建了以下文件来帮助你运行：

1. **start_program.py** - Python 启动脚本（自动设置路径）
2. **run_webcam.bat** - 批处理启动脚本
3. **run_webcam.ps1** - PowerShell 启动脚本

## 📝 快速运行步骤（临时解决方案）

### 步骤 1: 安装 protoc 并重新编译

```powershell
# 进入 research 目录
cd d:\1sempolyu\CV\project\addmore\models\research

# 下载并安装 protoc (如果还没有)
# 然后运行:
protoc object_detection/protos/*.proto --python_out=.

# 返回到 object_detection 目录
cd object_detection
```

### 步骤 2: 运行程序

```powershell
D:/Miniconda3/envs/assistive-blind/python.exe start_program.py
```

## 🎮 程序使用说明

程序启动后，会打开摄像头窗口：

### 按键功能

| 按键 | 功能 | 说明 |
|------|------|------|
| **b** | 场景识别 | 使用 Places365 模型识别当前场景类型（需要先下载模型） |
| **r** | 文字识别 | 使用 Tesseract OCR 识别画面中的文字并语音播报 |
| **a** | 切换可视化 | 在不同的可视化模式之间切换 |
| **t** | 退出程序 | 关闭摄像头并退出 |

### 自动功能（实时运行）

- **物体检测**: 实时检测人、车辆、瓶子等 90 种物体
- **距离警告**: 当检测到车辆、人或瓶子接近时，会：
  - 在屏幕上显示警告
  - 语音播报警告信息
  - 显示大致距离

## 📋 还需要下载的文件

### Places365 场景识别模型（按 'b' 键需要）

```powershell
# 下载模型
Invoke-WebRequest -Uri "http://places2.csail.mit.edu/models_places365/resnet18_places365.pth.tar" -OutFile "resnet18_places365.pth.tar"

# 下载类别文件
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/csailvision/places365/master/categories_places365.txt" -OutFile "categories_places365.txt"
```

## 🛠️ 完整安装 Protocol Buffer 编译器

### 下载 protoc

1. 访问: https://github.com/protocolbuffers/protobuf/releases/tag/v3.19.6
2. 下载: `protoc-3.19.6-win64.zip`
3. 解压到: `C:\protoc` (或其他位置)
4. 添加到 PATH: `C:\protoc\bin`

### 编译 proto 文件

```powershell
cd d:\1sempolyu\CV\project\addmore\models\research

# Windows PowerShell
Get-ChildItem object_detection\protos\*.proto | ForEach-Object {
    protoc $_.FullName --python_out=.
}

# 或使用简单命令
protoc object_detection/protos/*.proto --python_out=.
```

## 📞 需要的文件和路径

### 确认以下文件存在：

```
d:\1sempolyu\CV\project\addmore\models\research\object_detection\
├── webcam_blind_voice.py          # 主程序
├── start_program.py               # 启动脚本
├── ssd_mobilenet_v2_coco_2018_03_29/  # 物体检测模型
│   └── frozen_inference_graph.pb
├── data/
│   └── mscoco_label_map.pbtxt
├── utils/
│   ├── label_map_util.py
│   └── visualization_utils.py
└── protos/                        # Proto 文件（需要重新编译）
    └── *.proto 和 *_pb2.py
```

## 💡 建议

最简单的解决方案是：

1. **下载并安装 protoc 3.19.6**
2. **重新编译所有 proto 文件**
3. **运行 start_program.py**

如果你需要我帮助执行某个特定步骤，请告诉我！
