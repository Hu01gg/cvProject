// pages/index/index.js
const api = require('../../utils/api.js');
const ttsManager = require('../../utils/tts.js');

Page({
  data: {
    ttsOn: false,
    facing: 'back',
    currentMode: 'text',  // 榛樿浣跨敤OCR鏂囧瓧璇嗗埆妯″紡
    lastResult: '',
    serverStatus: '鏈繛鎺?,  // 鏈嶅姟鍣ㄧ姸鎬?    isStreamMode: false,  // 鏄惁鍚敤瑙嗛娴佹ā寮?    streamInterval: 500,  // 瑙嗛娴佽瘑鍒棿闅旓紙姣锛? 瀹炴椂妫€娴?    lastUpdateTime: ''  // 鏈€鍚庢洿鏂版椂闂?  },

  streamTimer: null,  // 瑙嗛娴佸畾鏃跺櫒
  isProcessing: false,  // 鏄惁姝ｅ湪澶勭悊璇嗗埆

  onLoad() {
    this.cameraCtx = wx.createCameraContext();
    this.checkServerConnection();  // 妫€鏌ュ悗绔繛鎺?    
    // 鍒濆鍖朤TS绠＄悊鍣?    ttsManager.setEnabled(this.data.ttsOn);
    
    // 娆㈣繋璇煶锛堝欢杩?绉掞紝绛夊緟椤甸潰鍔犺浇瀹屾垚锛?    setTimeout(() => {
      if (this.data.ttsOn) {
        ttsManager.speak('鐩蹭汉杈呭姪绯荤粺宸插惎鍔紝褰撳墠涓烘枃瀛楄瘑鍒ā寮?);
      }
    }, 1000);
  },

  onUnload() {
    // 椤甸潰鍗歌浇鏃跺仠姝㈣棰戞祦
    this.stopStream();
  },

  // 妫€鏌ュ悗绔湇鍔″櫒杩炴帴
  async checkServerConnection() {
    try {
      const result = await api.healthCheck();
      console.log('鏈嶅姟鍣ㄨ繛鎺ユ垚鍔?', result);
      this.setData({ serverStatus: '宸茶繛鎺? });
      wx.showToast({ title: '鍚庣宸茶繛鎺?, icon: 'success', duration: 2000 });
    } catch (err) {
      console.error('鏈嶅姟鍣ㄨ繛鎺ュけ璐?', err);
      this.setData({ serverStatus: '杩炴帴澶辫触' });
      wx.showModal({
        title: '鍚庣杩炴帴澶辫触',
        content: '璇风‘淇?Flask 鏈嶅姟鍣ㄦ鍦ㄨ繍琛孿n(http://localhost:5000)',
        showCancel: false
      });
    }
  },

  // 鎷嶇収 + 璋冪敤 Flask API 杩涜璇嗗埆
  async onCapture() {
    const that = this;
    const mode = that.data.currentMode;
    
    wx.showLoading({ title: '璇嗗埆涓?..' });

    try {
      // 1锔忊儯 鎷嶇収
      const photoRes = await that.cameraCtx.takePhoto({ quality: 'high' });
      const filePath = photoRes.tempImagePath;
      console.log('鎷嶇収鎴愬姛:', filePath);

      let result;
      
      // 2锔忊儯 鏍规嵁褰撳墠妯″紡璋冪敤涓嶅悓鐨?API
      switch (mode) {
        case 'text':
          // OCR 鏂囧瓧璇嗗埆
          result = await api.detectText(filePath);
          if (result.success) {
            const text = result.data.text || '鏈瘑鍒嚭鏂囧瓧';
            const confidence = result.data.confidence || 0;
            
            // 鏍规嵁缃俊搴﹀拰璇嗗埆璐ㄩ噺鏄剧ず涓嶅悓鎻愮ず
            let displayText = text;
            if (confidence < 50) {
              displayText = `鈿狅笍 ${text}\n(寤鸿: 鍏夌嚎鍏呰冻銆佸瓧浣撴竻鏅般€佽窛绂婚€備腑)`;
            } else if (confidence < 70) {
              displayText = `${text}\n(缃俊搴? ${confidence.toFixed(0)}%)`;
            }
            
            that.setData({ lastResult: `馃摑 璇嗗埆鏂囧瓧:\n${displayText}` });
            
            // 鍙湁楂樿川閲忚瘑鍒墠鏈楄
            if (that.data.ttsOn && confidence >= 50) {
              ttsManager.speak(text);
            }
          }
          break;

        case 'object':
          // 鐗╀綋妫€娴?          result = await api.detectObjects(filePath);
          if (result.success) {
            const objects = result.data.objects || [];
            const warnings = result.data.warnings || [];
            
            let message = `馃幆 妫€娴嬪埌 ${objects.length} 涓墿浣?\n`;
            objects.forEach((obj, index) => {
              message += `${index + 1}. ${obj.name} (${(obj.confidence * 100).toFixed(1)}%)\n`;
            });
            
            if (warnings.length > 0) {
              message += `\n鈿狅笍 璀﹀憡:\n${warnings.join('\n')}`;
            }
            
            that.setData({ lastResult: message });
            
            // 璇煶鎾姤鐗╀綋
            if (that.data.ttsOn && objects.length > 0) {
              const objectNames = objects.map(o => o.name).join('锛?);
              ttsManager.speak(`妫€娴嬪埌${objectNames}`);
              
              // 鎾姤璀﹀憡
              if (warnings.length > 0) {
                setTimeout(() => {
                  ttsManager.speak(warnings[0].replace('鈿狅笍 璀﹀憡: ', ''));
                }, 2000);
              }
            }
          }
          break;

        case 'scene':
          // 鍦烘櫙璇嗗埆
          console.log('馃彔 [鎷嶇収妯″紡] 寮€濮嬪満鏅瘑鍒?..');
          console.log('鍥剧墖璺緞:', filePath);
          
          result = await api.detectScene(filePath);
          console.log('鍦烘櫙璇嗗埆API杩斿洖:', JSON.stringify(result));
          
          if (result && result.success) {
            console.log('鉁?鍦烘櫙璇嗗埆鎴愬姛');
            
            if (!result.data) {
              console.error('鉂?杩斿洖鏁版嵁涓虹┖: result.data = undefined');
              throw new Error('鍚庣杩斿洖鏁版嵁涓虹┖');
            }
            
            const scenes = result.data.scenes || [];
            const mainScene = result.data.main_scene || '鏈煡鍦烘櫙';
            console.log('涓诲満鏅?', mainScene);
            console.log('鍦烘櫙鏁伴噺:', scenes.length);
            console.log('鍦烘櫙鍒楄〃:', JSON.stringify(scenes));
            
            let message = `馃彔 鍦烘櫙璇嗗埆:\n涓诲満鏅? ${mainScene}\n\n`;
            if (scenes.length > 0) {
              message += '鍙兘鐨勫満鏅?\n';
              scenes.forEach((scene, index) => {
                const name = scene.name || '鏈煡';
                const conf = scene.confidence || 0;
                message += `${index + 1}. ${name} (${(conf * 100).toFixed(1)}%)\n`;
              });
            }
            
            console.log('鉁?鐢熸垚鐨勬秷鎭暱搴?', message.length);
            console.log('娑堟伅鍐呭:', message);
            
            that.setData({ lastResult: message }, () => {
              console.log('鉁?setData瀹屾垚, lastResult =', that.data.lastResult);
            });
            
            if (that.data.ttsOn) ttsManager.speak(`褰撳墠鍦烘櫙鏄?{mainScene}`);
          } else {
            console.error('鉂?鍦烘櫙璇嗗埆澶辫触: result =', result);
            throw new Error(result?.error || '璇嗗埆澶辫触锛岃繑鍥瀞uccess=false');
          }
          break;
      }

      wx.hideLoading();
      wx.showToast({ title: '璇嗗埆瀹屾垚', icon: 'success' });

    } catch (err) {
      console.error('璇嗗埆澶辫触:', err);
      wx.hideLoading();
      
      wx.showModal({
        title: '璇嗗埆澶辫触',
        content: err.message || '璇锋鏌ュ悗绔湇鍔″櫒鏄惁姝ｅ湪杩愯',
        showCancel: false
      });
    }
  },

  // 鍒囨崲鍓嶅悗鎽勫儚澶?  switchCamera() {
    this.setData({ facing: this.data.facing === 'back' ? 'front' : 'back' });
  },

  // 鍒囨崲璇嗗埆妯″紡
  switchMode() {
    console.log('馃攧 switchMode 琚皟鐢?);
    console.log('褰撳墠妯″紡:', this.data.currentMode);
    
    const modes = ['text', 'object', 'scene'];
    const modeNames = { text: '鏂囧瓧璇嗗埆', object: '鐗╀綋妫€娴?, scene: '鍦烘櫙璇嗗埆' };
    const currentIndex = modes.indexOf(this.data.currentMode);
    const nextMode = modes[(currentIndex + 1) % modes.length];
    
    console.log('鍒囨崲鍒版ā寮?', nextMode);
    
    this.setData({ currentMode: nextMode }, () => {
      console.log('鉁?妯″紡宸叉洿鏂颁负:', this.data.currentMode);
    });
    
    wx.showToast({ 
      title: `鍒囨崲鍒? ${modeNames[nextMode]}`, 
      icon: 'none' 
    });
    
    if (this.data.ttsOn) {
      ttsManager.speak(modeNames[nextMode]);
    }
  },

  // 馃攰 鍒囨崲璇煶鎾姤
  toggleTTS() {
    const newState = !this.data.ttsOn;
    this.setData({ ttsOn: newState });
    
    // 鏇存柊TTS绠＄悊鍣ㄧ姸鎬?    ttsManager.setEnabled(newState);
    
    wx.showToast({ 
      title: newState ? '馃攰 璇煶鎾姤宸插紑鍚? : '馃攪 璇煶鎾姤宸插叧闂?, 
      icon: 'none' 
    });
    
    if (newState) {
      ttsManager.speak('璇煶鎾姤宸插紑鍚?);
    }
  },

  // 馃帴 鍒囨崲瑙嗛娴佹ā寮?  toggleStreamMode() {
    if (this.data.isStreamMode) {
      this.stopStream();
    } else {
      this.startStream();
    }
  },

  // 寮€濮嬭棰戞祦璇嗗埆
  startStream() {
    this.setData({ isStreamMode: true });
    wx.showToast({ title: '瑙嗛娴佸凡寮€鍚?, icon: 'success' });
    
    // 绔嬪嵆鎵ц涓€娆¤瘑鍒?    this.streamRecognize();
    
    // 璁剧疆瀹氭椂鍣?    this.streamTimer = setInterval(() => {
      this.streamRecognize();
    }, this.data.streamInterval);
  },

  // 鍋滄瑙嗛娴佽瘑鍒?  stopStream() {
    if (this.streamTimer) {
      clearInterval(this.streamTimer);
      this.streamTimer = null;
    }
    this.setData({ isStreamMode: false });
    wx.showToast({ title: '瑙嗛娴佸凡鍋滄', icon: 'none' });
  },

  // 瑙嗛娴佽瘑鍒紙涓嶆樉绀簂oading锛岄潤榛樺鐞嗭級
  async streamRecognize() {
    // 濡傛灉涓婁竴娆¤瘑鍒繕鍦ㄥ鐞嗕腑锛岃烦杩?    if (this.isProcessing) {
      console.log('涓婁竴娆¤瘑鍒湭瀹屾垚锛岃烦杩?);
      return;
    }

    this.isProcessing = true;
    const that = this;
    const mode = that.data.currentMode;

    try {
      // 鎷嶇収
      const photoRes = await that.cameraCtx.takePhoto({ quality: 'normal' });  // 浣跨敤normal璐ㄩ噺鎻愰珮閫熷害
      const filePath = photoRes.tempImagePath;

      let result;
      
      // 鏍规嵁褰撳墠妯″紡璋冪敤涓嶅悓鐨?API
      switch (mode) {
        case 'text':
          // OCR 鏂囧瓧璇嗗埆
          result = await api.detectText(filePath);
          if (result.success) {
            const text = result.data.text || '鏈瘑鍒嚭鏂囧瓧';
            const confidence = result.data.confidence || 0;
            that.setData({ 
              lastResult: `馃摑 鏂囧瓧璇嗗埆 (${(confidence * 100).toFixed(1)}%):\n${text}`,
              lastUpdateTime: that.formatTime(new Date())
            });
            
            // 瑙嗛娴佹ā寮忎笅鍙湪璇嗗埆鍒版柊鍐呭鏃惰闊虫挱鎶?            if (that.data.ttsOn && text && text !== '鏈瘑鍒嚭鏂囧瓧') {
              ttsManager.speak(text);
            }
          }
          break;

        case 'object':
          // 鐗╀綋妫€娴?          result = await api.detectObjects(filePath);
          if (result.success) {
            const objects = result.data.objects || [];
            const warnings = result.data.warnings || [];
            
            let message = `馃幆 妫€娴嬪埌 ${objects.length} 涓墿浣?\n`;
            objects.forEach((obj, index) => {
              message += `${index + 1}. ${obj.name} (${(obj.confidence * 100).toFixed(1)}%)\n`;
            });
            
            if (warnings.length > 0) {
              message += `\n鈿狅笍 璀﹀憡:\n${warnings.join('\n')}`;
            }
            
            that.setData({ 
              lastResult: message,
              lastUpdateTime: that.formatTime(new Date())
            });
            
            // 瑙嗛娴佹ā寮忎笅绠€鍖栬闊虫挱鎶?            if (that.data.ttsOn && objects.length > 0) {
              const objectNames = objects.slice(0, 3).map(o => o.name).join('锛?);  // 鍙挱鎶ュ墠3涓?              ttsManager.speak(`妫€娴嬪埌${objectNames}`);
            }
          }
          break;

        case 'scene':
          // 鍦烘櫙璇嗗埆
          console.log('馃彔 [瑙嗛娴乚 寮€濮嬪満鏅瘑鍒?..');
          
          result = await api.detectScene(filePath);
          console.log('鍦烘櫙璇嗗埆API杩斿洖:', JSON.stringify(result));
          
          if (result && result.success) {
            console.log('鉁?鍦烘櫙璇嗗埆鎴愬姛');
            
            if (!result.data) {
              console.error('鉂?result.data涓虹┖');
              break;
            }
            
            const scenes = result.data.scenes || [];
            const mainScene = result.data.main_scene || '鏈煡鍦烘櫙';
            console.log('涓诲満鏅?', mainScene, '| 鍦烘櫙鏁?', scenes.length);
            
            let message = `馃彔 鍦烘櫙璇嗗埆:\n涓诲満鏅? ${mainScene}\n\n`;
            if (scenes.length > 0) {
              message += '鍙兘鐨勫満鏅?\n';
              scenes.forEach((scene, index) => {
                const name = scene.name || '鏈煡';
                const conf = scene.confidence || 0;
                message += `${index + 1}. ${name} (${(conf * 100).toFixed(1)}%)\n`;
              });
            }
            
            console.log('娑堟伅鐢熸垚瀹屾瘯锛岄暱搴?', message.length);
            
            that.setData({ 
              lastResult: message,
              lastUpdateTime: that.formatTime(new Date())
            }, () => {
              console.log('鉁?鏄剧ず宸叉洿鏂?);
            });
            
            if (that.data.ttsOn) {
              ttsManager.speak(`褰撳墠鍦烘櫙鏄?{mainScene}`);
            }
          } else {
            console.error('鉂?鍦烘櫙璇嗗埆澶辫触: result =', result);
          }
          break;
      }

    } catch (err) {
      console.error('鉂?瑙嗛娴佽瘑鍒け璐?', err);
      console.error('閿欒璇︽儏:', err.message || err);
      console.error('閿欒鍫嗘爤:', err.stack || '鏃犲爢鏍堜俊鎭?);
      
      // 鏇存柊鏄剧ず閿欒淇℃伅
      that.setData({ 
        lastResult: `鉂?璇嗗埆鍑洪敊: ${err.message || '鏈煡閿欒'}`,
        lastUpdateTime: that.formatTime(new Date())
      });
    } finally {
      this.isProcessing = false;
    }
  },

  // 璋冩暣璇嗗埆闂撮殧
  onIntervalChange(e) {
    const newInterval = e.detail.value;
    this.setData({ streamInterval: newInterval });
    
    // 濡傛灉姝ｅ湪杩愯瑙嗛娴侊紝閲嶆柊鍚姩浠ュ簲鐢ㄦ柊闂撮殧
    if (this.data.isStreamMode) {
      this.stopStream();
      setTimeout(() => {
        this.startStream();
      }, 100);
    }
  },

  // 鏍煎紡鍖栨椂闂?  formatTime(date) {
    const hour = date.getHours().toString().padStart(2, '0');
    const minute = date.getMinutes().toString().padStart(2, '0');
    const second = date.getSeconds().toString().padStart(2, '0');
    return `${hour}:${minute}:${second}`;
  }
});
    if (!text || !this.data.ttsOn) return;
    
    console.log('馃攰 璇煶鎾姤:', text);
    
    // 闄愬埗闀垮害锛岄伩鍏嶆挱鎶ヨ繃闀?    const maxLength = 100;
    const speakText = text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
    
    try {
      // 鏂规1: 浣跨敤寰俊鎻掍欢璇煶鍚堟垚
      const plugin = requirePlugin("WechatSI");
      plugin.textToSpeech({
        lang: "zh_CN",
        tts: true,
        content: speakText,
        success: function(res) {
          console.log('鉁?璇煶鍚堟垚鎴愬姛');
          const innerAudioContext = wx.createInnerAudioContext();
          innerAudioContext.src = res.filename;
          innerAudioContext.play();
          
          innerAudioContext.onEnded(() => {
            innerAudioContext.destroy();
          });
          
          innerAudioContext.onError((err) => {
            console.error('闊抽鎾斁澶辫触:', err);
          });
        },
        fail: function(res) {
          console.error('璇煶鍚堟垚澶辫触锛屼娇鐢ㄥ鐢ㄦ柟妗?', res);
          // 澶囩敤鏂规锛氫娇鐢ㄦ湁閬揟TS
          const inner = wx.createInnerAudioContext();
          inner.autoplay = true;
          inner.src = `https://tts.youdao.com/fanyivoice?word=${encodeURIComponent(speakText)}&le=zh&keyfrom=speaker-target`;
          
          inner.onError((err) => {
            console.error('澶囩敤TTS涔熷け璐ヤ簡:', err);
          });
          
          inner.onEnded(() => {
            inner.destroy();
          });
        }
      });
      
    } catch (err) {
      console.error('TTS鎻掍欢涓嶅彲鐢紝灏濊瘯澶囩敤鏂规:', err);
      
      // 澶囩敤鏂规锛氱洿鎺ヤ娇鐢ㄦ湁閬揟TS
      try {
        const inner = wx.createInnerAudioContext();
        inner.autoplay = true;
        inner.src = `https://tts.youdao.com/fanyivoice?word=${encodeURIComponent(speakText)}&le=zh&keyfrom=speaker-target`;
        
        inner.onPlay(() => {
          console.log('鉁?闊抽寮€濮嬫挱鏀?);
        });
        
        inner.onError((err) => {
          console.error('鉂?闊抽鎾斁澶辫触:', err);
          console.error('閿欒璇︽儏:', JSON.stringify(err));
        });
        
        inner.onEnded(() => {
          console.log('鉁?闊抽鎾斁瀹屾垚');
          inner.destroy();
        });
        
      } catch (fallbackErr) {
        console.error('鎵€鏈塗TS鏂规閮藉け璐ヤ簡:', fallbackErr);
      }
    }
  }
});


