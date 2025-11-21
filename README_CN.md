# Blind Assistance System - Object Detection Project

基于深度学习的视障辅助系统，集成了物体检测、场景识别、OCR文字识别和语音播报功能。

## 📋 功能特性

- **物体检测**: 使用 TensorFlow Object Detection API 识别环境中的物体
- **场景识别**: 基于 ResNet18-Places365 的场景分类
- **OCR文字识别**: 使用 Tesseract 进行文字提取
- **语音播报**: 支持 gTTS 和 pyttsx3 两种语音合成方式
- **Web界面**: 提供 Flask 后端 API 接口

## 🛠️ 技术栈

- **深度学习框架**: TensorFlow 2.10, PyTorch 2.0
- **计算机视觉**: OpenCV, PIL
- **OCR引擎**: Tesseract OCR
- **Web框架**: Flask + Flask-CORS
- **语音合成**: gTTS, pyttsx3

## 📦 环境要求

- Python 3.9.x (推荐使用 Conda 环境)
- Windows 10/11
- (可选) NVIDIA GPU + CUDA 11.0+ 用于加速

## 🚀 安装步骤

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/blind-assistance-system.git
cd blind-assistance-system
```

### 2. 创建 Conda 环境

```bash
# 使用提供的 environment.yml 文件
conda env create -f environment.yml

# 或手动创建环境
conda create -n assistive-blind python=3.9
conda activate assistive-blind
```

### 3. 安装依赖

```bash
# 安装 Python 包
pip install -r requirements.txt

# 安装后端依赖
pip install -r backend/requirements.txt
```

### 4. 安装 Tesseract OCR

下载并安装 [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)

Windows 用户可以从 [这里](https://github.com/UB-Mannheim/tesseract/wiki) 下载安装包。

### 5. 下载预训练模型

```bash
# 场景识别模型 (如果需要)
# ResNet18-Places365 模型会自动下载

# 物体检测模型
# 下载 ssd_mobilenet_v2_coco 模型并解压到项目根目录
```

## 💻 使用方法

### 启动后端服务

```bash
# 激活 conda 环境
conda activate assistive-blind

# 启动 Flask 后端
python backend/app_full.py
```

服务将在 `http://localhost:5000` 启动

### 使用摄像头检测

```bash
python object_detection_webcam.py
```

### 语音辅助模式

```bash
python webcam_blind_voice.py
```

## 📁 项目结构

```
.
├── backend/                    # Flask 后端
│   ├── app_full.py            # 主应用
│   ├── requirements.txt       # 后端依赖
│   └── models/                # 模型模块
│       ├── object_detector.py
│       ├── scene_recognizer.py
│       └── ocr_detector.py
├── anchor_generators/         # 锚点生成器
├── box_coders/               # 边界框编码器
├── builders/                 # 模型构建器
├── configs/                  # TensorFlow 配置
├── core/                     # 核心功能
├── utils/                    # 工具函数
├── test_images/              # 测试图片
├── requirements.txt          # 主依赖文件
├── environment.yml           # Conda 环境配置
└── README.md                 # 项目说明
```

## 🔧 配置说明

### Tesseract 路径配置

如果 Tesseract 未在系统 PATH 中，需要在代码中指定：

```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

### 模型路径

确保模型文件在正确的位置：
- Object Detection: `ssd_mobilenet_v2_coco_2018_03_29/`
- Scene Recognition: 自动下载到缓存目录

## 📝 API 接口

### POST /detect
物体检测接口
```json
{
  "image": "base64_encoded_image"
}
```

### POST /scene
场景识别接口
```json
{
  "image": "base64_encoded_image"
}
```

### POST /ocr
文字识别接口
```json
{
  "image": "base64_encoded_image"
}
```

## 🐛 故障排除

详细的故障排除指南请参考：
- [相机问题](CAMERA_TROUBLESHOOTING.md)
- [TTS 问题](TTS_TROUBLESHOOT.md)
- [测试指南](TEST_GUIDE.md)

## 📄 许可证

本项目基于 Apache License 2.0 开源

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系方式

如有问题，请通过 GitHub Issues 联系。

---

**注意**: 本项目仅供学习和研究使用。
