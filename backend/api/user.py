from fastapi import APIRouter, HTTPException, status, Depends, Query
from backend.models.models import User, PaginationResponse
from backend.models.data_manager import UserManager
from backend.utils.auth import verify_token, is_admin
from typing import List, Optional
from pydantic import BaseModel

user_router = APIRouter(tags=["用户管理"])

# 请求模型
class CreateUserRequest(BaseModel):
    username: str
    password: str
    name: str
    role: int = 0  # 默认为普通用户

class UpdateUserRequest(BaseModel):
    name: Optional[str] = None
    role: Optional[int] = None

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str

# 获取用户列表（分页）
@user_router.get("/users", response_model=PaginationResponse)
async def get_users(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    token_data: dict = Depends(is_admin)
):
    """
    获取用户列表（需要管理员权限）
    """
    users = UserManager.get_all_users()
    total = len(users)
    start_idx = (page - 1) * size
    end_idx = start_idx + size
    
    return {
        "total": total,
        "items": [user.dict() for user in users[start_idx:end_idx]],
        "page": page,
        "size": size
    }

# 获取用户详情
@user_router.get("/users/{user_id}", response_model=User)
async def get_user(
    user_id: int,
    token_data: dict = Depends(is_admin)
):
    """
    获取用户详情（需要管理员权限）
    """
    user = UserManager.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID为{user_id}的用户不存在"
        )
    return user

# 创建用户
@user_router.post("/users", response_model=User)
async def create_user(
    user_data: CreateUserRequest,
    token_data: dict = Depends(is_admin)
):
    """
    创建新用户（需要管理员权限）
    """
    # 检查用户名是否已存在
    if UserManager.get_user_by_username(user_data.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 创建用户
    user = User(
        id=UserManager.get_next_id(),
        username=user_data.username,
        password=user_data.password,  # 实际应用中应该加密存储
        name=user_data.name,
        role=user_data.role,
    )
    
    # 保存用户
    if not UserManager.add_user(user):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建用户失败"
        )
    
    return user

# 更新用户信息
@user_router.put("/users/{user_id}", response_model=User)
async def update_user(
    user_id: int,
    user_data: UpdateUserRequest,
    token_data: dict = Depends(is_admin)
):
    """
    更新用户信息（需要管理员权限）
    """
    # 检查用户是否存在
    user = UserManager.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID为{user_id}的用户不存在"
        )
    
    # 更新字段
    if user_data.name is not None:
        user.name = user_data.name
    if user_data.role is not None:
        user.role = user_data.role
    
    # 保存更新
    if not UserManager.update_user(user):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新用户信息失败"
        )
    
    return user

# 修改密码
@user_router.put("/users/{user_id}/password")
async def change_password(
    user_id: int,
    password_data: ChangePasswordRequest,
    token_data: dict = Depends(is_admin)
):
    """
    修改用户密码（需要管理员权限）
    """
    # 检查用户是否存在
    user = UserManager.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID为{user_id}的用户不存在"
        )
    
    # 验证旧密码
    if user.password != password_data.old_password:  # 实际应用中应该使用加密比较
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="旧密码错误"
        )
    
    # 更新密码
    user.password = password_data.new_password  # 实际应用中应该加密存储
    
    # 保存更新
    if not UserManager.update_user(user):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="修改密码失败"
        )
    
    return {"message": "密码修改成功"}

# 删除用户
@user_router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    token_data: dict = Depends(is_admin)
):
    """
    删除用户（需要管理员权限）
    """
    # 检查用户是否存在
    user = UserManager.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID为{user_id}的用户不存在"
        )
    
    # 删除用户
    if not UserManager.delete_user(user_id):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除用户失败"
        )
    
    return {"message": "删除成功"} 