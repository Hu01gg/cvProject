#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
基于EasyOCR的文字识别模块
提供更高准确率的中文识别
"""

import easyocr
import numpy as np
from PIL import Image
import time

class OCRDetectorEasy:
    """EasyOCR 文字识别器"""
    
    def __init__(self):
        """
        初始化EasyOCR
        注意: 第一次运行会下载模型文件(约400MB)，需要联网
        """
        print("正在初始化EasyOCR (首次运行会下载模型，请耐心等待)...")
        start_time = time.time()
        
        # 初始化阅读器：中文简体 + 英文
        # gpu=False 使用CPU (如果有GPU可以设为True提速)
        self.reader = easyocr.Reader(['ch_sim', 'en'], gpu=False, verbose=False)
        
        elapsed = time.time() - start_time
        print(f"EasyOCR初始化完成 (耗时 {elapsed:.1f}秒)")
    
    def recognize(self, image):
        """
        识别图片中的文字
        
        Args:
            image: 可以是:
                - 文件路径 (str)
                - PIL Image 对象
                - numpy数组 (OpenCV格式BGR 或 RGB)
            
        Returns:
            dict: {
                'text': 识别的文字 (str),
                'confidence': 平均置信度 (float, 0-100),
                'method': 'easyocr',
                'details': 详细识别结果 (list)
            }
        """
        try:
            # 转换图片格式
            if isinstance(image, str):
                # 文件路径
                img_array = np.array(Image.open(image))
            elif isinstance(image, Image.Image):
                # PIL Image
                img_array = np.array(image)
            elif isinstance(image, np.ndarray):
                # OpenCV图片 (BGR)
                # EasyOCR需要RGB格式
                if len(image.shape) == 3 and image.shape[2] == 3:
                    # 假设是BGR，转RGB
                    img_array = image[:, :, ::-1]
                else:
                    img_array = image
            else:
                raise ValueError(f"不支持的图片格式: {type(image)}")
            
            # 执行识别
            # readtext返回: [(bbox, text, confidence), ...]
            results = self.reader.readtext(img_array)
            
            if not results:
                return {
                    'text': '未识别到文字',
                    'confidence': 0,
                    'method': 'easyocr',
                    'details': []
                }
            
            # 提取所有文字和置信度
            texts = []
            confidences = []
            details = []
            
            for bbox, text, conf in results:
                if text.strip():  # 只要非空文字
                    texts.append(text.strip())
                    confidences.append(conf)
                    details.append({
                        'text': text.strip(),
                        'confidence': conf * 100,
                        'bbox': bbox
                    })
            
            if not texts:
                return {
                    'text': '未识别到有效文字',
                    'confidence': 0,
                    'method': 'easyocr',
                    'details': []
                }
            
            # 合并所有文字
            full_text = ''.join(texts)
            
            # 计算平均置信度
            avg_confidence = (sum(confidences) / len(confidences)) * 100
            
            return {
                'text': full_text,
                'confidence': avg_confidence,
                'method': 'easyocr',
                'details': details
            }
            
        except Exception as e:
            print(f"   EasyOCR识别失败: {e}")
            import traceback
            traceback.print_exc()
            return {
                'text': '识别失败',
                'confidence': 0,
                'method': 'easyocr_error',
                'details': [],
                'error': str(e)
            }
    
    def recognize_batch(self, images):
        """
        批量识别多张图片
        
        Args:
            images: 图片列表
            
        Returns:
            list: 识别结果列表
        """
        results = []
        for img in images:
            result = self.recognize(img)
            results.append(result)
        return results


# 为了向后兼容，保留OCRDetector别名
OCRDetector = OCRDetectorEasy


if __name__ == '__main__':
    # 测试代码
    print("测试EasyOCR...")
    
    from PIL import Image, ImageDraw, ImageFont
    
    # 创建测试图片
    img = Image.new('RGB', (600, 100), color='white')
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 40)
    except:
        font = ImageFont.load_default()
    
    draw.text((50, 30), "你好世界", fill='black', font=font)
    img.save("test_easyocr.png")
    
    # 初始化并识别
    detector = OCRDetectorEasy()
    result = detector.recognize("test_easyocr.png")
    
    print(f"\n识别结果: {result['text']}")
    print(f"置信度: {result['confidence']:.1f}%")
    print(f"方法: {result['method']}")
    
    # 清理
    import os
    os.remove("test_easyocr.png")
