/**
 * 场景识别测试脚本
 * 用于调试前端场景识别问题
 */

// 模拟API调用
const testSceneRecognition = () => {
  console.log('========== 场景识别测试 ==========');
  
  // 模拟后端返回的数据
  const mockResponse = {
    success: true,
    data: {
      scenes: [
        {
          name: "犬舍",
          name_en: "kennel/outdoor",
          confidence: 0.6779820919036865,
          rank: 1
        },
        {
          name: "兽医诊所",
          name_en: "veterinarians_office",
          confidence: 0.2077152281999588,
          rank: 2
        },
        {
          name: "宠物店",
          name_en: "pet_shop",
          confidence: 0.09743078798055649,
          rank: 3
        }
      ],
      main_scene: "犬舍",
      main_scene_en: "kennel/outdoor"
    }
  };
  
  console.log('模拟API响应:', mockResponse);
  
  // 模拟前端处理逻辑
  const result = mockResponse;
  
  if (result.success) {
    console.log('✅ result.success = true');
    
    const scenes = result.data.scenes || [];
    const mainScene = result.data.main_scene || '未知场景';
    
    console.log('scenes数组:', scenes);
    console.log('scenes.length:', scenes.length);
    console.log('mainScene:', mainScene);
    
    let message = `🏠 场景识别:\n主场景: ${mainScene}\n\n`;
    if (scenes.length > 0) {
      message += '可能的场景:\n';
      scenes.forEach((scene, index) => {
        message += `${index + 1}. ${scene.name} (${(scene.confidence * 100).toFixed(1)}%)\n`;
      });
    }
    
    console.log('生成的message:');
    console.log(message);
    console.log('message长度:', message.length);
    
  } else {
    console.error('❌ result.success = false');
  }
  
  console.log('========== 测试完成 ==========');
};

// 执行测试
testSceneRecognition();
