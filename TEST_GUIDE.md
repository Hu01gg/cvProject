# 盲人辅助系统 - 测试指南

## 问题修复清单

### ✅ 已修复的问题：

1. **物体识别问题**
   - ✅ 添加详细调试日志
   - ✅ 打印API调用和返回结果
   - ✅ 显示物体数量和详情

2. **语音播报问题**
   - ✅ 优化TTS初始化流程
   - ✅ 添加500ms延迟确保TTS准备好
   - ✅ 详细的日志跟踪TTS调用

3. **拍照声音问题**
   - ⚠️ **微信限制无法关闭拍照声音**
   - ✅ 添加UI提示建议使用视频流模式
   - ✅ 视频流模式可减少拍照频率

---

## 测试步骤

### 1. 确保后端运行

```powershell
# 检查Flask是否运行
Invoke-RestMethod -Uri "http://192.168.1.243:5000/api/health"

# 应该返回：
# status: ok
# services: {object_detection=True; scene_recognition=True; ocr=True}
```

### 2. 测试TTS后端

```powershell
# 测试TTS API
$body = @{text="测试语音"} | ConvertTo-Json
Invoke-WebRequest -Uri "http://192.168.1.243:5000/api/tts" `
  -Method POST `
  -ContentType "application/json; charset=utf-8" `
  -Body $body `
  -OutFile "test.mp3"

# 播放音频验证
Start-Process "test.mp3"
```

### 3. 小程序测试

#### 开发者工具测试：
1. 打开微信开发者工具
2. 编译小程序
3. 打开调试器控制台（Console）
4. 按以下顺序测试：

**a) 检查后端连接**
```
控制台应显示：
✅ 服务器连接成功
🚀 系统启动，当前模式: text
🔊 TTS状态: 已关闭
```

**b) 开启语音播报**
```
1. 点击"🔇 开启语音"按钮
2. 控制台应显示：
   🔊 TTS状态切换: false -> true
   🔊 发送测试语音: 语音播报已开启
   🔊 TTS播报: 语音播报已开启
   ✅ TTS音频文件已保存
   ✅ 语音播放中
```

**c) 测试物体检测**
```
1. 点击"切换模式"按钮 → 切换到"🎯 物体检测模式"
2. 准备一张有物体的图片
3. 点击"拍照识别"
4. 控制台应显示：
   📸 开始识别，当前模式: object
   📷 拍照成功
   🔍 使用模式: object
   🎯 调用物体检测API...
   🎯 物体检测返回: {success: true, data: {...}}
   🎯 检测到物体数量: X
   🎯 物体详情: [{name: "xxx", confidence: 0.XX}, ...]
   🎯 高置信度物体数量: Y
   🔊 准备TTS播报，TTS状态: true
   🔊 播报物体: xxx、yyy
   🔊 TTS播报: 检测到xxx、yyy
```

**d) 测试视频流模式（减少拍照声）**
```
1. 点击"开启视频流"按钮
2. 调整滑块设置识别间隔（建议1-2秒）
3. 系统会自动每隔X秒识别一次
4. 减少手动拍照次数 = 减少拍照声音
```

#### 真机测试：
1. 确保手机和电脑在**同一WiFi网络**
2. 检查Flask运行在 `http://192.168.1.243:5000`
3. 点击开发者工具"预览"按钮
4. 用微信扫码打开小程序
5. 重复上述测试步骤

---

## 调试技巧

### 如果没有物体识别结果：
1. 打开控制台查看是否有以下日志：
   - `🎯 调用物体检测API...`
   - `🎯 物体检测返回:`
2. 检查返回的`result.success`是否为`true`
3. 检查`objects`数组是否有数据
4. 检查是否所有物体都被过滤掉了（confidence < 0.3）

### 如果没有语音播报：
1. 确认已点击"开启语音"按钮
2. 查看控制台是否有：
   - `🔊 TTS状态切换: false -> true`
   - `🔊 准备TTS播报，TTS状态: true`
   - `🔊 TTS播报: xxx`
3. 检查是否有TTS错误：
   - `❌ 后端TTS请求失败`
   - `❌ TTS音频保存失败`
4. 测试后端TTS API（见上方测试命令）

### 如果拍照声音太吵：
**解决方案：使用视频流模式**
1. 点击"开启视频流"
2. 设置较长的识别间隔（2-3秒）
3. 系统自动定时识别，减少手动拍照
4. 虽然仍有拍照声，但频率大幅降低

---

## 已知限制

### 微信API限制：
1. ❌ **拍照声音无法关闭** - 这是微信小程序的强制安全特性
2. ❌ **无法获取真正的视频流帧** - 只能通过定时拍照模拟
3. ⚠️ **开发者工具可能无法播放音频** - 需要真机测试TTS

### 推荐使用方式：
- **开发调试**：使用开发者工具 + 控制台日志
- **功能测试**：使用真机扫码预览
- **减少声音干扰**：使用视频流模式，设置2-3秒间隔

---

## 快速命令

```powershell
# 检查后端状态
Invoke-RestMethod http://192.168.1.243:5000/api/health

# 测试TTS
$b=@{text="测试"}|ConvertTo-Json;Invoke-WebRequest -Uri http://192.168.1.243:5000/api/tts -Method POST -ContentType "application/json" -Body $b -OutFile t.mp3;Start-Process t.mp3

# 重启Flask (如果需要)
Get-Process python -EA SilentlyContinue|Stop-Process -Force
cd d:\1sempolyu\CV\project\addmore\models\research\object_detection\backend
Start-Process cmd -ArgumentList "/k","D:\Miniconda3\envs\assistive-blind\python.exe app_full.py"
```

---

## 期望结果

✅ **正常工作时应该看到：**
- 后端连接：已连接
- 模式切换：正确显示当前模式
- 物体检测：返回物体列表
- 语音播报：听到TTS语音（真机）或看到播放日志
- 拍照声音：存在但可通过视频流模式减少频率

⚠️ **如果遇到问题：**
1. 检查控制台完整日志
2. 截图错误信息
3. 提供给开发者分析
