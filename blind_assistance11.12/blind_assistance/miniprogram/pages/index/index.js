// pages/index/index.js
const api = require('../../utils/api.js');
const ttsManager = require('../../utils/tts.js');

Page({
  data: {
    ttsOn: false,
    facing: 'back',
    currentMode: 'text',  // 默认使用OCR文字识别模式
    lastResult: '',
    serverStatus: '未连接',  // 服务器状态
    isStreamMode: false,  // 是否启用视频流模式
    streamInterval: 1000,  // 视频流识别间隔（毫秒）- 默认1秒一次
    lastUpdateTime: '',  // 最后更新时间
    speechSpeed: 1.5  // 语速倍率：1.0, 1.5, 2.0
  },

  streamTimer: null,  // 视频流定时器
  isProcessing: false,  // 是否正在处理识别
  frameListener: null,  // 视频帧监听器
  isSpeaking: false,  // 是否正在语音播报
  isResultSpeaking: false,  // 是否正在播报检测结果（只有这个会阻塞检测）
  lastFrameTime: 0,  // 上次处理帧的时间
  lastSpeakText: '',  // 上次播报内容（用于防抖）
  lastSpeakTime: 0,   // 上次播报时间（用于防抖）
  personVibrateTimer: null,  // 检测到人时的持续震动定时器
  stateResetTimer: null,  // 状态重置定时器（防止卡死）
  pendingSpeakText: null,  // 待播报的最新内容（播报完成后播报此内容）

  onLoad() {
    this.cameraCtx = wx.createCameraContext();
    this.checkServerConnection();  // 检查后端连接
    
    // 初始化TTS管理器
    ttsManager.setEnabled(this.data.ttsOn);
    
    // 显示当前模式
    console.log('🚀 系统启动，当前模式:', this.data.currentMode);
    console.log('🔊 TTS状态:', this.data.ttsOn ? '已开启' : '已关闭');
    console.log('📷 摄像头上下文:', this.cameraCtx);
    
    // 提示拍照声音无法关闭
    wx.showToast({
      title: '提示：建议用视频流模式',
      icon: 'none',
      duration: 2000
    });
  },

  onUnload() {
    // 页面卸载时停止视频流
    this.stopStream();
    // 停止帧监听
    if (this.frameListener) {
      this.frameListener.stop();
      this.frameListener = null;
    }
    // 停止持续震动
    this.stopPersonVibration();
  },

  // 检查后端服务器连接
  async checkServerConnection() {
    try {
      const result = await api.healthCheck();
      console.log('✅ 服务器连接成功', result);
      this.setData({ serverStatus: '已连接' });
      wx.showToast({ title: '后端已连接', icon: 'success', duration: 2000 });
    } catch (err) {
      console.error('❌ 服务器连接失败', err);
      this.setData({ serverStatus: '连接失败' });
      wx.showModal({
        title: '后端连接失败',
        content: '请确保 Flask 服务器正在运行\n(http://localhost:5000)',
        showCancel: false
      });
    }
  },

  // 拍照识别
  async onCapture() {
    const that = this;
    const mode = that.data.currentMode;
    
    // 震动反馈
    wx.vibrateShort({ type: 'light' });
    
    // 标记正在处理
    that.isProcessing = true;
    
    console.log('📸 开始识别，当前模式:', mode);
    
    // 视频流模式下不显示加载提示（避免闪烁）
    if (!that.data.isStreamMode) {
      wx.showLoading({ title: `${mode === 'text' ? '文字' : mode === 'object' ? '物体' : '场景'}识别中...` });
    }
    
    try {
      // 拍照
      console.log('📸 调用摄像头拍照...');
      const photoRes = await that.cameraCtx.takePhoto({ quality: 'high' });
      const filePath = photoRes.tempImagePath;
      console.log('✅ 拍照成功:', filePath);
      console.log('🔍 使用模式:', mode);
      
      let result;
      
      // 根据不同模式调用不同API
      switch (mode) {
        case 'text':
          // 文字识别不检测人，停止震动
          that.stopPersonVibration();
          
          // 文字识别 (OCR)
          result = await api.detectText(filePath);
          if (result.success) {
            const text = result.data.text || '未识别到文字';
            that.setData({ 
              lastResult: text,
              lastUpdateTime: that.formatTime(new Date())
            });
            console.log('✅ OCR识别成功:', text);
            
            // TTS语音播报（视频流模式下使用智能暂停）
            if (that.data.ttsOn) {
              if (text === '未识别到文字') {
                if (that.data.isStreamMode) {
                  // 视频流模式：简短提示，不暂停
                  ttsManager.speak('未识别到文字');
                } else {
                  ttsManager.speak('未识别到任何文字');
                }
              } else {
                if (that.data.isStreamMode) {
                  that.speakWithPause(text);
                } else {
                  ttsManager.speak(text);
                }
              }
            }
          } else {
            throw new Error(result.message || 'OCR识别失败');
          }
          break;
          
        case 'object':
          // 物体检测
          console.log('🎯 调用物体检测API...');
          result = await api.detectObjects(filePath);
          console.log('🎯 物体检测返回:', result);
          
          if (result.success) {
            const objects = result.data.objects || [];
            console.log('🎯 检测到物体数量:', objects.length);
            console.log('🎯 物体详情:', objects);
            
            if (objects.length > 0) {
              // 过滤掉置信度过低的物体（可选）
              const validObjects = objects.filter(obj => obj.confidence > 0.3);
              console.log('🎯 高置信度物体数量:', validObjects.length);
              
              if (validObjects.length > 0) {
                // 构建物体列表描述
                const objectList = validObjects.map(obj => {
                  // 确保名称是有效字符串
                  const name = obj.name || obj.class || '未知物体';
                  const conf = (obj.confidence * 100).toFixed(0);
                  return `${name}(${conf}%)`;
                }).join('、');
                
                const description = `检测到${validObjects.length}个物体：${objectList}`;
                that.setData({ 
                  lastResult: description,
                  lastUpdateTime: that.formatTime(new Date())
                });
                console.log('✅ 物体检测成功:', validObjects);
                
                // 生成人性化的语音描述
                let voiceDescription = '';
                
                // 检查是否有人
                const personObj = validObjects.find(obj => {
                  const name = (obj.name || obj.class || '').toLowerCase();
                  return name === 'person' || name === '人';
                });
                
                console.log('👤 [单拍模式] 检查人员检测:', personObj ? '✅ 发现人员' : '❌ 未发现人员');
                if (personObj) {
                  console.log('👤 人员信息:', JSON.stringify(personObj));
                }
                
                if (personObj) {
                  // 根据边界框大小判断距离
                  const box = personObj.box || personObj.bbox || [];
                  const boxArea = box.length === 4 ? (box[2] - box[0]) * (box[3] - box[1]) : 0;
                  
                  // 启动持续震动提醒
                  console.log('🚨 [单拍模式] 启动人员检测震动提醒');
                  that.startPersonVibration();
                  
                  // 所有情况都播报警告
                  voiceDescription = '警告 前方有人 请小心';
                } else {
                  // 没有人，停止震动
                  console.log('🛑 [单拍模式] 未检测到人，停止震动');
                  that.stopPersonVibration();
                  
                  // 没有人，描述物体
                  const objectNames = validObjects.map(o => o.name || o.class);
                  
                  // 检查是否有需要特别注意的物体
                  const dangerousObjects = ['汽车', 'car', '卡车', 'truck', '自行车', 'bicycle'];
                  const hasDanger = objectNames.some(name => 
                    dangerousObjects.some(d => name.toLowerCase().includes(d.toLowerCase()))
                  );
                  
                  if (hasDanger) {
                    voiceDescription = `注意！前方有${objectNames.slice(0, 2).join('、')}，请小心`;
                  } else if (validObjects.length === 1) {
                    voiceDescription = `前方有${objectNames[0]}`;
                  } else if (validObjects.length === 2) {
                    voiceDescription = `前方有${objectNames[0]}和${objectNames[1]}`;
                  } else {
                    voiceDescription = `检测到${validObjects.length}个物体，主要是${objectNames.slice(0, 2).join('、')}`;
                  }
                }
                
                // TTS语音播报（视频流模式下使用智能暂停）
                console.log('🔊 准备TTS播报，TTS状态:', that.data.ttsOn);
                if (that.data.ttsOn) {
                  console.log('🔊 播报内容:', voiceDescription);
                  
                  if (that.data.isStreamMode) {
                    // 视频流模式：使用智能暂停
                    that.speakWithPause(voiceDescription);
                  } else {
                    // 单次拍照模式：直接播报
                    ttsManager.speak(voiceDescription);
                  }
                } else {
                  console.log('⚠️ TTS未开启，跳过播报');
                }
              } else {
                that.setData({ lastResult: '未检测到明显物体' });
                // 没有检测到物体，停止震动
                that.stopPersonVibration();
                if (that.data.ttsOn && !that.data.isStreamMode) {
                  ttsManager.speak('未检测到明显物体');
                }
              }
            } else {
              that.setData({ lastResult: '未检测到物体' });
              // 没有检测到物体，停止震动
              that.stopPersonVibration();
              if (that.data.ttsOn && !that.data.isStreamMode) {
                ttsManager.speak('未检测到任何物体');
              }
            }
          } else {
            throw new Error(result.message || '物体检测失败');
          }
          break;
          
        case 'scene':
          // 场景识别不检测人，停止震动
          that.stopPersonVibration();
          
          // 场景识别
          result = await api.recognizeScene(filePath);
          console.log('🎬 场景识别返回结果:', result);
          
          if (result.success) {
            // 后端返回的数据结构：{ scenes: [], main_scene: '中文', main_scene_en: '英文', description: '描述' }
            const mainScene = result.data.main_scene || '未知场景';
            const mainSceneEn = result.data.main_scene_en || '';
            const scenes = result.data.scenes || [];
            const sceneDescription = result.data.description || `这是${mainScene}`;
            
            // 主场景的置信度
            const confidence = result.data.confidence || (scenes.length > 0 ? scenes[0].confidence : 0);
            
            // 显示详细信息
            const description = `场景：${mainScene}\n置信度：${(confidence * 100).toFixed(1)}%\n描述：${sceneDescription}`;
            that.setData({ 
              lastResult: description,
              lastUpdateTime: that.formatTime(new Date())
            });
            console.log('✅ 场景识别成功:', mainScene, '描述:', sceneDescription);
            
            // TTS语音播报：使用自然语言描述
            if (that.data.ttsOn) {
              if (that.data.isStreamMode) {
                that.speakWithPause(sceneDescription);
              } else {
                ttsManager.speak(sceneDescription);
              }
            }
          } else {
            throw new Error(result.message || '场景识别失败');
          }
          break;
      }
      
      // 视频流模式下不需要 hideLoading
      if (!that.data.isStreamMode) {
        wx.hideLoading();
      }
      
      // 清除处理标志
      that.isProcessing = false;
      
    } catch (err) {
      console.error('❌ 识别失败:', err);
      console.error('错误详情:', JSON.stringify(err));
      
      // 确保重置所有处理标志
      that.isProcessing = false;
      that.isResultSpeaking = false;
      that.isSpeaking = false;
      
      // 确保 hideLoading
      try {
        if (!that.data.isStreamMode) {
          wx.hideLoading();
        }
      } catch (e) {
        // 忽略 hideLoading 错误
      }
      
      // 视频流模式下不显示错误提示（避免频繁弹窗）
      if (!that.data.isStreamMode) {
        wx.showToast({ 
          title: err.message || '识别失败', 
          icon: 'none',
          duration: 2000
        });
        
        if (that.data.ttsOn) {
          ttsManager.speak('识别失败，请重试');
        }
      } else {
        console.warn('⚠️ 视频流模式识别失败，将在下次定时器触发时重试');
      }
    }
  },

  // 切换模式（循环切换）
  switchMode() {
    const that = this;
    
    // 震动反馈
    wx.vibrateShort({ type: 'medium' });
    
    const modes = ['text', 'object', 'scene'];
    const currentIndex = modes.indexOf(this.data.currentMode);
    const nextMode = modes[(currentIndex + 1) % modes.length];
    
    // 立即切换模式（同步，无延迟）
    this.data.currentMode = nextMode;
    this.setData({ currentMode: nextMode });
    
    // 如果切换到物体检测模式，自动设置为1秒间隔
    if (nextMode === 'object') {
      this.setData({ streamInterval: 1000 });
      console.log('🎯 物体检测模式，间隔设为1秒');
      
      // 如果视频流正在运行，重启以应用新间隔
      if (this.data.isStreamMode) {
        this.stopStream();
        setTimeout(() => {
          this.startStream();
        }, 100);
      }
    }
    
    // 模式切换语音提示
    const modeNames = {
      'text': '文字识别',
      'object': '物体检测', 
      'scene': '场景识别'
    };
    
    console.log(`🔄 切换到${modeNames[nextMode]}模式`);
    
    if (this.data.ttsOn) {
      // 模式切换播报，但不阻塞检测（短暂提示）
      ttsManager.speak(`已切换到${modeNames[nextMode]}模式`, that.data.speechSpeed);
    }
  },

  // 切换模式（兼容旧代码）
  onModeChange(e) {
    const that = this;
    const mode = e.currentTarget.dataset.mode;
    
    // 震动反馈
    wx.vibrateShort({ type: 'medium' });
    
    // 立即切换模式（同步，无延迟）
    this.data.currentMode = mode;
    this.setData({ currentMode: mode });
    
    // 模式切换语音提示
    const modeNames = {
      'text': '文字识别',
      'object': '物体检测', 
      'scene': '场景识别'
    };
    
    console.log(`🔄 切换到${modeNames[mode]}模式`);
    
    if (this.data.ttsOn) {
      // 模式切换播报，但不阻塞检测（短暂提示）
      ttsManager.speak(`已切换到${modeNames[mode]}模式`, that.data.speechSpeed);
    }
  },

  // 切换摄像头
  switchCamera() {
    // 震动反馈
    wx.vibrateShort({ type: 'light' });
    
    const newFacing = this.data.facing === 'back' ? 'front' : 'back';
    this.setData({ facing: newFacing });
    
    if (this.data.ttsOn) {
      const cameraName = newFacing === 'back' ? '后置' : '前置';
      ttsManager.speak(`已切换到${cameraName}摄像头`);
    }
  },

  // 切换摄像头（兼容旧代码）
  onSwitchCamera() {
    this.switchCamera();
  },

  // 启动/停止视频流模式
  toggleStreamMode() {
    // 震动反馈
    wx.vibrateShort({ type: 'medium' });
    
    if (this.data.isStreamMode) {
      this.stopStream();
    } else {
      this.startStream();
    }
  },

  // 启动/停止视频流模式（兼容旧代码）
  toggleStream() {
    this.toggleStreamMode();
  },

  // 启动视频流
  startStream() {
    console.log('🎥 启动实时视频流模式 - 使用CameraFrame（无拍照声音）');
    console.log('📊 当前识别模式:', this.data.currentMode);
    console.log('⏱️ 处理间隔:', this.data.streamInterval, 'ms');
    console.log('🔊 TTS状态:', this.data.ttsOn);
    
    this.setData({ isStreamMode: true });
    
    // 不播报启动提示
    
    // 重置状态标志
    this.isProcessing = false;
    this.isSpeaking = false;
    this.lastFrameTime = 0;
    
    // 使用CameraFrame监听实时视频帧
    this.startCameraFrameListener();
  },

  // 启动摄像头帧监听器（实时视频流）
  startCameraFrameListener() {
    const that = this;
    
    console.log('📹 启动CameraFrame监听器（实时视频流）');
    
    try {
      // 创建帧监听器
      const listener = this.cameraCtx.onCameraFrame((frame) => {
        const now = Date.now();
        
        // 控制处理频率
        if (now - that.lastFrameTime < that.data.streamInterval) {
          return;
        }
        
        // 只在API调用进行中时跳过（允许在播报时继续检测）
        if (that.isProcessing) {
          console.log('⏸️ 跳过识别（API处理中）');
          return;
        }
        
        that.lastFrameTime = now;
        console.log('🎞️ 收到视频帧:', frame.width, 'x', frame.height);
        
        // 处理视频帧
        that.processFrame(frame);
      });
      
      // 启动监听
      listener.start();
      this.frameListener = listener;
      
      console.log('✅ 视频帧监听器已启动');
    } catch (err) {
      console.error('❌ 启动帧监听器失败:', err);
      console.log('⚠️ 降级使用定时拍照模式');
      
      // 降级方案：使用定时拍照
      this.streamTimer = setInterval(() => {
        if (!that.isProcessing) {
          that.onCapture();
        } else {
          console.log('⏸️ 跳过拍照（正在处理中）');
        }
      }, this.data.streamInterval);
    }
  },
  
  // 处理视频帧数据
  async processFrame(frame) {
    const that = this;
    
    // 双重检查锁：防止并发处理
    if (that.isProcessing) {
      console.log('⏸️ 已有识别在进行，跳过本帧');
      return;
    }
    
    that.isProcessing = true;
    console.log('🔒 锁定处理状态');
    
    try {
      const { width, height, data } = frame;
      console.log('🖼️ 处理帧数据:', width, 'x', height, '数据大小:', data.byteLength);
      
      // 将ArrayBuffer转换为临时图片
      const tempFilePath = await that.frameToImage(frame);
      console.log('✅ 帧转图片成功:', tempFilePath);
      
      // 调用识别API
      await that.performRecognition(tempFilePath);
      
    } catch (err) {
      console.error('❌ 帧处理失败:', err);
    } finally {
      // 识别完成后重置isProcessing，允许下一帧处理
      // isSpeaking由语音播报的回调控制
      console.log('🔓 解锁处理状态');
      that.isProcessing = false;
    }
  },
  
  // 将视频帧转换为图片
  async frameToImage(frame) {
    return new Promise((resolve, reject) => {
      try {
        const { width, height, data } = frame;
        
        // 使用canvas转换
        const query = wx.createSelectorQuery();
        query.select('#tempCanvas')
          .fields({ node: true, size: true })
          .exec((res) => {
            if (!res || !res[0]) {
              // 如果canvas不可用，使用拍照作为后备
              console.warn('⚠️ Canvas不可用，使用拍照');
              this.cameraCtx.takePhoto({
                quality: 'high',
                success: (photoRes) => resolve(photoRes.tempImagePath),
                fail: reject
              });
              return;
            }
            
            const canvas = res[0].node;
            const ctx = canvas.getContext('2d');
            
            canvas.width = width;
            canvas.height = height;
            
            // 创建ImageData
            const imageData = ctx.createImageData(width, height);
            imageData.data.set(new Uint8Array(data));
            ctx.putImageData(imageData, 0, 0);
            
            // 导出为临时文件
            wx.canvasToTempFilePath({
              canvas: canvas,
              success: (res) => resolve(res.tempFilePath),
              fail: reject
            });
          });
      } catch (err) {
        reject(err);
      }
    });
  },
  
  // 执行识别（从现有onCapture提取）
  async performRecognition(filePath) {
    const that = this;
    const mode = that.data.currentMode;
    
    console.log('🔍 开始识别，模式:', mode);
    
    try {
      let result;
      
      switch (mode) {
        case 'text':
          // 文字识别不检测人，停止震动
          that.stopPersonVibration();
          
          result = await api.detectText(filePath);
          if (result.success) {
            const text = result.data.text || '未识别到文字';
            that.setData({ 
              lastResult: text,
              lastUpdateTime: that.formatTime(new Date())
            });
            if (that.data.ttsOn && text !== '未识别到文字') {
              that.speakWithPause(text);
            }
          }
          break;
          
        case 'object':
          result = await api.detectObjects(filePath);
          if (result.success) {
            const objects = result.data.objects || [];
            const validObjects = objects.filter(obj => obj.confidence > 0.3);
            
            if (validObjects.length > 0) {
              const objectList = validObjects.map(obj => {
                const name = obj.name || obj.class || '未知物体';
                const conf = (obj.confidence * 100).toFixed(0);
                return `${name}(${conf}%)`;
              }).join('、');
              
              that.setData({ 
                lastResult: `检测到${validObjects.length}个物体：${objectList}`,
                lastUpdateTime: that.formatTime(new Date())
              });
              
              if (that.data.ttsOn) {
                const objectNames = validObjects.map(o => o.name || o.class);
                let voiceDesc = '';  // 声明播报内容变量
                
                // 检查是否有人
                const personObj = validObjects.find(obj => {
                  const name = (obj.name || obj.class || '').toLowerCase();
                  return name === 'person' || name === '人';
                });
                
                console.log('👤 [视频流模式] 检查人员检测:', personObj ? '✅ 发现人员' : '❌ 未发现人员');
                if (personObj) {
                  console.log('👤 人员信息:', JSON.stringify(personObj));
                }
                
                // 如果检测到人，启动持续震动
                if (personObj) {
                  console.log('🚨 [视频流模式-TTS开] 启动人员检测震动提醒');
                  that.startPersonVibration();
                  // 检测到人时直接播报警告
                  voiceDesc = '警告 前方有人 请小心';
                } else {
                  console.log('🛑 [视频流模式-TTS开] 未检测到人，停止震动');
                  that.stopPersonVibration();
                  
                  // 没有人，描述其他物体
                  if (validObjects.length === 1) {
                    voiceDesc = `前方有${objectNames[0]}`;
                  } else if (validObjects.length === 2) {
                    voiceDesc = `前方有${objectNames[0]}和${objectNames[1]}`;
                  } else {
                    voiceDesc = `前方有${validObjects.length}个物体，主要是${objectNames.slice(0, 2).join('、')}`;
                  }
                }
                
                console.log('🔊 [视频流] 准备播报:', voiceDesc);
                that.speakWithPause(voiceDesc);
              } else {
                // TTS关闭时也检查人物
                const personObj = validObjects.find(obj => {
                  const name = (obj.name || obj.class || '').toLowerCase();
                  return name === 'person' || name === '人';
                });
                
                console.log('👤 [视频流模式-TTS关] 检查人员检测:', personObj ? '✅ 发现人员' : '❌ 未发现人员');
                if (personObj) {
                  console.log('👤 人员信息:', JSON.stringify(personObj));
                }
                
                if (personObj) {
                  console.log('🚨 [视频流模式-TTS关] 启动人员检测震动提醒');
                  that.startPersonVibration();
                } else {
                  console.log('🛑 [视频流模式-TTS关] 未检测到人，停止震动');
                  that.stopPersonVibration();
                }
              }
            } else {
              // 没有检测到物体，停止震动
              console.log('🛑 [视频流模式] 无物体，停止震动');
              that.stopPersonVibration();
            }
          }
          break;
          
        case 'scene':
          // 场景识别不检测人，停止震动
          that.stopPersonVibration();
          
          result = await api.recognizeScene(filePath);
          if (result.success) {
            const mainScene = result.data.main_scene || '未知场景';
            const scenes = result.data.scenes || [];
            const sceneDescription = result.data.description || `这是${mainScene}`;
            const confidence = result.data.confidence || (scenes.length > 0 ? scenes[0].confidence : 0);
            
            that.setData({ 
              lastResult: `场景：${mainScene}\n置信度：${(confidence * 100).toFixed(1)}%\n${sceneDescription}`,
              lastUpdateTime: that.formatTime(new Date())
            });
            
            if (that.data.ttsOn) {
              that.speakWithPause(sceneDescription);
            }
          }
          break;
      }
    } catch (err) {
      console.error('❌ 识别失败:', err);
    }
  },
  
  // 停止视频流
  stopStream() {
    console.log('⏹️ 停止视频流模式');
    
    if (this.streamTimer) {
      console.log('🛑 清除定时器:', this.streamTimer);
      clearInterval(this.streamTimer);
      this.streamTimer = null;
    }
    
    // 停止帧监听（如果有）
    if (this.frameListener) {
      this.frameListener.stop();
      this.frameListener = null;
    }
    
    // 重置状态
    this.isProcessing = false;
    this.isSpeaking = false;
    
    // 停止人物检测震动
    this.stopPersonVibration();
    
    this.setData({ isStreamMode: false });
    
    // 不播报停止提示
    
    console.log('✅ 视频流已完全停止');
  },

  // 带智能暂停的语音播报（播报时暂停识别）
  speakWithPause(text) {
    const that = this;
    
    // 防抖：避免相同内容在短时间内重复播报
    const now = Date.now();
    if (that.lastSpeakText === text && now - that.lastSpeakTime < 1500) {
      console.log('⏭️ 跳过重复播报:', text.substring(0, 20));
      return;
    }
    
    // 如果正在播报，保存最新内容待播报完成后使用
    if (that.isResultSpeaking) {
      console.log('🔄 播报进行中，保存最新检测内容待播报:', text.substring(0, 30));
      that.pendingSpeakText = text;  // 保存最新内容
      return;  // 不打断，继续当前播报
    }
    
    // 清除待播报内容（即将播报新内容）
    that.pendingSpeakText = null;
    
    // 清除旧的状态重置定时器
    if (that.stateResetTimer) {
      clearTimeout(that.stateResetTimer);
      that.stateResetTimer = null;
    }
    
    // 开始新播报
    that.isSpeaking = true;
    that.isResultSpeaking = true;
    that.lastSpeakText = text;
    that.lastSpeakTime = now;
    console.log('🔊 开始语音播报');
    console.log('🔊 播报内容:', text);
    
    // 设置超时保护（10秒后强制重置状态）
    that.stateResetTimer = setTimeout(() => {
      console.warn('⚠️ 播报超时，强制重置状态');
      that.isSpeaking = false;
      that.isResultSpeaking = false;
      that.stateResetTimer = null;
      
      // 超时后检查是否有待播报内容
      if (that.pendingSpeakText) {
        const pendingText = that.pendingSpeakText;
        that.pendingSpeakText = null;
        console.log('📢 超时后播报待处理内容');
        setTimeout(() => that.speakWithPause(pendingText), 100);
      }
    }, 10000);
    
    // 播报语音（使用当前语速设置）
    ttsManager.speak(text, that.data.speechSpeed, () => {
      // 播报完成
      console.log('✅ 语音播报完成');
      that.isSpeaking = false;
      that.isResultSpeaking = false;
      
      // 清除超时定时器
      if (that.stateResetTimer) {
        clearTimeout(that.stateResetTimer);
        that.stateResetTimer = null;
      }
      
      // 检查是否有待播报的最新内容
      if (that.pendingSpeakText) {
        const pendingText = that.pendingSpeakText;
        that.pendingSpeakText = null;
        console.log('📢 播报完成，立即播报最新检测内容:', pendingText.substring(0, 30));
        // 短暂延迟后播报最新内容
        setTimeout(() => {
          that.speakWithPause(pendingText);
        }, 100);
      } else if (that.data.isStreamMode) {
        console.log('📹 视频流继续检测');
      }
    });
  },


  // 调整视频流识别间隔
  onIntervalChange(e) {
    const interval = e.detail.value;
    this.setData({ streamInterval: interval });
    console.log('⏱️ 识别间隔已调整为:', interval, 'ms');
    
    // 如果视频流正在运行，静静重新启动以应用新间隔（无播报）
    if (this.data.isStreamMode) {
      this.stopStream();
      setTimeout(() => {
        this.startStream();
      }, 100);
    }
    
    // 只播报调整后的间隔值
    if (this.data.ttsOn) {
      const seconds = (interval / 1000).toFixed(1);
      ttsManager.speak(`检测间隔已调整为${seconds}秒`);
    }
  },

  // 切换TTS语音播报
  toggleTTS() {
    const that = this;
    
    // 震动反馈
    wx.vibrateShort({ type: 'medium' });
    
    const newState = !this.data.ttsOn;
    this.setData({ ttsOn: newState });
    ttsManager.setEnabled(newState);
    
    console.log('🔊 TTS状态切换:', this.data.ttsOn, '->', newState);
    
    wx.showToast({
      title: newState ? '语音播报已开启' : '语音播报已关闭',
      icon: 'success',
      duration: 2000
    });
    
    // 播报状态变化
    if (newState) {
      console.log('🔊 发送问候语音');
      setTimeout(() => {
        // 不阻塞检测的欢迎语
        console.log('👋 欢迎语提示音（不阻塞检测）');
        ttsManager.speak('您好，语音播报已开启，很高兴为您服务', this.data.speechSpeed);
      }, 500);
    }
  },

  // 调节语速
  adjustSpeed() {
    const that = this;
    
    // 震动反馈
    wx.vibrateShort({ type: 'light' });
    
    const speeds = [1.0, 1.5, 2.0];
    const currentIndex = speeds.indexOf(this.data.speechSpeed);
    const nextIndex = (currentIndex + 1) % speeds.length;
    const newSpeed = speeds[nextIndex];
    
    this.setData({ speechSpeed: newSpeed });
    
    wx.showToast({
      title: `语速已调整为 ${newSpeed}x`,
      icon: 'success',
      duration: 1500
    });
    
    // 播报语速变化
    if (this.data.ttsOn) {
      // 不设置 isSpeaking，不阻塞检测
      console.log('🎵 语速调整提示音（不阻塞检测）');
      ttsManager.speak(`语速已调整为${newSpeed}倍速`, newSpeed);
    }
  },

  // 播报按钮名称（手指触摸时）
  announceButton(e) {
    const that = this;
    if (!this.data.ttsOn) {
      return; // 只有开启语音时才播报
    }
    
    const buttonName = e.currentTarget.dataset.name;
    if (buttonName) {
      console.log('🔊 播报按钮:', buttonName);
      // 按钮提示音不阻塞检测（短暂播报）
      // 不设置isSpeaking，允许检测继续
      ttsManager.speak(buttonName, this.data.speechSpeed);
    }
  },
  
  // 调试：显示当前状态
  showDebugInfo() {
    const info = `视频流: ${this.data.isStreamMode ? '开启' : '关闭'}\n定时器: ${this.streamTimer ? '运行中' : '未运行'}\n处理中: ${this.isProcessing ? '是' : '否'}\n播报中: ${this.isSpeaking ? '是' : '否'}\n模式: ${this.data.currentMode}\nTTS: ${this.data.ttsOn ? '开启' : '关闭'}\n间隔: ${this.data.streamInterval}ms`;
    
    console.log('🐛 调试信息:\n' + info);
    wx.showModal({
      title: '调试信息',
      content: info,
      showCancel: false
    });
  },

  // 启动持续震动（检测到人时）
  startPersonVibration() {
    const that = this;
    
    // 如果已经在震动，不重复启动
    if (that.personVibrateTimer) {
      console.log('ℹ️ 震动已在运行，跳过重复启动');
      return;
    }
    
    console.log('⚠️ 🔴 检测到人，启动持续震动提醒');
    
    // 立即震动一次 - 使用短震动更明显
    wx.vibrateShort({
      type: 'heavy',
      success: () => console.log('✅ 初始震动成功'),
      fail: (err) => console.error('❌ 初始震动失败:', err)
    });
    
    // 每隔600ms震动一次（更频繁更明显）
    that.personVibrateTimer = setInterval(() => {
      wx.vibrateShort({
        type: 'heavy',
        success: () => console.log('📣 前方有人 - 震动'),
        fail: (err) => console.error('❌ 震动失败:', err)
      });
    }, 600);
    
    console.log('✅ 震动定时器已启动');
  },

  // 停止持续震动
  stopPersonVibration() {
    const that = this;
    
    if (that.personVibrateTimer) {
      console.log('✅ 🟢 停止震动');
      clearInterval(that.personVibrateTimer);
      that.personVibrateTimer = null;
    }
  },

  // 格式化时间
  formatTime(date) {
    const hour = date.getHours().toString().padStart(2, '0');
    const minute = date.getMinutes().toString().padStart(2, '0');
    const second = date.getSeconds().toString().padStart(2, '0');
    return `${hour}:${minute}:${second}`;
  },

  // 相机错误处理
  onCameraError(e) {
    console.error('❌ 相机错误:', e.detail);
    wx.showModal({
      title: '相机错误',
      content: '无法访问相机，请检查权限设置',
      showCancel: false
    });
    
    if (this.data.ttsOn) {
      ttsManager.speak('相机访问失败，请检查权限');
    }
  }
});