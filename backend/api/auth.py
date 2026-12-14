from fastapi import APIRouter, HTTPException, status
from backend.models.models import LoginRequest, LoginResponse, RegisterRequest, User
from backend.models.data_manager import UserManager
from backend.utils.auth import create_token
from backend.models.data_manager import get_formatted_time

auth_router = APIRouter(tags=["认证"])
formatted_time = get_formatted_time()

@auth_router.post("/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    """
    用户登录
    """
    user = UserManager.get_user_by_username(login_data.username)
    if not user or user.password != login_data.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    # 创建令牌
    token = create_token(user.username, user.id, user.role)
    
    return {
        "token": token,
        "user": user
    }

@auth_router.post("/register", response_model=User)
async def register(register_data: RegisterRequest):
    """
    用户注册
    """
    # 检查用户名是否已存在
    existing_user = UserManager.get_user_by_username(register_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 创建新用户
    new_user = User(
        id=UserManager.get_next_id(),
        username=register_data.username,
        password=register_data.password,
        name=register_data.name,
        role=register_data.role,
        time=formatted_time
    )
    
    # 保存用户
    if not UserManager.add_user(new_user):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册失败，请稍后重试"
        )
    
    return new_user