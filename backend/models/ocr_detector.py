# -*- coding: utf-8 -*-
"""
OCR 文字识别模块 - Tesseract OCR
支持中文和英文文字识别，带乱码过滤
"""
import cv2
import numpy as np
import pytesseract
import os
import re

class OCRDetector:
    """
    Tesseract OCR 文字识别器
    支持中文简体 + 英文
    """
    
    def __init__(self):
        """初始化 OCR 引擎"""
        print("📝 正在加载 Tesseract OCR 引擎...")
        
        # 自动检测 Tesseract 安装路径（Windows）
        tesseract_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
            os.path.expanduser(r'~\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'),
        ]
        
        tesseract_found = False
        for path in tesseract_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                tesseract_found = True
                print(f"   Tesseract 路径: {path}")
                break
        
        if not tesseract_found:
            raise FileNotFoundError(
                "未找到 Tesseract OCR！\n"
                "请从以下地址下载并安装:\n"
                "https://github.com/UB-Mannheim/tesseract/wiki\n"
                "安装时请选择中文语言包（chi_sim）"
            )
        
        # 测试 Tesseract 是否可用
        try:
            version = pytesseract.get_tesseract_version()
            print(f"   Tesseract 版本: {version}")
        except Exception as e:
            raise RuntimeError(f"Tesseract 初始化失败: {e}")
        
        print("✅ OCR 引擎加载完成")
    
    def is_valid_char(self, char):
        """
        判断字符是否有效（非乱码）
        
        Args:
            char: 单个字符
            
        Returns:
            bool: True表示有效字符
        """
        # 允许的字符类型：
        # 1. 中文字符 (包括中文标点)
        # 2. 英文字母
        # 3. 数字
        # 4. 常用标点符号
        # 5. 空格和换行
        
        if char in ' \n\t':
            return True
        
        # Unicode 范围判断
        code = ord(char)
        
        # 中文字符 (CJK统一汉字)
        if 0x4E00 <= code <= 0x9FFF:
            return True
        
        # 中文标点符号
        if 0x3000 <= code <= 0x303F:
            return True
        
        # 英文字母和数字
        if char.isalnum():
            return True
        
        # 常用英文标点
        if char in '.,;:!?-()[]{}"\'/\\@#$%^&*+=_~`|<>，。；：！？、''""（）【】《》':
            return True
        
        return False
    
    def filter_gibberish(self, text, min_confidence_char_ratio=0.5):
        """
        过滤乱码，只保留有效文字（严格模式）
        
        Args:
            text: 原始识别文本
            min_confidence_char_ratio: 有效字符最低比例
            
        Returns:
            str: 过滤后的文本
        """
        if not text:
            return ""
        
        # 统计有效字符
        valid_chars = []
        chinese_count = 0
        english_count = 0
        
        for c in text:
            if self.is_valid_char(c):
                valid_chars.append(c)
                # 统计中英文
                code = ord(c)
                if 0x4E00 <= code <= 0x9FFF:
                    chinese_count += 1
                elif c.isalpha():
                    english_count += 1
        
        # 如果有效字符太少，返回空
        if len(valid_chars) < 2:
            return ""
        
        # 计算有效字符比例
        valid_ratio = len(valid_chars) / len(text)
        if valid_ratio < 0.6:  # 提高到60%
            return ""
        
        # 如果既没有连续的中文，也没有连续的英文单词，认为是乱码
        result_text = ''.join(valid_chars)
        
        # 检查是否有至少2个连续的中文字符 或 至少3个连续的英文字母
        has_valid_content = False
        
        # 检查连续中文
        if chinese_count >= 2:
            for i in range(len(result_text) - 1):
                code1 = ord(result_text[i])
                code2 = ord(result_text[i + 1])
                if (0x4E00 <= code1 <= 0x9FFF) and (0x4E00 <= code2 <= 0x9FFF):
                    has_valid_content = True
                    break
        
        # 检查连续英文单词
        if not has_valid_content and english_count >= 3:
            import re
            # 查找至少3个连续字母的单词
            if re.search(r'[a-zA-Z]{3,}', result_text):
                has_valid_content = True
        
        if not has_valid_content:
            return ""
        
        # 清理多余空格
        cleaned = ' '.join(result_text.split())
        
        return cleaned
    
    def preprocess_image(self, image):
        """
        快速预处理图像 - 单一最优策略
        """
        # 1. 放大6倍
        scale = 6.0
        width = int(image.shape[1] * scale)
        height = int(image.shape[0] * scale)
        enlarged = cv2.resize(image, (width, height), interpolation=cv2.INTER_CUBIC)
        
        # 2. 转灰度
        gray = cv2.cvtColor(enlarged, cv2.COLOR_BGR2GRAY)
        
        # 3. CLAHE增强 + Otsu阈值（最稳定的组合）
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        denoised = cv2.GaussianBlur(enhanced, (3, 3), 0)
        _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return binary
    
    def check_image_quality(self, image):
        """
        检查图像质量
        
        Returns:
            dict: {'quality': float, 'issues': list}
        """
        issues = []
        
        # 转灰度
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        # 检查图像大小
        height, width = gray.shape
        if width < 100 or height < 100:
            issues.append("图片太小")
        
        # 检查亮度
        mean_brightness = np.mean(gray)
        if mean_brightness < 50:
            issues.append("光线过暗")
        elif mean_brightness > 230:
            issues.append("过度曝光")
        
        # 检查对比度
        std_contrast = np.std(gray)
        if std_contrast < 30:
            issues.append("对比度过低")
        
        # 检查模糊度（使用拉普拉斯算子）
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        if laplacian_var < 100:
            issues.append("图片模糊")
        
        # 计算质量分数
        quality = 100
        quality -= len(issues) * 20
        quality = max(0, min(100, quality))
        
        return {'quality': quality, 'issues': issues}
    
    def recognize(self, image):
        """
        识别图片中的文字
        
        Args:
            image: PIL Image (RGB) 或 OpenCV (numpy.ndarray, BGR)
            
        Returns:
            dict: {
                'text': 识别的文字,
                'confidence': 平均置信度,
                'method': 使用的最佳方法
            }
        """
        # 转换为 OpenCV 格式
        if not isinstance(image, np.ndarray):
            # PIL Image 转 OpenCV (BGR)
            from PIL import Image
            if isinstance(image, Image.Image):
                image_rgb = np.array(image)
                image = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
            else:
                raise ValueError("image must be PIL Image or numpy.ndarray")
        
        # 检查图像质量
        quality_check = self.check_image_quality(image)
        if quality_check['quality'] < 40:
            issues_str = '、'.join(quality_check['issues'])
            return {
                'text': f'图片质量不佳: {issues_str}',
                'confidence': 0,
                'method': 'quality_check_failed',
                'quality': quality_check['quality']
            }
        
        # 快速预处理
        preprocessed = self.preprocess_image(image)
        
        # 双策略识别：长文本 + 单块文本
        all_results = []
        
        # 策略1: PSM 3 - 自动分页（适合长文本、多段落）
        try:
            data = pytesseract.image_to_data(
                preprocessed, 
                lang='chi_sim+eng',
                config='--oem 3 --psm 3',  # PSM 3: 自动分页，适合复杂布局
                output_type=pytesseract.Output.DICT
            )
            
            valid_words = []
            confidences = []
            
            for i, text in enumerate(data['text']):
                conf = int(data['conf'][i])
                if conf > 30 and text.strip():
                    valid_words.append(text.strip())
                    confidences.append(conf)
            
            if valid_words:
                full_text = ''.join(valid_words)
                filtered_text = self.filter_gibberish(full_text)
                
                if filtered_text and len(filtered_text) >= 2:
                    avg_conf = sum(confidences) / len(confidences)
                    all_results.append({
                        'text': filtered_text,
                        'confidence': avg_conf,
                        'method': 'auto_page'
                    })
        except Exception as e:
            print(f"   PSM 3识别失败: {e}")
        
        # 策略2: PSM 6 - 单文本块（适合短文本、标题）
        try:
            data = pytesseract.image_to_data(
                preprocessed, 
                lang='chi_sim+eng',
                config='--oem 3 --psm 6',  # PSM 6: 单文本块
                output_type=pytesseract.Output.DICT
            )
            
            valid_words = []
            confidences = []
            
            for i, text in enumerate(data['text']):
                conf = int(data['conf'][i])
                if conf > 30 and text.strip():
                    valid_words.append(text.strip())
                    confidences.append(conf)
            
            if valid_words:
                full_text = ''.join(valid_words)
                filtered_text = self.filter_gibberish(full_text)
                
                if filtered_text and len(filtered_text) >= 2:
                    avg_conf = sum(confidences) / len(confidences)
                    all_results.append({
                        'text': filtered_text,
                        'confidence': avg_conf,
                        'method': 'single_block'
                    })
        except Exception as e:
            print(f"   PSM 6识别失败: {e}")
        
        # 选择最佳结果（优先选择文本更长的）
        if all_results:
            # 按文本长度和置信度综合评分
            for result in all_results:
                text_len = len(result['text'])
                conf = result['confidence']
                # 评分 = 长度权重70% + 置信度权重30%
                result['score'] = (text_len / 100) * 0.7 + (conf / 100) * 0.3
            
            best_result = max(all_results, key=lambda x: x['score'])
            
            # 置信度检查
            if best_result['confidence'] < 35:
                return {
                    'text': '识别质量较低，请调整光线或距离',
                    'confidence': best_result['confidence'],
                    'method': 'low_confidence'
                }
            
            return {
                'text': best_result['text'],
                'confidence': best_result['confidence'],
                'method': best_result['method']
            }
        
        # 识别失败
        return {
            'text': '未识别到文字',
            'confidence': 0,
            'method': 'none'
        }

