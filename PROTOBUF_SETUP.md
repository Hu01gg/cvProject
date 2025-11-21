# Protobuf 编译指南

## Protocol Buffers 说明

本项目使用 TensorFlow Object Detection API，需要编译 `.proto` 文件为 Python 代码。

## 已包含的文件

`protos/` 目录下已包含：
- `.proto` 文件（协议定义）
- `*_pb2.py` 文件（已编译的 Python 代码）

## 依赖版本

```
protobuf==3.20.3
```

此版本与 TensorFlow 2.10-2.11 兼容。

## 如果需要重新编译

### 1. 安装 protoc 编译器

下载地址: https://github.com/protocolbuffers/protobuf/releases

Windows 用户:
```powershell
# 下载 protoc-3.20.x-win64.zip
# 解压到 C:\protoc
# 添加到系统 PATH: C:\protoc\bin
```

### 2. 编译 proto 文件

```powershell
# 进入项目根目录的上一级
cd d:\1sempolyu\CV\project\addmore\models\research

# 编译所有 proto 文件
protoc object_detection/protos/*.proto --python_out=.
```

### 3. 验证编译

```powershell
# 检查是否生成了 *_pb2.py 文件
ls object_detection/protos/*_pb2.py
```

## 常见问题

### 问题 1: protobuf 版本不兼容

**症状**: `TypeError: Descriptors cannot not be created directly`

**解决**:
```powershell
pip install protobuf==3.20.3
```

### 问题 2: proto 文件找不到

**确保**: 在 `models/research/` 目录下运行编译命令

### 问题 3: 编译后导入错误

**解决**: 确保 `object_detection` 目录在 Python 路径中
```python
import sys
sys.path.append('path/to/models/research')
```

## 注意事项

- **已编译文件已包含**: 通常不需要重新编译
- **版本匹配**: protobuf 库版本要与编译时的 protoc 版本兼容
- **不要上传编译器**: protoc 二进制文件不应上传到 Git
