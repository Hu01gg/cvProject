// cloudfunctions/ocr/index.js
const cloud = require('wx-server-sdk');
const tencentcloud = require('tencentcloud-sdk-nodejs');
cloud.init({ env: cloud.DYNAMIC_CURRENT_ENV });

const OcrClient = tencentcloud.ocr.v20181119.Client;

exports.main = async (event, context) => {
  const { fileID } = event;
  if (!fileID) return { error: 'no fileID' };

  // 获取临时下载链接
  const fileRes = await cloud.getTempFileURL({ fileList: [fileID] });
  const imgUrl = fileRes.fileList[0].tempFileURL;

  // 初始化 OCR 客户端
  const client = new OcrClient({
    credential: {
      secretId: process.env.TENCENT_SECRET_ID,
      secretKey: process.env.TENCENT_SECRET_KEY
    },
    region: 'ap-shanghai',
    profile: { httpProfile: { endpoint: 'ocr.tencentcloudapi.com' } }
  });

  try {
    const res = await client.GeneralBasicOCR({ ImageUrl: imgUrl });
    const text = res.TextDetections.map(item => item.DetectedText).join(' ');
    return { text };
  } catch (err) {
    console.error('OCR 调用失败', err);
    return { error: err.message };
  }
};
