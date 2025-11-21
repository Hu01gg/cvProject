# -*- coding: utf-8 -*-
"""
物体检测模块 - TensorFlow Object Detection API
使用 SSD MobileNet V2 COCO 预训练模型
"""
import numpy as np
import tensorflow as tf
import os
import sys

# 添加父目录到路径以导入 utils
parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, parent_dir)  # 使用 insert(0, ...) 确保优先级

# 导入 object_detection 的 utils 模块
try:
    from utils import label_map_util
    from utils import visualization_utils as vis_util
except ModuleNotFoundError:
    # 如果失败，尝试添加 object_detection 路径
    import importlib.util
    sys.path.insert(0, os.path.join(parent_dir, '..'))
    from object_detection.utils import label_map_util
    from object_detection.utils import visualization_utils as vis_util

class ObjectDetector:
    """
    TensorFlow 物体检测器
    检测 90 类常见物体（COCO数据集）
    """
    
    def __init__(self):
        """初始化检测器，加载模型和标签"""
        print("📦 正在加载 TensorFlow 物体检测模型...")
        
        # 模型路径
        self.MODEL_NAME = 'ssd_mobilenet_v2_coco_2018_03_29'
        self.PATH_TO_CKPT = os.path.join(parent_dir, self.MODEL_NAME, 'frozen_inference_graph.pb')
        self.PATH_TO_LABELS = os.path.join(parent_dir, 'data', 'mscoco_label_map.pbtxt')
        self.NUM_CLASSES = 90
        
        # 检查模型文件是否存在
        if not os.path.exists(self.PATH_TO_CKPT):
            raise FileNotFoundError(
                f"模型文件不存在: {self.PATH_TO_CKPT}\n"
                f"请确保已下载 {self.MODEL_NAME} 并解压到项目根目录"
            )
        
        # 加载标签映射
        label_map = label_map_util.load_labelmap(self.PATH_TO_LABELS)
        categories = label_map_util.convert_label_map_to_categories(
            label_map, 
            max_num_classes=self.NUM_CLASSES, 
            use_display_name=True
        )
        self.category_index = label_map_util.create_category_index(categories)
        
        # 加载 TensorFlow 模型
        self.detection_graph = tf.Graph()
        with self.detection_graph.as_default():
            od_graph_def = tf.compat.v1.GraphDef()
            with tf.io.gfile.GFile(self.PATH_TO_CKPT, 'rb') as fid:
                serialized_graph = fid.read()
                od_graph_def.ParseFromString(serialized_graph)
                tf.import_graph_def(od_graph_def, name='')
        
        # 创建 TensorFlow 会话
        self.sess = tf.compat.v1.Session(graph=self.detection_graph)
        
        # 获取张量引用
        self.image_tensor = self.detection_graph.get_tensor_by_name('image_tensor:0')
        self.detection_boxes = self.detection_graph.get_tensor_by_name('detection_boxes:0')
        self.detection_scores = self.detection_graph.get_tensor_by_name('detection_scores:0')
        self.detection_classes = self.detection_graph.get_tensor_by_name('detection_classes:0')
        self.num_detections = self.detection_graph.get_tensor_by_name('num_detections:0')
        
        print("✅ 物体检测模型加载完成")
    
    def detect(self, image, min_score_threshold=0.5):
        """
        检测图片中的物体
        
        Args:
            image: OpenCV 格式的图片 (numpy.ndarray)
            min_score_threshold: 最小置信度阈值 (0-1)
            
        Returns:
            dict: {
                'objects': [
                    {
                        'name': 物体名称,
                        'confidence': 置信度,
                        'bbox': [ymin, xmin, ymax, xmax],  # 归一化坐标 0-1
                        'distance': 距离估计值
                    },
                    ...
                ],
                'warnings': [警告信息列表]
            }
        """
        # 扩展维度 (TensorFlow 需要 [1, H, W, 3] 格式)
        image_np_expanded = np.expand_dims(image, axis=0)
        
        # 执行检测
        (boxes, scores, classes, num_detections) = self.sess.run(
            [self.detection_boxes, self.detection_scores, 
             self.detection_classes, self.num_detections],
            feed_dict={self.image_tensor: image_np_expanded}
        )
        
        # 处理检测结果
        boxes = np.squeeze(boxes)
        scores = np.squeeze(scores)
        classes = np.squeeze(classes).astype(np.int32)
        
        objects = []
        warnings = []
        
        for i in range(int(num_detections[0])):
            if scores[i] >= min_score_threshold:
                class_id = classes[i]
                class_name = self.category_index.get(class_id, {}).get('name', 'Unknown')
                
                # 边界框 [ymin, xmin, ymax, xmax]
                bbox = boxes[i].tolist()
                
                # 距离估计（基于边界框大小）
                box_height = bbox[2] - bbox[0]  # ymax - ymin
                box_width = bbox[3] - bbox[1]   # xmax - xmin
                distance = round(((1 - max(box_width, box_height)) ** 4), 2)
                
                # 中心点位置
                mid_x = (bbox[1] + bbox[3]) / 2
                mid_y = (bbox[0] + bbox[2]) / 2
                
                obj = {
                    'name': class_name,
                    'confidence': float(scores[i]),
                    'bbox': bbox,
                    'distance': distance,
                    'center_x': mid_x,
                    'center_y': mid_y
                }
                objects.append(obj)
                
                # 生成警告（车辆、人等危险物体）
                danger_classes = {
                    1: 'person',     # 人
                    3: 'car',        # 汽车
                    6: 'bus',        # 公交车
                    8: 'truck'       # 卡车
                }
                
                if class_id in danger_classes and distance <= 0.5 and 0.3 < mid_x < 0.7:
                    warning = f"⚠️ 警告: {class_name} 距离过近！(距离: {distance})"
                    warnings.append(warning)
        
        return {
            'objects': objects,
            'warnings': warnings
        }
    
    def __del__(self):
        """释放 TensorFlow 会话"""
        if hasattr(self, 'sess'):
            self.sess.close()
