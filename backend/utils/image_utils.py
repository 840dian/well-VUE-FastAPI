import os
import shutil
import time
import random
from fastapi import UploadFile
from typing import Tuple, Dict, Any, List
from datetime import datetime

# 图片保存目录
IMAGE_DIR = "static/img"

async def save_image(file: UploadFile) -> Tuple[str, str]:
    """
    保存上传的图片文件
    
    参数:
        file: 上传的文件
        
    返回:
        (保存的文件名, 文件URL)
    """
    # 确保目录存在
    os.makedirs(IMAGE_DIR, exist_ok=True)
    
    # 创建时间戳子目录
    sub_dir = datetime.now().strftime("%Y-%m-%d")
    timestamp1 = datetime.now().strftime("%Y-%m-%d-%H-%M-%S-%f")
    full_dir = os.path.join(IMAGE_DIR, sub_dir)
    os.makedirs(full_dir, exist_ok=True)
    
    # 保存文件
    file_name = f"{timestamp1}.jpg"
    file_path = os.path.join(full_dir, file_name)
    
    # 写入文件
    with open(file_path, "wb") as f:
        contents = await file.read()
        f.write(contents)
    
    # 返回文件名和URL（只使用相对路径）
    file_url = f"/static/img/{sub_dir}/{file_name}"
    return file_url

def predict_well_risk(image_path: str) -> Dict[str, Any]:
    """
    模拟井盖风险预测
    
    参数:
        image_path: 图片路径
        
    返回:
        预测结果字典
    """
    # 随机生成预测结果
    categories = [
        {"id": 0, "name": "正常", "description": "井盖状态良好，无异常"},
        {"id": 1, "name": "井盖破损", "description": "井盖出现破裂或损坏，需要维修"},
        {"id": 2, "name": "井盖未盖", "description": "井盖未完全覆盖井口，存在安全隐患"},
        {"id": 3, "name": "井圈问题", "description": "井圈松动或损坏，可能导致井盖不稳"},
        {"id": 4, "name": "井盖缺失", "description": "井盖完全缺失，急需更换"}
    ]
    
    # 随机选择一个类别，概率略微倾向于类别1-4
    weights = [0.3, 0.2, 0.2, 0.2, 0.1]  # 正常的概率为30%，其他类别各占一定比例
    category_id = random.choices(range(5), weights=weights)[0]
    category = categories[category_id]
    
    # 生成随机概率值
    probability = round(random.uniform(0.7, 0.99), 2)
    
    return {
        "category_id": category_id,
        "category_name": category["name"],
        "description": category["description"],
        "probability": probability
    } 