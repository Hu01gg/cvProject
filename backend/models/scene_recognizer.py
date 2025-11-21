# -*- coding: utf-8 -*-
"""
场景识别模块 - PyTorch Places365
使用 ResNet18 预训练模型识别 365 种场景
"""
import torch
from torch.autograd import Variable as V
import torchvision.models as torch_models
from torchvision import transforms as trn
from torch.nn import functional as F
from PIL import Image
import cv2
import numpy as np
import os
import sys

parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class SceneRecognizer:
    """
    PyTorch 场景识别器
    识别 365 种场景（Places365 数据集）
    """
    
    def __init__(self):
        """初始化场景识别器，加载模型和类别"""
        print("🏠 正在加载 PyTorch 场景识别模型...")
        
        # 模型配置
        self.arch = 'resnet18'
        self.model_file = os.path.join(parent_dir, f'{self.arch}_places365.pth.tar')
        self.categories_file = os.path.join(parent_dir, 'categories_places365.txt')
        
        # 检查模型文件是否存在
        if not os.path.exists(self.model_file):
            raise FileNotFoundError(
                f"模型文件不存在: {self.model_file}\n"
                f"请从以下地址下载:\n"
                f"http://places2.csail.mit.edu/models_places365/{self.arch}_places365.pth.tar"
            )
        
        # 检查类别文件是否存在
        if not os.path.exists(self.categories_file):
            raise FileNotFoundError(
                f"类别文件不存在: {self.categories_file}\n"
                f"请从以下地址下载:\n"
                f"https://raw.githubusercontent.com/csailvision/places365/master/categories_places365.txt"
            )
        
        # 加载类别标签
        self.classes = []
        with open(self.categories_file) as f:
            for line in f:
                self.classes.append(line.strip().split(' ')[0][3:])  # 去掉 "/a/..." 前缀
        self.classes = tuple(self.classes)
        
        # 加载模型
        use_gpu = torch.cuda.is_available()
        print(f"   使用设备: {'GPU (CUDA)' if use_gpu else 'CPU'}")
        
        if use_gpu:
            checkpoint = torch.load(self.model_file)
        else:
            checkpoint = torch.load(self.model_file, map_location=torch.device('cpu'))
        
        # 创建模型架构
        self.model = torch_models.__dict__[self.arch](num_classes=365)
        
        # 加载权重
        if isinstance(checkpoint, dict):
            state_dict = {k.replace('module.', ''): v for k, v in checkpoint['state_dict'].items()}
            self.model.load_state_dict(state_dict)
        else:
            self.model = checkpoint
        
        self.model.eval()
        
        # 图像预处理
        self.transform = trn.Compose([
            trn.Resize((256, 256)),
            trn.CenterCrop(224),
            trn.ToTensor(),
            trn.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        ])
        
        print("✅ 场景识别模型加载完成")
    
    def generate_scene_description(self, scene_name, confidence, top_scenes):
        """
        生成场景描述
        
        Args:
            scene_name: 主场景名称（中文）
            confidence: 置信度
            top_scenes: 前几个场景列表
            
        Returns:
            str: 自然语言描述
        """
        # 场景类别映射到描述模板
        scene_templates = {
            # 室内场景
            '卧室': ['这是一个卧室', '您现在在卧室里', '这里是卧室环境'],
            '客厅': ['这是客厅', '您在客厅里', '这里是起居室'],
            '厨房': ['这是厨房', '您现在在厨房', '这里是烹饪区域'],
            '浴室': ['这是浴室', '您在浴室里', '这里是卫生间'],
            '办公室': ['这是办公室', '您在办公环境中', '这里是工作场所'],
            '教室': ['这是教室', '您在教室里', '这里是学习环境'],
            '图书馆': ['这是图书馆', '您在图书馆中', '这里是阅览室'],
            '餐厅': ['这是餐厅', '您在用餐区域', '这里是就餐场所'],
            '超市': ['这是超市', '您在超市里', '这里是购物场所'],
            '商店': ['这是商店', '您在店铺中', '这里是零售区域'],
            '走廊': ['这是走廊', '您在通道中', '这里是过道'],
            '楼梯': ['这是楼梯', '前方有台阶', '这里有阶梯'],
            
            # 室外场景
            '街道': ['这是街道', '您在马路上', '这里是城市道路'],
            '公园': ['这是公园', '您在公园里', '这里是户外绿地'],
            '广场': ['这是广场', '您在开放广场', '这里是公共空间'],
            '停车场': ['这是停车场', '您在停车区域', '这里是车辆停放处'],
            '建筑物': ['前方有建筑', '这里有建筑物', '周围是建筑环境'],
            '花园': ['这是花园', '您在园林中', '这里是绿化区域'],
            
            # 交通场景
            '地铁站': ['这是地铁站', '您在地铁站内', '这里是轨道交通站点'],
            '火车站': ['这是火车站', '您在候车区域', '这里是铁路车站'],
            '机场': ['这是机场', '您在机场航站楼', '这里是航空港'],
            '公交站': ['这是公交站', '您在公交车站', '这里是公交站点'],
            
            # 自然场景
            '森林': ['这是森林', '您在树林中', '周围是自然林地'],
            '海滩': ['这是海滩', '您在海边', '这里是沙滩'],
            '山地': ['这是山区', '您在山地环境', '周围是山峦'],
            '田野': ['这是田野', '您在开阔地带', '周围是农田'],
        }
        
        # 置信度描述
        if confidence > 0.8:
            confidence_desc = '非常确定'
        elif confidence > 0.6:
            confidence_desc = '比较确定'
        elif confidence > 0.4:
            confidence_desc = '可能'
        else:
            confidence_desc = '也许'
        
        # 选择描述模板
        import random
        if scene_name in scene_templates:
            base_desc = random.choice(scene_templates[scene_name])
        else:
            base_desc = f'这里看起来像是{scene_name}'
        
        # 构建完整描述
        description = base_desc
        
        # 如果有次要场景且置信度较高，添加补充信息
        if len(top_scenes) > 1 and top_scenes[1]['confidence'] > 0.2:
            secondary_scene = top_scenes[1]['name_zh']
            if secondary_scene != scene_name and confidence < 0.7:
                description += f'，也可能是{secondary_scene}'
        
        return description
    
    def recognize(self, image, top_k=5):
        """
        识别图片中的场景
        
        Args:
            image: PIL Image (RGB) 或 OpenCV (numpy.ndarray, BGR)
            top_k: 返回前 K 个最可能的场景
            
        Returns:
            dict: {
                'scenes': [场景列表],
                'main_scene': 主场景名称
            }
        """
        # 转换为 PIL Image
        if isinstance(image, np.ndarray):
            # OpenCV (BGR) 转 PIL (RGB)
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(image_rgb)
        else:
            # 已经是 PIL Image
            pil_image = image
        
        # 预处理
        input_img = V(self.transform(pil_image).unsqueeze(0))
        
        # 推理
        with torch.no_grad():
            logit = self.model.forward(input_img)
            h_x = F.softmax(logit, 1).data.squeeze()
        
        # 获取 top_k 结果
        probs, idx = h_x.sort(0, True)
        
        # 简单的中文映射（常见场景）
        scene_translation = {
            'office': '办公室',
            'bedroom': '卧室',
            'living_room': '客厅',
            'kitchen': '厨房',
            'bathroom': '浴室',
            'dining_room': '餐厅',
            'classroom': '教室',
            'corridor': '走廊',
            'staircase': '楼梯',
            'elevator': '电梯',
            'street': '街道',
            'park': '公园',
            'restaurant': '餐厅',
            'shop': '商店',
            'market': '市场',
            'library': '图书馆',
            'hospital': '医院',
            'parking_lot': '停车场',
            'garage': '车库',
            'garden': '花园',
            'forest': '森林',
            'mountain': '山',
            'beach': '海滩',
            'lake': '湖',
            'building': '建筑物',
            'bridge': '桥',
            'station': '车站',
            'airport': '机场',
            'gym': '健身房',
            'playground': '操场',
            'cafeteria': '食堂',
            'conference_room': '会议室',
            'lobby': '大厅',
            'kennel': '犬舍',
            'outdoor': '户外',
            'veterinarians_office': '兽医诊所',
            'pet_shop': '宠物店',
            'stable': '马厩',
            'corral': '畜栏',
            'indoor': '室内'
        }
        
        # 翻译场景名（尝试匹配关键词）
        def translate_scene(scene_name):
            # 移除/后的部分，只保留主要场景
            main_part = scene_name.split('/')[0].lower()
            
            # 直接匹配
            if main_part in scene_translation:
                return scene_translation[main_part]
            
            # 模糊匹配（包含关键词）
            for key, value in scene_translation.items():
                if key in scene_name.lower():
                    return value
            
            # 无翻译则返回原名（格式化）
            return scene_name.replace('_', ' ').replace('/', ' - ').title()
        
        top_scenes = []
        for i in range(min(top_k, len(self.classes))):
            scene_en = self.classes[idx[i]]
            scene = {
                'name_zh': translate_scene(scene_en),  # 中文名
                'name': translate_scene(scene_en),  # 中文名（兼容）
                'name_en': scene_en,  # 英文名
                'confidence': float(probs[i]),
                'rank': i + 1
            }
            top_scenes.append(scene)
        
        # 主场景是概率最高的
        main_scene = self.classes[idx[0]]
        main_scene_cn = translate_scene(main_scene)
        main_confidence = float(probs[0])
        
        # 生成场景描述
        scene_description = self.generate_scene_description(
            main_scene_cn, 
            main_confidence, 
            top_scenes
        )
        
        return {
            'scenes': top_scenes,
            'main_scene': main_scene_cn,  # 返回中文
            'main_scene_en': main_scene,  # 保留英文
            'confidence': main_confidence,
            'description': scene_description  # 新增：自然语言描述
        }
