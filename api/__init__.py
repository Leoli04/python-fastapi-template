"""
API层
"""
from fastapi import APIRouter

from .v1 import demo as demo_router

# API v1 路由
api_v1_router = APIRouter(prefix="/api/v1")

# 注册子路由
api_v1_router.include_router(demo_router.router, prefix="/demos", tags=["示例管理"])

__all__ = ["api_v1_router"]
