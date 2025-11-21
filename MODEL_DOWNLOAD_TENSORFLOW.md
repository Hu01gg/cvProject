# TensorFlow Object Detection 模型下载指南

## 📋 关于 frozen_inference_graph.pb

`frozen_inference_graph.pb` 是 TensorFlow 的**冻结推理图**，包含了预训练的物体检测模型的所有权重和网络结构。

你的项目使用：**SSD MobileNet V2 COCO** 模型

## 🔗 正确的下载地址

### 官方下载链接

```
http://download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
```

**文件大小**: 约 67 MB

### 备用下载链接

如果官方链接较慢，可以尝试以下备用方案：

#### 方法 1: 使用其他 TensorFlow 模型

其他可用的轻量级模型（更快下载）：

| 模型名称 | 大小 | 速度 | mAP | 下载链接 |
|---------|------|------|-----|---------|
| ssd_mobilenet_v1_coco | ~27MB | 30ms | 21 | [下载](http://download.tensorflow.org/models/object_detection/ssd_mobilenet_v1_coco_2018_01_28.tar.gz) |
| ssd_mobilenet_v2_coco | ~67MB | 31ms | 22 | [下载](http://download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz) |
| ssd_inception_v2_coco | ~98MB | 42ms | 24 | [下载](http://download.tensorflow.org/models/object_detection/ssd_inception_v2_coco_2018_01_28.tar.gz) |

#### 方法 2: 从 GitHub 查看所有可用模型

访问 TensorFlow Model Zoo：
```
https://github.com/tensorflow/models/blob/master/research/object_detection/g3doc/tf1_detection_zoo.md
```

## 📥 下载方式

### 自动下载（推荐）

运行你的程序时，代码会自动检测并下载模型：

```powershell
conda activate assistive-blind
python webcam_blind_voice.py
```

程序会显示下载进度，请耐心等待。

### 手动下载

#### 方法 1: 使用 PowerShell

```powershell
# 进入项目目录
cd "d:\1sempolyu\CV\project\addmore\models\research\object_detection"

# 下载模型
Invoke-WebRequest -Uri "http://download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz" -OutFile "ssd_mobilenet_v2_coco_2018_03_29.tar.gz"

# 解压（需要先安装 7-Zip 或使用 Python）
# 使用 Python 解压
python -c "import tarfile; tarfile.open('ssd_mobilenet_v2_coco_2018_03_29.tar.gz').extractall()"
```

#### 方法 2: 使用浏览器下载

1. 在浏览器中打开链接：
   ```
   http://download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
   ```

2. 下载完成后，将文件放到项目目录：
   ```
   d:\1sempolyu\CV\project\addmore\models\research\object_detection\
   ```

3. 解压 tar.gz 文件（使用 7-Zip、WinRAR 或其他解压工具）

4. 确保解压后的文件夹结构如下：
   ```
   ssd_mobilenet_v2_coco_2018_03_29/
   ├── frozen_inference_graph.pb  ← 这是主要文件
   ├── model.ckpt.data-00000-of-00001
   ├── model.ckpt.index
   ├── model.ckpt.meta
   ├── pipeline.config
   └── checkpoint
   ```

#### 方法 3: 使用 Python 脚本下载

创建一个 `download_model.py` 文件：

```python
import urllib.request
import tarfile
import os

MODEL_NAME = 'ssd_mobilenet_v2_coco_2018_03_29'
MODEL_FILE = MODEL_NAME + '.tar.gz'
DOWNLOAD_BASE = 'http://download.tensorflow.org/models/object_detection/'

if not os.path.exists(MODEL_NAME + '/frozen_inference_graph.pb'):
    print(f'Downloading {MODEL_NAME}...')
    urllib.request.urlretrieve(DOWNLOAD_BASE + MODEL_FILE, MODEL_FILE)
    print('Extracting...')
    tar_file = tarfile.open(MODEL_FILE)
    tar_file.extractall()
    tar_file.close()
    print('Done!')
else:
    print('Model already exists!')
```

运行：
```powershell
python download_model.py
```

## 📂 文件说明

解压后你会得到以下文件：

| 文件 | 说明 |
|------|------|
| **frozen_inference_graph.pb** | 冻结的推理图（必需）- 包含模型结构和权重 |
| model.ckpt.* | 检查点文件 - 用于继续训练 |
| pipeline.config | 配置文件 - 训练时使用的配置 |
| checkpoint | 检查点元数据 |
| saved_model/ | TensorFlow SavedModel 格式（如果有） |

**你的程序只需要**: `frozen_inference_graph.pb`

## ✅ 验证安装

确认模型下载成功：

```powershell
# 检查文件是否存在
Test-Path "ssd_mobilenet_v2_coco_2018_03_29\frozen_inference_graph.pb"
```

应该返回 `True`

或者使用 Python：

```python
import os
model_path = 'ssd_mobilenet_v2_coco_2018_03_29/frozen_inference_graph.pb'
if os.path.exists(model_path):
    print(f"✓ Model found! Size: {os.path.getsize(model_path) / 1024 / 1024:.2f} MB")
else:
    print("✗ Model not found!")
```

## 🔧 常见问题

### 问题 1: 下载速度很慢

**原因**: TensorFlow 服务器在国外

**解决方案**:
- 使用科学上网工具
- 尝试在网络较好的时段下载
- 使用手动下载方法（浏览器支持断点续传）

### 问题 2: 下载失败或中断

**解决方案**:
```powershell
# 使用支持断点续传的下载工具
# 例如：wget (需要先安装)
wget -c http://download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
```

### 问题 3: 解压失败

**原因**: tar.gz 文件损坏或不完整

**解决方案**:
- 重新下载文件
- 验证文件大小（应约为 67MB）
- 使用不同的解压工具

### 问题 4: 程序找不到模型

**检查**:
1. 确认文件夹名称正确：`ssd_mobilenet_v2_coco_2018_03_29`
2. 确认文件位置在项目根目录
3. 确认 `frozen_inference_graph.pb` 在文件夹内

## 🚀 其他推荐模型

根据你的需求，可以选择不同的模型：

### 速度优先（适合实时检测）
```python
MODEL_NAME = 'ssd_mobilenet_v1_coco_2018_01_28'  # 最快
```

### 精度优先（更准确的检测）
```python
MODEL_NAME = 'faster_rcnn_inception_v2_coco_2018_01_28'  # 更慢但更准
```

### 平衡选择（当前使用）
```python
MODEL_NAME = 'ssd_mobilenet_v2_coco_2018_03_29'  # 速度和精度平衡
```

## 📚 参考资源

- **TensorFlow Model Zoo**: https://github.com/tensorflow/models/blob/master/research/object_detection/g3doc/tf1_detection_zoo.md
- **模型性能对比**: https://github.com/tensorflow/models/blob/master/research/object_detection/g3doc/tf1_detection_zoo.md#coco-trained-models
- **TensorFlow Object Detection API**: https://github.com/tensorflow/models/tree/master/research/object_detection

## 💡 小贴士

1. **网络连接**: 确保网络稳定，下载大约需要 2-5 分钟
2. **磁盘空间**: 确保有至少 200MB 的可用空间（解压后）
3. **首次运行**: 第一次运行程序时会自动下载，请耐心等待
4. **离线使用**: 下载后可以离线运行，无需重复下载
