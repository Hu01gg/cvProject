# -*- coding: utf-8 -*-
"""
Created on Tue Apr 28 15:22:14 2020

@author: AryanG
"""

import numpy as np
import os
import six.moves.urllib as urllib
import urllib.request as allib
import sys
import tarfile
import tensorflow as tf
import zipfile
import time
import pytesseract
import engineio

import torch
from torch.autograd import Variable as V
import torchvision.models as torch_models
from torchvision import transforms as trn
from torch.nn import functional as F


import pyttsx3
#from .engine import Engine
engine =pyttsx3.init()

from collections import defaultdict
from io import StringIO
from matplotlib import pyplot as plt
from PIL import Image

arch = 'resnet18'

# 使用 PyTorch Places365 预训练模型
model_file = '%s_places365.pth.tar' % arch
if not os.access(model_file, os.W_OK):
    # 备用链接：直接从官方链接下载（如果原链接失效，尝试使用 GitHub Release 或其他镜像）
    weight_url = 'http://places2.csail.mit.edu/models_places365/' + model_file
    print(f'Downloading model from: {weight_url}')
    # 使用 Python 的 urllib 替代 wget（Windows 兼容）
    try:
        import urllib.request
        urllib.request.urlretrieve(weight_url, model_file)
        print('Download complete')
    except Exception as e:
        print(f'Download failed: {e}')
        print('Please manually download the model from:')
        print('https://github.com/CSAILVision/places365#pre-trained-cnn-models-on-places365-standard')


#= label_map_util.create_category_index(categories)

# 配置 Tesseract OCR 路径（用于文字识别功能）
# 自动检测常见的安装路径
tesseract_paths = [
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    r'C:\Users\AppData\Local\Programs\Tesseract-OCR\tesseract.exe',
]

tesseract_found = False
for path in tesseract_paths:
    if os.path.exists(path):
        pytesseract.pytesseract.tesseract_cmd = path
        tesseract_found = True
        print(f"Tesseract OCR found at: {path}")
        break

if not tesseract_found:
    print("WARNING: Tesseract OCR not found! Text recognition (press 'r') will not work.")
    print("Download from: https://github.com/UB-Mannheim/tesseract/wiki")

from utils import label_map_util
#/object_detection/'   m2

from utils import visualization_utils as vis_util

# TensorFlow Object Detection 模型配置
MODEL_NAME = 'ssd_mobilenet_v2_coco_2018_03_29'
MODEL_FILE = MODEL_NAME + '.tar.gz'
# 正确的下载链接（TensorFlow 1 Model Zoo）
DOWNLOAD_BASE = 'http://download.tensorflow.org/models/object_detection/'

PATH_TO_CKPT = MODEL_NAME + '/frozen_inference_graph.pb'
PATH_TO_LABELS = os.path.join('data', 'mscoco_label_map.pbtxt')
NUM_CLASSES = 90

# 下载预训练的物体检测模型（如果不存在）
if not os.path.exists(MODEL_NAME + '/frozen_inference_graph.pb'):
    print('Downloading the model...')
    print(f'Model: {MODEL_NAME}')
    print(f'URL: {DOWNLOAD_BASE}{MODEL_FILE}')
    try:
        # 使用 urllib.request.urlretrieve (Python 3 兼容)
        print('This may take a few minutes...')
        urllib.request.urlretrieve(DOWNLOAD_BASE + MODEL_FILE, MODEL_FILE)
        print('Extracting model...')
        tar_file = tarfile.open(MODEL_FILE)
        for file in tar_file.getmembers():
            file_name = os.path.basename(file.name)
            if 'frozen_inference_graph.pb' in file_name:
                tar_file.extract(file, os.getcwd())
        tar_file.close()
        print('Download complete!')
    except Exception as e:
        print(f'Download failed: {e}')
        print('\n=== Alternative download methods ===')
        print('Option 1: Manual download')
        print(f'  Download: {DOWNLOAD_BASE}{MODEL_FILE}')
        print(f'  Extract to: {os.getcwd()}')
        print('\nOption 2: Use alternative model (faster download)')
        print('  ssd_mobilenet_v1_coco_2018_01_28.tar.gz')
        print('\nOption 3: Download from GitHub releases')
        print('  https://github.com/tensorflow/models/blob/master/research/object_detection/g3doc/tf1_detection_zoo.md')
else:
    print('Model already exists')

detection_graph = tf.Graph()
with detection_graph.as_default():
  od_graph_def = tf.compat.v1.GraphDef()
  with tf.io.gfile.GFile(PATH_TO_CKPT, 'rb') as fid:
    serialized_graph = fid.read()
    od_graph_def.ParseFromString(serialized_graph)
    tf.import_graph_def(od_graph_def, name='')

label_map = label_map_util.load_labelmap(PATH_TO_LABELS)
categories = label_map_util.convert_label_map_to_categories(label_map, max_num_classes=NUM_CLASSES, use_display_name=True)
category_index = label_map_util.create_category_index(categories)
#
url='http://10.67.208.240:8080//shot.jpg'

import cv2
import os

# 尝试打开摄像头（使用环境变量或默认DirectShow后端）
print("正在打开摄像头...")

# 优先使用 DirectShow 后端（对 Windows 最稳定）
print("使用 DirectShow 后端...")
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# 如果失败，尝试其他方法
if not cap.isOpened():
    print("尝试使用默认后端...")
    cap = cv2.VideoCapture(0)

# 检查摄像头是否成功打开
if not cap.isOpened():
    print("错误: 无法打开摄像头!")
    print("请确保:")
    print("  1. 摄像头已连接")
    print("  2. 没有其他程序在使用摄像头")
    print("  3. Windows 隐私设置允许访问摄像头")
    print("     (设置 > 隐私 > 摄像头)")
    print("  4. 摄像头驱动已正确安装")
    input("按 Enter 键退出...")
    exit(1)

# 设置摄像头参数
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

print("✓ 摄像头已成功打开")
print()

with detection_graph.as_default():
  with tf.compat.v1.Session(graph=detection_graph) as sess:
   ret = True
   while (ret):
      ret, image_np = cap.read()
      
      # 检查是否成功读取帧
      if not ret or image_np is None:
          print("警告: 无法读取摄像头画面")
          continue
      
      # 保存原始图像副本用于 OCR（避免检测框干扰）
      image_np_original = image_np.copy()
      
      if cv2.waitKey(20) & 0xFF == ord('b'): 
       
          cv2.imwrite('opencv'+'.jpg', image_np) 
      
    
    
          # 使用正确的模型文件名
          model_file = '%s_places365.pth.tar' % arch
          if not os.access(model_file, os.W_OK):
              weight_url = 'http://places2.csail.mit.edu/models_places365/' + model_file
              print(f'Downloading model from: {weight_url}')
              try:
                  import urllib.request
                  urllib.request.urlretrieve(weight_url, model_file)
                  print('Model downloaded successfully')
              except Exception as e:
                  print(f'Download failed: {e}')
                  print('Please manually download from: https://github.com/CSAILVision/places365')
        
          # 自动检测是否有 GPU 可用
          useGPU = torch.cuda.is_available()
          print(f"Using {'GPU' if useGPU else 'CPU'} for scene recognition")
          
          if useGPU:
              checkpoint = torch.load(model_file)
          else:
              checkpoint = torch.load(model_file, map_location=torch.device('cpu')) # model trained in GPU could be deployed in CPU machine like this!
        
          # 从 checkpoint 提取模型（如果是字典格式）
          if isinstance(checkpoint, dict):
              # 创建模型架构
              model = torch_models.__dict__[arch](num_classes=365)
              # 加载权重
              state_dict = {str.replace(k,'module.',''): v for k,v in checkpoint['state_dict'].items()}
              model.load_state_dict(state_dict)
          else:
              model = checkpoint
   
          model.eval()
       
          centre_crop = trn.Compose([
                trn.Resize((256,256)),
                trn.CenterCrop(224),
                trn.ToTensor(),
                trn.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
          ])
    
        
     
      
          file_name = 'categories_places365.txt'
          if not os.access(file_name, os.W_OK):
              synset_url = 'https://raw.githubusercontent.com/csailvision/places365/master/categories_places365.txt'
              print(f'Downloading categories from: {synset_url}')
              try:
                  import urllib.request
                  urllib.request.urlretrieve(synset_url, file_name)
                  print('Categories file downloaded successfully')
              except Exception as e:
                  print(f'Download failed: {e}')
          classes = list()
          with open(file_name) as class_file:
              for line in class_file:
                  classes.append(line.strip().split(' ')[0][3:])
          classes = tuple(classes)
    
    
        
          img_name = 'opencv.jpg'
          if not os.access(img_name, os.W_OK):
              img_url = 'http://places.csail.mit.edu/demo/' + img_name
              print(f'Downloading test image from: {img_url}')
              try:
                  import urllib.request
                  urllib.request.urlretrieve(img_url, img_name)
                  print('Test image downloaded successfully')
              except Exception as e:
                  print(f'Download failed: {e}')
    
          img = Image.open(img_name)
          input_img = V(centre_crop(img).unsqueeze(0), volatile=True)
        

          logit = model.forward(input_img)
          h_x = F.softmax(logit, 1).data.squeeze()
          probs, idx = h_x.sort(0, True)
        
          print('POSSIBLE SCENES ARE: ' + img_name)
          engine.say("Possible Scene may be")
          engine.say(img_name)
          
        
          for i in range(0, 5):
              engine.say(classes[idx[i]])
              print('{}'.format(classes[idx[i]]))
      
       
      # Expand dimensions since the model expects images to have shape: [1, None, None, 3]
      image_np_expanded = np.expand_dims(image_np, axis=0)
      image_tensor = detection_graph.get_tensor_by_name('image_tensor:0')
      # Each box represents a part of the image where a particular object was detected.
      boxes = detection_graph.get_tensor_by_name('detection_boxes:0')
      # Each score represent how level of confidence for each of the objects.
      # Score is shown on the result image, together with the class label.
      scores = detection_graph.get_tensor_by_name('detection_scores:0')
      classes = detection_graph.get_tensor_by_name('detection_classes:0')
      num_detections = detection_graph.get_tensor_by_name('num_detections:0')
      # Actual detection.
      (boxes, scores, classes, num_detections) = sess.run(
          [boxes, scores, classes, num_detections],
          feed_dict={image_tensor: image_np_expanded})
      
      
      
      
      
      # Visualization of the results of a detection.
      if cv2.waitKey(2) & 0xFF == ord('a'):
          vis_util.visualize_boxes_and_labels_on_image_array(
          image_np,
          np.squeeze(boxes),
          np.squeeze(classes).astype(np.int32),
          np.squeeze(scores),
          category_index,
          use_normalized_coordinates=True,
          line_thickness=8)
      else:    
          vis_util.visualize_boxes_and_labels_on_image_array(
              image_np,
              np.squeeze(boxes),
              np.squeeze(classes).astype(np.int32),
              np.squeeze(scores),
              category_index,
              use_normalized_coordinates=True,
              line_thickness=8)
      if cv2.waitKey(2) & 0xFF == ord('r'):
          print("\n=== Text Recognition Started ===")
          engine.say("Text recognition started")
          engine.runAndWait()
          
          # 使用原始图像（没有检测框和标签）进行 OCR
          import cv2
          import numpy as np
          
          # 保存原始图像用于调试
          cv2.imwrite('ocr_original.jpg', image_np_original)
          print("已保存原始图像: ocr_original.jpg")
          
          # 方法1：直接放大图像（提高分辨率）
          scale = 2.0
          width = int(image_np_original.shape[1] * scale)
          height = int(image_np_original.shape[0] * scale)
          enlarged = cv2.resize(image_np_original, (width, height), interpolation=cv2.INTER_CUBIC)
          
          # 转换为灰度图
          gray = cv2.cvtColor(enlarged, cv2.COLOR_BGR2GRAY)
          cv2.imwrite('ocr_gray.jpg', gray)
          
          # 方法2：Otsu's 二值化（自动选择最佳阈值）
          _, otsu = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
          cv2.imwrite('ocr_otsu.jpg', otsu)
          
          # 方法3：增强对比度后二值化
          clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
          enhanced = clahe.apply(gray)
          _, enhanced_binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
          cv2.imwrite('ocr_enhanced.jpg', enhanced_binary)
          
          # 方法4：形态学操作去除噪声
          kernel = np.ones((2,2), np.uint8)
          cleaned = cv2.morphologyEx(enhanced_binary, cv2.MORPH_CLOSE, kernel)
          cv2.imwrite('ocr_cleaned.jpg', cleaned)
          
          print("图像预处理完成，尝试多种方式识别...")
          
          # 尝试多种识别策略
          results = []
          
          # 策略1：使用放大的灰度图 + PSM 6（单文本块）
          try:
              config1 = r'--oem 3 --psm 6'
              text1 = pytesseract.image_to_string(gray, lang='chi_sim', config=config1)
              if text1.strip():
                  results.append(("方法1-灰度图", text1.strip()))
          except: pass
          
          # 策略2：使用 Otsu 二值化 + PSM 6
          try:
              config2 = r'--oem 3 --psm 6'
              text2 = pytesseract.image_to_string(otsu, lang='chi_sim', config=config2)
              if text2.strip():
                  results.append(("方法2-Otsu", text2.strip()))
          except: pass
          
          # 策略3：使用增强后的图像 + PSM 3（自动分页）
          try:
              config3 = r'--oem 3 --psm 3'
              text3 = pytesseract.image_to_string(cleaned, lang='chi_sim', config=config3)
              if text3.strip():
                  results.append(("方法3-增强", text3.strip()))
          except: pass
          
          # 策略4：中英文混合识别
          try:
              config4 = r'--oem 3 --psm 6'
              text4 = pytesseract.image_to_string(enhanced_binary, lang='chi_sim+eng', config=config4)
              if text4.strip():
                  results.append(("方法4-中英混合", text4.strip()))
          except: pass
          
          # 选择最长的识别结果（通常更准确）
          if results:
              best_method, text = max(results, key=lambda x: len(x[1]))
              print(f"\n使用 {best_method} 获得最佳结果")
          else:
              text = ""
              print("所有方法都未识别到文字")
          
          # 清理识别结果
          lines = [line.strip() for line in text.split('\n') if line.strip()]
          text = '\n'.join(lines)
          
          # 将所有结果保存到文件
          try:
              with open('ocr_result.txt', 'w', encoding='utf-8') as f:
                  f.write("=== 最佳识别结果 ===\n")
                  f.write(text + "\n\n")
                  f.write("=== 所有方法的结果 ===\n")
                  for method, result in results:
                      f.write(f"\n【{method}】\n{result}\n")
              print(f"✓ 结果已保存到 ocr_result.txt")
              print(f"✓ 调试图像已保存 (ocr_*.jpg)")
              print(f"识别到 {len(text)} 个字符")
          except Exception as e:
              print(f"保存文件出错: {e}")
          
          # 在终端显示
          print(f"\nOCR Result:\n{text}")
          print("=" * 40)
          
          if text and len(text) > 2:
              print("正在朗读识别结果...")
              engine.say(text)
              engine.runAndWait()
          else:
              print("No text detected")
              engine.say("No text detected")
              engine.runAndWait()
      
    
            
      for i,b in enumerate(boxes[0]):
      
          
        #                 car                    bus                  truck
        if classes[0][i] == 3 or classes[0][i] == 6 or classes[0][i] == 8:
          if scores[0][i] >= 0.5:
            mid_x = (boxes[0][i][1]+boxes[0][i][3])/2
            mid_y = (boxes[0][i][0]+boxes[0][i][2])/2
            apx_distance = round(((1 - (boxes[0][i][3] - boxes[0][i][1]))**4),1)
            cv2.putText(image_np, '{}'.format(apx_distance), (int(mid_x*800),int(mid_y*450)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

            if apx_distance <=0.5:
              if mid_x > 0.3 and mid_x < 0.7:
                cv2.putText(image_np, 'WARNING!!!', (50,50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,0,255), 3)
                print("Warning -Vehicles Approaching")
                engine.say("Warning -Vehicles Approaching")
                engine.runAndWait()
        
        if classes[0][i] ==44:
            if scores[0][i] >= 0.5:
                mid_x = (boxes[0][i][1]+boxes[0][i][3])/2
                mid_y = (boxes[0][i][0]+boxes[0][i][2])/2
                apx_distance = round(((1 - (boxes[0][i][3] - boxes[0][i][1]))**4),1)
                cv2.putText(image_np, '{}'.format(apx_distance), (int(mid_x*800),int(mid_y*450)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
                print(apx_distance)
                engine.say(apx_distance)
                engine.say("units")
                engine.say("BOTTLE IS AT A SAFER DISTANCE")
                
                
                if apx_distance <=0.5:
                    if mid_x > 0.3 and mid_x < 0.7:
                        cv2.putText(image_np, 'WARNING!!!', (50,50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,0,255), 3)
                        print("Warning -BOTTLE very close to the frame")
                        engine.say("Warning -BOTTLE very close to the frame")
                        engine.runAndWait()
        if classes[0][i] ==1:
            if scores[0][i] >= 0.5:
                mid_x = (boxes[0][i][1]+boxes[0][i][3])/2
                mid_y = (boxes[0][i][0]+boxes[0][i][2])/2
                apx_distance = round(((1 - (boxes[0][i][3] - boxes[0][i][1]))**4),1)
                cv2.putText(image_np, '{}'.format(apx_distance), (int(mid_x*800),int(mid_y*450)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)
                print(apx_distance)
                engine.say(apx_distance)
                engine.say("units")
                engine.say("Person is AT A SAFER DISTANCE")
                
                
                if apx_distance <=0.5:
                    if mid_x > 0.3 and mid_x < 0.7:
                        cv2.putText(image_np, 'WARNING!!!', (50,50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,0,255), 3)
                        print("Warning -Person very close to the frame")
                        engine.say("Warning -Person very close to the frame")
                        engine.runAndWait()
                    
                
                
            
      
#      plt.figure(figsize=IMAGE_SIZE)
#      plt.imshow(image_np)
      #cv2.imshow('IPWebcam',image_np)
      cv2.imshow('image',cv2.resize(image_np,(1024,768)))
      if cv2.waitKey(2) & 0xFF == ord('t'):
          cv2.destroyAllWindows()
          cap.release()
          break

	
#{1: {'id': 1, 'name': 'person'}, 2: {'id': 2, 'name': 'bicycle'}, 3: {'id': 3, 'name': 'car'}, 4: {'id': 4, 'name': 'motorcycle'}, 5: {'id': 5, 'name': 'airplane'}, 6: {'id': 6, 'name': 'bus'}, 7: {'id': 7, 'name': 'train'}, 8: {'id': 8, 'name': 'truck'}, 9: {'id': 9, 'name': 'boat'}, 10: {'id': 10, 'name': 'traffic light'}, 11: {'id': 11, 'name': 'fire hydrant'}, 13: {'id': 13, 'name': 'stop sign'}, 14: {'id': 14, 'name': 'parking meter'}, 15: {'id': 15, 'name': 'bench'}, 16: {'id': 16, 'name': 'bird'}, 17: {'id': 17, 'name': 'cat'}, 18: {'id': 18, 'name': 'dog'}, 19: {'id': 19, 'name': 'horse'}, 20: {'id': 20, 'name': 'sheep'}, 21: {'id': 21, 'name': 'cow'}, 22: {'id': 22, 'name': 'elephant'}, 23: {'id': 23, 'name': 'bear'}, 24: {'id': 24, 'name': 'zebra'}, 25: {'id': 25, 'name': 'giraffe'}, 27: {'id': 27, 'name': 'backpack'}, 28: {'id': 28, 'name': 'umbrella'}, 31: {'id': 31, 'name': 'handbag'}, 32: {'id': 32, 'name': 'tie'}, 33: {'id': 33, 'name': 'suitcase'}, 34: {'id': 34, 'name': 'frisbee'}, 35: {'id': 35, 'name': 'skis'}, 36: {'id': 36, 'name': 'snowboard'}, 37: {'id': 37, 'name': 'sports ball'}, 38: {'id': 38, 'name': 'kite'}, 39: {'id': 39, 'name': 'baseball bat'}, 40: {'id': 40, 'name': 'baseball glove'}, 41: {'id': 41, 'name': 'skateboard'}, 42: {'id': 42, 'name': 'surfboard'}, 43: {'id': 43, 'name': 'tennis racket'}, 44: {'id': 44, 'name': 'bottle'}, 46: {'id': 46, 'name': 'wine glass'}, 47: {'id': 47, 'name': 'cup'}, 48: {'id': 48, 'name': 'fork'}, 49: {'id': 49, 'name': 'knife'}, 50: {'id': 50, 'name': 'spoon'}, 51: {'id': 51, 'name': 'bowl'}, 52: {'id': 52, 'name': 'banana'}, 53: {'id': 53, 'name': 'apple'}, 54: {'id': 54, 'name': 'sandwich'}, 55: {'id': 55, 'name': 'orange'}, 56: {'id': 56, 'name': 'broccoli'}, 57: {'id': 57, 'name': 'carrot'}, 58: {'id': 58, 'name': 'hot dog'}, 59: {'id': 59, 'name': 'pizza'}, 60: {'id': 60, 'name': 'donut'}, 61: {'id': 61, 'name': 'cake'}, 62: {'id': 62, 'name': 'chair'}, 63: {'id': 63, 'name': 'couch'}, 64: {'id': 64, 'name': 'potted plant'}, 65: {'id': 65, 'name': 'bed'}, 67: {'id': 67, 'name': 'dining table'}, 70: {'id': 70, 'name': 'toilet'}, 72: {'id': 72, 'name': 'tv'}, 73: {'id': 73, 'name': 'laptop'}, 74: {'id': 74, 'name': 'mouse'}, 75: {'id': 75, 'name': 'remote'}, 76: {'id': 76, 'name': 'keyboard'}, 77: {'id': 77, 'name': 'cell phone'}, 78: {'id': 78, 'name': 'microwave'}, 79: {'id': 79, 'name': 'oven'}, 80: {'id': 80, 'name': 'toaster'}, 81: {'id': 81, 'name': 'sink'}, 82: {'id': 82, 'name': 'refrigerator'}, 84: {'id': 84, 'name': 'book'}, 85: {'id': 85, 'name': 'clock'}, 86: {'id': 86, 'name': 'vase'}, 87: {'id': 87, 'name': 'scissors'}, 88: {'id': 88, 'name': 'teddy bear'}, 89: {'id': 89, 'name': 'hair drier'}, 90: {'id': 90, 'name': 'toothbrush'}}


#open("yolo-coco/coco.names").read().strip().split("\n")

