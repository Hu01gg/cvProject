// utils/tts.js
// TTS 语音管理器 - 使用后端生成语音（无需插件授权）

class TTSManager {
  constructor() {
    this.enabled = false;
    this.audioContext = null;
  }

  // 设置TTS开关状态
  setEnabled(enabled) {
    this.enabled = enabled;
    console.log('🔊 TTS管理器状态:', enabled ? '已启用' : '已禁用');
  }

  // 语音播报入口
  speak(text, speedOrCallback, onComplete) {
    // 兼容旧调用方式和新调用方式
    let speed = 1.5;
    let callback = null;
    
    if (typeof speedOrCallback === 'number') {
      speed = speedOrCallback;
      callback = onComplete;
    } else if (typeof speedOrCallback === 'function') {
      callback = speedOrCallback;
    }

    if (!this.enabled || !text) {
      if (callback) callback();
      return;
    }

    console.log('🔊 TTS播报:', text, '语速:', speed);
    
    // 限制文本长度（避免过长）
    const maxLen = 100;
    const speakText = text.length > maxLen ? text.substring(0, maxLen) : text;
    
    // 使用后端TTS服务
    this.speakWithBackend(speakText, speed, callback);
  }

  // 使用后端TTS服务
  speakWithBackend(text, speed, onComplete) {
    const that = this;
    
    // 停止当前播放
    if (this.audioContext) {
      try {
        this.audioContext.stop();
        this.audioContext.destroy();
      } catch (e) {
        console.warn('停止音频失败:', e);
      }
      this.audioContext = null;
    }

    console.log('🔊 [TTS] 开始请求后端TTS:', text, '目标语速:', speed);

    // 调用后端TTS API (使用Promise方式)
    // 注意：后端生成正常速度的音频，速度调整在播放时进行
    wx.request({
      url: require('../config/api.js').API_BASE_URL + '/api/tts',
      method: 'POST',
      header: {
        'Content-Type': 'application/json'
      },
      data: { 
        text: text,
        speed: 1.0  // 后端始终生成正常速度，前端调整播放速度
      },
      responseType: 'arraybuffer',
      timeout: 10000,
      success: (res) => {
        console.log('🔊 [TTS] 后端响应:', res.statusCode, '数据大小:', res.data.byteLength);
        
        if (res.statusCode === 200 && res.data && res.data.byteLength > 0) {
          // 将音频数据保存为临时文件
          const fs = wx.getFileSystemManager();
          const tempFilePath = `${wx.env.USER_DATA_PATH}/tts_${Date.now()}.mp3`;
          
          console.log('🔊 [TTS] 保存音频到:', tempFilePath);
          
          fs.writeFile({
            filePath: tempFilePath,
            data: res.data,
            encoding: 'binary',
            success: () => {
              console.log('✅ [TTS] 音频文件保存成功');
              that.playAudio(tempFilePath, speed, onComplete);  // 传递速度参数
            },
            fail: (err) => {
              console.error('❌ [TTS] 音频保存失败:', err);
              that.showTextToast(text);
              if (onComplete) onComplete();
            }
          });
        } else {
          console.error('❌ [TTS] 后端返回数据无效');
          that.showTextToast(text);
          if (onComplete) onComplete();
        }
      },
      fail: (err) => {
        console.error('❌ [TTS] 后端请求失败:', err);
        that.showTextToast(text);
        if (onComplete) onComplete();
      }
    });
  }

  // 播放音频文件
  playAudio(filePath, speed, onComplete) {
    console.log('🔊 [TTS] 准备播放音频:', filePath, '播放速度:', speed);
    
    try {
      this.audioContext = wx.createInnerAudioContext();
      this.audioContext.src = filePath;
      this.audioContext.autoplay = true;
      this.audioContext.volume = 1.0; // 最大音量
      this.audioContext.playbackRate = speed || 1.0; // 设置播放速度

      this.audioContext.onPlay(() => {
        console.log('✅ [TTS] 音频开始播放');
      });

      this.audioContext.onEnded(() => {
        console.log('✅ [TTS] 音频播放完成');
        if (this.audioContext) {
          this.audioContext.destroy();
          this.audioContext = null;
        }
        // 调用完成回调
        if (onComplete) onComplete();
      });

      this.audioContext.onError((err) => {
        console.error('❌ [TTS] 音频播放失败:', err);
        console.error('错误详情:', JSON.stringify(err));
        if (this.audioContext) {
          this.audioContext.destroy();
          this.audioContext = null;
        }
        // 降级到文字提示
        wx.showToast({
          title: '语音播放失败',
          icon: 'none',
          duration: 2000
        });
        // 调用完成回调
        if (onComplete) onComplete();
      });
      
      // 手动调用play（某些情况下autoplay可能不生效）
      this.audioContext.play();
      
    } catch (e) {
      console.error('❌ [TTS] 创建音频上下文失败:', e);
      if (onComplete) onComplete();
    }
  }

  // 显示文字提示（降级方案）
  showTextToast(text) {
    const maxLen = 20;
    const displayText = text.length > maxLen ? text.substring(0, maxLen) + '...' : text;
    
    wx.showToast({
      title: displayText,
      icon: 'none',
      duration: 2000
    });
  }

  // 停止当前播放
  stop() {
    if (this.audioContext) {
      try {
        this.audioContext.stop();
        this.audioContext.destroy();
        console.log('🛑 已停止当前语音播放');
      } catch (e) {
        console.warn('停止音频失败:', e);
      }
      this.audioContext = null;
    }
  }
}

// 导出单例
const ttsManager = new TTSManager();
module.exports = ttsManager;
