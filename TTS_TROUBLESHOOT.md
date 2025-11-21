# 🔊 语音播报故障排查指南

## ✅ 已修复的问题

1. **后端TTS API** - ✅ 已验证正常工作（16KB音频生成成功）
2. **前端TTS调用** - ✅ 修复了 async/await 包装问题，改用回调方式
3. **音频播放逻辑** - ✅ 增加详细日志和错误处理
4. **测试按钮** - ✅ 添加"测试语音"按钮方便调试

---

## 🔍 诊断步骤

### 第1步：确认后端TTS正常

在PowerShell中运行：
```powershell
# 测试后端TTS
$body = @{text="测试语音"} | ConvertTo-Json
Invoke-WebRequest -Uri "http://192.168.1.243:5000/api/tts" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body `
  -OutFile "test.mp3"

# 播放音频
Start-Process "test.mp3"
```

✅ **期望结果**：生成 test.mp3 文件（约15-20KB），能听到中文语音

---

### 第2步：检查小程序控制台日志

**打开小程序 → 开启语音 → 点击"测试语音"按钮**

#### 正常日志应该包含：

```
🔊 TTS状态切换: false -> true
🔊 发送测试语音: 语音播报已开启
🔊 TTS播报: 语音播报已开启
🔊 [TTS] 开始请求后端TTS: 语音播报已开启
🔊 [TTS] 后端响应: 200 数据大小: XXXXX
🔊 [TTS] 保存音频到: wxfile://...
✅ [TTS] 音频文件保存成功
🔊 [TTS] 准备播放音频: wxfile://...
✅ [TTS] 音频开始播放
✅ [TTS] 音频播放完成
```

#### 如果看到错误日志：

**情况A：后端请求失败**
```
❌ [TTS] 后端请求失败: {errMsg: "request:fail..."}
```
解决方案：
- 检查后端是否运行（PowerShell: `Invoke-RestMethod http://192.168.1.243:5000/api/health`）
- 检查网络连接（真机需要同一WiFi）
- 检查config/api.js中的baseURL配置

**情况B：音频保存失败**
```
❌ [TTS] 音频保存失败: {errMsg: "..."}
```
解决方案：
- 检查wx.env.USER_DATA_PATH权限
- 检查responseType是否为'arraybuffer'

**情况C：音频播放失败**
```
❌ [TTS] 音频播放失败: {errCode: 10004, ...}
```
解决方案：
- 检查音频文件格式（必须是MP3）
- 检查音频文件路径是否正确
- 尝试在真机测试（开发工具可能不支持）

---

### 第3步：物体检测TTS测试

1. **确保已开启语音** - 点击"🔇 开启语音"按钮
2. **切换到物体检测模式** - 点击"切换模式"按钮
3. **拍照识别** - 对准有物体的画面，点击"拍照识别"

**控制台应该显示：**
```
🎯 调用物体检测API...
🎯 物体检测返回: {success: true, data: {...}}
🎯 检测到物体数量: 3
🎯 高置信度物体数量: 2
🔊 准备TTS播报，TTS状态: true
🔊 播报物体: person、chair
🔊 TTS播报: 检测到person、chair
🔊 [TTS] 开始请求后端TTS: 检测到person、chair
✅ [TTS] 音频开始播放
```

**如果没有TTS日志：**
- 检查是否显示 `⚠️ TTS未开启，跳过播报`
- 如果是，说明TTS开关没有打开
- 点击"开启语音"按钮

---

## 🎯 快速解决方案

### 方案1：使用测试按钮（最简单）

1. 打开小程序
2. 点击"🔇 开启语音"
3. 点击"测试语音"按钮（绿色）
4. 查看控制台日志
5. 真机上应该能听到："这是语音测试，如果你能听到这段话..."

### 方案2：检查TTS状态

在控制台手动执行：
```javascript
// 检查TTS管理器状态
console.log('TTS enabled:', ttsManager.enabled);

// 手动触发TTS
ttsManager.speak('手动测试语音');
```

### 方案3：真机测试（推荐）

**开发者工具可能无法播放音频！**

真机测试步骤：
1. 确保手机和电脑在同一WiFi
2. 确保Flask运行在 `http://192.168.1.243:5000`
3. 微信开发者工具点击"预览"
4. 手机扫码打开小程序
5. 开启语音 → 点击"测试语音"
6. **应该能听到声音**

---

## 📱 真机调试技巧

### 开启真机调试日志：

1. 手机连接USB
2. 开发者工具 → 真机调试
3. 扫码授权
4. 控制台会显示真机日志

### 常见真机问题：

**问题1：后端连接失败**
```
解决：
- 检查电脑IP是否变化
- PowerShell运行: ipconfig | Select-String "IPv4"
- 更新 config/api.js 中的 baseURL
```

**问题2：音频播放无声音**
```
解决：
- 检查手机音量
- 检查手机静音模式
- 检查微信权限（设置 → 应用 → 微信 → 权限）
```

**问题3：CORS跨域错误**
```
解决：
- 后端已配置CORS，不应该有此问题
- 如果出现，检查Flask是否运行
```

---

## 🔧 终极测试命令

```powershell
# 1. 测试后端TTS
Write-Host "`n=== 测试后端TTS ===" -ForegroundColor Cyan
$body = @{text="后端测试"} | ConvertTo-Json
Invoke-WebRequest -Uri "http://192.168.1.243:5000/api/tts" `
  -Method POST -ContentType "application/json" -Body $body `
  -OutFile "backend_test.mp3"
  
if (Test-Path "backend_test.mp3") {
    $size = (Get-Item "backend_test.mp3").Length
    Write-Host "✅ 后端TTS正常 ($size bytes)" -ForegroundColor Green
    Start-Process "backend_test.mp3"
    Start-Sleep -Seconds 2
    Remove-Item "backend_test.mp3" -Force
} else {
    Write-Host "❌ 后端TTS失败" -ForegroundColor Red
}

# 2. 检查Flask状态
Write-Host "`n=== 检查Flask状态 ===" -ForegroundColor Cyan
Invoke-RestMethod -Uri "http://192.168.1.243:5000/api/health" | Format-List

# 3. 检查电脑IP
Write-Host "`n=== 检查电脑IP ===" -ForegroundColor Cyan
ipconfig | Select-String "IPv4"
```

---

## ✅ 成功标志

**如果一切正常，你应该：**

1. ✅ PowerShell命令能生成并播放MP3
2. ✅ 点击"测试语音"按钮能听到声音（真机）
3. ✅ 控制台有完整的TTS日志
4. ✅ 物体检测后能自动播报
5. ✅ 文字识别后能朗读识别的文字

**如果只在真机上有声音：**
- 这是**正常的**！开发者工具可能不支持InnerAudioContext
- 所有TTS功能以真机为准

---

## 📞 还是没声音？

请提供以下信息：

1. **控制台完整日志**（截图）
2. **是在真机还是模拟器测试**
3. **后端测试命令的结果**
4. **点击"测试语音"后的完整日志**

问题很可能是：
- 🎧 **最常见**：开发者工具不支持音频播放，真机测试即可
- 📡 网络问题（真机WiFi和电脑不在同一网络）
- 🔇 手机静音或音量为0
- ⚙️ 微信权限未授予
