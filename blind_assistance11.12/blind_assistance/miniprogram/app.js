// miniprogram/app.js
App({
    onLaunch() {
      // 检查 cloud API 可用性（兼容性提示）
      if (!wx.cloud) {
        console.error('请使用 2.2.3 或以上基础库并启用云开发');
        return;
      }
  
      // 初始化云能力 —— 放在全局入口只需做一次
      wx.cloud.init({
        env: 'blindassistance-2g9dmpns412abf3f', // <- 把你的 env id 放这里
        traceUser: true // 可选，便于云端统计/埋点
      });
  
      // 其它启动逻辑...
    },
  
    globalData: {
      // 全局变量（可选）
    }
  });
  