from fastapi import APIRouter, HTTPException, status, Depends, Query, Request, UploadFile, File, Form
from backend.models.models import Monitor, PaginationResponse, get_category_description
from backend.models.data_manager import MonitorManager
from backend.utils.auth import verify_token, is_admin
from backend.utils.image_utils import save_image, predict_well_risk
from typing import List, Optional
import os
import time

monitor_router = APIRouter(tags=["井盖监测"])

@monitor_router.get("/monitors", response_model=PaginationResponse)
async def get_monitors(page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=100), token_data: dict = Depends(verify_token)):
    """
    获取井盖监测记录(分页)
    """
    result = MonitorManager.get_monitors_pagination(page, size)
    return result

@monitor_router.get("/monitors/{monitor_id}", response_model=Monitor)
async def get_monitor(monitor_id: int, token_data: dict = Depends(verify_token)):
    """
    获取井盖监测记录详情
    """
    monitor = MonitorManager.get_monitor_by_id(monitor_id)
    if not monitor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID为{monitor_id}的监测记录不存在"
        )
    return monitor

@monitor_router.post("/monitors", response_model=Monitor)
async def create_monitor(
    file: UploadFile = File(...),
    position: str = Form(...),
    token_data: dict = Depends(verify_token)
):
    """
    创建井盖监测记录
    """
    # 保存图片
    file_name = await save_image(file)
    
    # 使用模拟的预测模型
    prediction = predict_well_risk(file_name)
    category_id = prediction["category_id"]
    
    # 创建监测记录
    monitor = Monitor(
        id=MonitorManager.get_next_id(),
        position=position,
        img=file_name,
        category=category_id
    )
    
    # 保存数据
    if not MonitorManager.add_monitor(monitor):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建监测记录失败"
        )
    
    return monitor

@monitor_router.put("/monitors/{monitor_id}", response_model=Monitor)
async def update_monitor(
    monitor_id: int,
    position: Optional[str] = Form(None),
    category: Optional[int] = Form(None),
    token_data: dict = Depends(verify_token)
):
    """
    更新井盖监测记录
    """
    # 检查监测记录是否存在
    monitor = MonitorManager.get_monitor_by_id(monitor_id)
    if not monitor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID为{monitor_id}的监测记录不存在"
        )
    
    # 更新字段
    if position is not None:
        monitor.position = position
    if category is not None and 0 <= category <= 4:
        monitor.category = category
    
    # 保存更新
    if not MonitorManager.update_monitor(monitor):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新监测记录失败"
        )
    
    return monitor

@monitor_router.delete("/monitors/{monitor_id}")
async def delete_monitor(monitor_id: int, token_data: dict = Depends(is_admin)):
    """
    删除井盖监测记录（需要管理员权限）
    """
    # 检查监测记录是否存在
    monitor = MonitorManager.get_monitor_by_id(monitor_id)
    if not monitor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID为{monitor_id}的监测记录不存在"
        )
    
    # 删除数据
    if not MonitorManager.delete_monitor(monitor_id):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除监测记录失败"
        )
    
    return {"message": "删除成功"}


    """
    获取井盖监测统计数据
    """
    monitors = MonitorManager.get_all_monitors()
    
    # 统计各类别数量
    categories = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}
    for monitor in monitors:
        if monitor.category in categories:
            categories[monitor.category] += 1
    
    # 格式化统计结果
    result = []
    for category_id, count in categories.items():
        if category_id > 0:  # 只返回有问题的类别
            result.append({
                "category_id": category_id,
                "category_name": get_category_description(category_id),
                "count": count
            })
    
    return {
        "total": len(monitors),
        "normal_count": categories[0],
        "issue_count": sum(count for category_id, count in categories.items() if category_id > 0),
        "categories": result
    }

@monitor_router.post("/upload", response_model=dict)
async def upload_image(
    file: UploadFile = File(...),
    token_data: dict = Depends(verify_token)
):
    """
    上传图片进行井盖预测
    """
    # 保存图片
    file_name = await save_image(file)
    
    # 使用模拟的预测模型
    prediction = predict_well_risk(file_name)
    
    return {
        "file_name": file_name,
        "prediction": {
            "category_id": prediction["category_id"],
            "category_name": prediction["category_name"],
            "description": prediction["description"],
            "probability": prediction["probability"]
        }
    } 