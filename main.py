"""
FastAPI 应用入口
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from config.settings import settings
from core.log import logger, setup_logging
from core.exceptions import (
    BaseException,
    exception_handler,
    api_exception_handler,
    http_exception_handler,
)
from api import api_v1_router


# 初始化日志
setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    
    - 启动时执行: 创建数据库表
    - 关闭时执行: 清理资源
    """
    # 启动时
    logger.info(f"应用启动: {settings.app_name} v{settings.app_version}")
    
    yield
    
    # 关闭时
    logger.info("应用关闭")


# 创建FastAPI应用
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="""
    FastAPI Web后端模板
    
    ## 功能特性
    - 统一响应封装
    - 统一异常处理
    - 三层架构 (API - Service - DAO)
    - 分页支持
    - 日志追踪
    
    ## 技术栈
    - FastAPI
    - SQLAlchemy
    - Pydantic
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ==================== 中间件配置 ====================

# CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)


# ==================== 异常处理器 ====================

# 注册自定义业务异常处理器
app.add_exception_handler(BaseException, api_exception_handler)

# 注册HTTP异常处理器
app.add_exception_handler(StarletteHTTPException, http_exception_handler)

# 注册通用异常处理器
app.add_exception_handler(Exception, exception_handler)


# ==================== 请求追踪中间件 ====================

@app.middleware("http")
async def request_tracking_middleware(request: Request, call_next):
    """请求追踪中间件"""
    import uuid
    
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    request.state.request_id = request_id
    
    logger.info(
        f"请求开始: {request.method} {request.url.path}",
        extra={
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "client_ip": request.client.host if request.client else None,
        }
    )
    
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    
    return response


# ==================== 路由注册 ====================

# 注册API路由
app.include_router(api_v1_router)


# ==================== 健康检查 ====================

@app.get("/", tags=["健康检查"])
async def root():
    """根路径"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version
    }


# ==================== 应用启动 ====================

if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"启动服务: http://{settings.host}:{settings.port}")
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.app_debug,
        log_level=settings.log_level.lower(),
    )
