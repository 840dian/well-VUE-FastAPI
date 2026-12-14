from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import time

# 生成格式化时间
def get_formatted_time() -> str:
    now = datetime.now()
    return now.strftime("%Y/%m/%d %H:%M:%S")

# 用户模型
class User(BaseModel):
    id: int
    time: str = Field(default_factory=get_formatted_time)  # 使用格式化时间
    username: str
    password: str
    role: int  # 1为管理员，0为普通用户
    name: str

# 井盖数据模型
class Well(BaseModel):
    id: int
    file_name: str
    category: int = 0  # 默认为0，表示正常
    time: str = Field(default_factory=get_formatted_time)
    user: int

# 监测记录模型
class Monitor(BaseModel):
    id: int
    time: str = Field(default_factory=get_formatted_time)
    position: str
    img: str
    category: int  # 隐患类型: 1-井盖破损, 2-井盖未盖, 3-井圈问题, 4-井盖缺失

# 登录请求模型
class LoginRequest(BaseModel):
    username: str
    password: str

# 登录响应模型
class LoginResponse(BaseModel):
    token: str
    user: User

# 注册请求模型
class RegisterRequest(BaseModel):
    username: str
    password: str
    name: str
    role: int = 0  # 默认为普通用户

# 通用分页响应模型
class PaginationResponse(BaseModel):
    total: int
    items: List[Any]
    page: int
    size: int

# 井盖预测请求模型
class PredictionRequest(BaseModel):
    image_id: int

# 井盖预测响应模型
class PredictionResponse(BaseModel):
    image_id: int
    category: int
    probability: float
    description: str

# 获取井盖类别的描述
def get_category_description(category: int) -> str:
    categories = {
        0: "正常",
        1: "井盖破损",
        2: "井盖未盖",
        3: "井圈问题",
        4: "井盖缺失"
    }
    return categories.get(category, "未知类型") 