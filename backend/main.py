from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import uvicorn
import os
from datetime import datetime
import time

from api.auth import auth_router
from api.well import well_router
from api.monitor import monitor_router
from api.user import user_router
from backend.utils.auth import verify_token

app = FastAPI(title="井盖隐患智能识别")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中应该限制具体的前端域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# 注册路由
app.include_router(auth_router, prefix="/api")
app.include_router(well_router, prefix="/api", dependencies=[Depends(verify_token)])
app.include_router(monitor_router, prefix="/api", dependencies=[Depends(verify_token)])
app.include_router(user_router, prefix="/api", dependencies=[Depends(verify_token)])

@app.get("/")
async def root():
    return {"message": "井盖隐患智能识别"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True) 