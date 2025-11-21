# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from flask import Flask, request, make_response, send_file
from flask_cors import CORS
import base64, json, os
from PIL import Image
import numpy as np
import tempfile

# TTS 语音合成
try:
    from gtts import gTTS as TTS_Engine
    TTS_AVAILABLE = True
    print("[TTS] gTTS loaded")
except ImportError:
    print("[WARNING] gTTS not installed, TTS unavailable")
    TTS_AVAILABLE = False
except Exception as e:
    print(f"[WARNING] gTTS load failed: {e}")
    TTS_AVAILABLE = False

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(current_dir, 'models'))

from object_detector import ObjectDetector
from scene_recognizer import SceneRecognizer
from ocr_detector import OCRDetector

app = Flask(__name__)
CORS(app)

object_detector = None
scene_recognizer = None
ocr_detector = None

def json_response(data, status=200):
    json_str = json.dumps(data, ensure_ascii=False)
    response = make_response(json_str.encode('utf-8'), status)
    response.headers['Content-Type'] = 'application/json; charset=utf-8'
    response.headers['Content-Length'] = str(len(json_str.encode('utf-8')))
    return response

print("="*60)
print("Initializing Backend...")
print("="*60)

try:
    print("\n[1/3] Object Detector...")
    object_detector = ObjectDetector()
    print("OK")
except Exception as e:
    print(f"ERROR: {e}")

try:
    print("[2/3] Scene Recognizer...")
    scene_recognizer = SceneRecognizer()
    print("OK")
except Exception as e:
    print(f"ERROR: {e}")

try:
    print("[3/3] OCR Detector...")
    ocr_detector = OCRDetector()
    print("OK")
except Exception as e:
    print(f"ERROR: {e}")

print("\n" + "="*60)
print("Initialization Complete!")
print("="*60 + "\n")

def decode_base64_image(base64_string):
    try:
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        image_data = base64.b64decode(base64_string)
        image = Image.open(io.BytesIO(image_data))
        if image.mode != 'RGB':
            image = image.convert('RGB')
        return image
    except Exception as e:
        raise ValueError(f"Decode failed: {str(e)}")

@app.route('/api/health', methods=['GET'])
def health_check():
    return json_response({
        'status': 'ok',
        'message': '服务器运行正常',
        'services': {
            'object_detection': object_detector is not None,
            'scene_recognition': scene_recognizer is not None,
            'ocr': ocr_detector is not None
        }
    })

@app.route('/api/detect/objects', methods=['POST'])
def detect_objects():
    try:
        if object_detector is None:
            return json_response({'success': False, 'error': '物体检测器未初始化'}, 503)
        data = request.get_json()
        if not data or 'imageBase64' not in data:
            return json_response({'success': False, 'error': '缺少图片数据'}, 400)
        image = decode_base64_image(data['imageBase64'])
        result = object_detector.detect(image)
        return json_response({'success': True, 'data': result})
    except ValueError as e:
        return json_response({'success': False, 'error': str(e)}, 400)
    except Exception as e:
        return json_response({'success': False, 'error': f'检测失败: {str(e)}'}, 500)

@app.route('/api/detect/scene', methods=['POST'])
def detect_scene():
    try:
        if scene_recognizer is None:
            return json_response({'success': False, 'error': '场景识别器未初始化'}, 503)
        data = request.get_json()
        if not data or 'imageBase64' not in data:
            return json_response({'success': False, 'error': '缺少图片数据'}, 400)
        image = decode_base64_image(data['imageBase64'])
        result = scene_recognizer.recognize(image)
        return json_response({'success': True, 'data': result})  # ✅ 修复：改为 True
    except ValueError as e:
        return json_response({'success': False, 'error': str(e)}, 400)
    except Exception as e:
        return json_response({'success': False, 'error': f'识别失败: {str(e)}'}, 500)

@app.route('/api/detect/text', methods=['POST'])
def detect_text():
    try:
        if ocr_detector is None:
            return json_response({'success': False, 'error': 'OCR检测器未初始化'}, 503)
        data = request.get_json()
        if not data or 'imageBase64' not in data:
            return json_response({'success': False, 'error': '缺少图片数据'}, 400)
        image = decode_base64_image(data['imageBase64'])
        result = ocr_detector.recognize(image)
        return json_response({'success': True, 'data': result})
    except ValueError as e:
        return json_response({'success': False, 'error': str(e)}, 400)
    except Exception as e:
        return json_response({'success': False, 'error': f'识别失败: {str(e)}'}, 500)

@app.route('/api/tts', methods=['POST'])
def text_to_speech():
    """
    TTS语音合成API - 使用 gTTS (Google TTS)
    """
    try:
        if not TTS_AVAILABLE:
            return json_response({'success': False, 'error': 'TTS服务不可用'}, 503)
        
        data = request.get_json()
        if not data or 'text' not in data:
            return json_response({'success': False, 'error': '缺少文本数据'}, 400)
        
        text = data['text']
        speed = data.get('speed', 1.0)  # 获取语速参数，默认1.0
        
        if not text or len(text) == 0:
            return json_response({'success': False, 'error': '文本为空'}, 400)
        
        print(f"[TTS] Generating: {text[:50]}... (speed: {speed})")
        
        # 创建临时文件
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as tmp_file:
            temp_path = tmp_file.name
        
        try:
            # 使用 gTTS 生成语音（gTTS不直接支持语速，使用slow参数）
            # slow=True会降速，slow=False是正常速度
            # 如果需要加速，后续可用pydub调整
            use_slow = speed < 1.0
            tts = TTS_Engine(text=text, lang='zh-cn', slow=use_slow)
            tts.save(temp_path)
            
            # 如果需要加速且speed > 1.0，使用音频处理
            if speed > 1.0:
                try:
                    from pydub import AudioSegment
                    
                    # 加载音频
                    audio = AudioSegment.from_mp3(temp_path)
                    
                    # 调整速度（不改变音调）
                    # speed > 1.0 表示加速
                    new_sample_rate = int(audio.frame_rate * speed)
                    audio_fast = audio._spawn(audio.raw_data, overrides={
                        "frame_rate": new_sample_rate
                    }).set_frame_rate(audio.frame_rate)
                    
                    # 保存加速后的音频
                    audio_fast.export(temp_path, format='mp3')
                    print(f"[TTS] Speed adjusted to {speed}x successfully")
                except Exception as speed_err:
                    # 如果语速调整失败，使用原始音频
                    print(f"[TTS] Warning: Speed adjustment failed ({speed_err}), using normal speed")
                    # 继续使用原始temp_path的音频
            
            file_size = os.path.getsize(temp_path)
            print(f"[TTS] Generated: {file_size} bytes")
            
            # 返回音频文件
            return send_file(
                temp_path,
                mimetype='audio/mpeg',
                as_attachment=False,
                download_name='tts.mp3'
            )
            
        except Exception as e:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise e
            
    except Exception as e:
        print(f"[ERROR] TTS failed: {str(e)}")
        return json_response({'success': False, 'error': f'TTS生成失败: {str(e)}'}, 500)

@app.errorhandler(404)
def not_found(error):
    return json_response({'success': False, 'error': '接口不存在'}, 404)

@app.errorhandler(500)
def internal_error(error):
    return json_response({'success': False, 'error': '服务器内部错误'}, 500)

if __name__ == '__main__':
    print("\nStarting Flask Server...")
    print("URL: http://localhost:5000")
    print("Press Ctrl+C to stop\n")
    app.run(host='0.0.0.0', port=5000, debug=False)
