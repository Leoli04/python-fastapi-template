"""
示例API
提供示例相关的HTTP接口
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from config.database import get_db
from schemas.demo import (
    DemoCreate,
    DemoUpdate,
    DemoResponse,
    DemoListResponse,
)
from schemas.common import PageParams, PageResponse
from services.demo_service import DemoService
from core.response import SuccessResponse, ErrorResponse, ResponseModel
from core.log import logger


router = APIRouter()
demo_service = DemoService()


@router.get(
    "",
    response_model=SuccessResponse,
    summary="获取示例列表",
    description="分页获取示例列表，支持关键词搜索"
)
async def get_demo_list(
    keyword: Optional[str] = Query(default=None, description="搜索关键词"),
    page: int = Query(default=1, ge=1, description="页码"),
    page_size: int = Query(default=10, ge=1, le=100, description="每页条数"),
    db: Session = Depends(get_db)
):
    """
    获取示例列表
    
    - 支持关键词搜索
    - 支持分页
    """
    logger.info(f"获取示例列表: keyword={keyword}, page={page}, page_size={page_size}")
    
    items, total = demo_service.search_demo(
        db=db,
        keyword=keyword,
        page=page,
        page_size=page_size
    )
    
    # 转换为响应格式
    demo_responses = [DemoResponse.model_validate(item) for item in items]
    
    page_response = PageResponse.create(
        items=demo_responses,
        total=total,
        page=page,
        page_size=page_size
    )
    
    return SuccessResponse.success(
        data=page_response.model_dump(),
        message="查询成功"
    )


@router.get(
    "/{demo_id}",
    response_model=SuccessResponse,
    summary="获取示例详情",
    description="根据ID获取示例详情"
)
async def get_demo(
    demo_id: int,
    db: Session = Depends(get_db)
):
    """
    获取示例详情
    
    - 根据ID获取示例详情
    """
    logger.info(f"获取示例详情: demo_id={demo_id}")
    
    demo = demo_service.get_demo(db, demo_id)
    demo_response = DemoResponse.model_validate(demo)
    
    return SuccessResponse.success(
        data=demo_response.model_dump(),
        message="查询成功"
    )


@router.post(
    "",
    response_model=SuccessResponse,
    status_code=201,
    summary="创建示例",
    description="创建新的示例"
)
async def create_demo(
    demo_data: DemoCreate,
    db: Session = Depends(get_db)
):
    """
    创建示例
    
    - 名称不能重复
    """
    logger.info(f"创建示例: {demo_data.name}")
    
    demo = demo_service.create_demo(db, demo_data)
    demo_response = DemoResponse.model_validate(demo)
    
    return SuccessResponse.success(
        data=demo_response.model_dump(),
        message="创建成功"
    )


@router.put(
    "/{demo_id}",
    response_model=SuccessResponse,
    summary="更新示例",
    description="根据ID更新示例"
)
async def update_demo(
    demo_id: int,
    demo_data: DemoUpdate,
    db: Session = Depends(get_db)
):
    """
    更新示例
    
    - 部分更新，只更新传入的字段
    - 名称不能与其他示例重复
    """
    logger.info(f"更新示例: demo_id={demo_id}")
    
    demo = demo_service.update_demo(db, demo_id, demo_data)
    demo_response = DemoResponse.model_validate(demo)
    
    return SuccessResponse.success(
        data=demo_response.model_dump(),
        message="更新成功"
    )


@router.delete(
    "/{demo_id}",
    response_model=SuccessResponse,
    summary="删除示例",
    description="根据ID删除示例"
)
async def delete_demo(
    demo_id: int,
    db: Session = Depends(get_db)
):
    """
    删除示例
    
    - 根据ID删除示例
    """
    logger.info(f"删除示例: demo_id={demo_id}")
    
    demo_service.delete_demo(db, demo_id)
    
    return SuccessResponse.success(
        data=None,
        message="删除成功"
    )


@router.post(
    "/{demo_id}/enable",
    response_model=SuccessResponse,
    summary="启用示例",
    description="启用指定的示例"
)
async def enable_demo(
    demo_id: int,
    db: Session = Depends(get_db)
):
    """
    启用示例
    
    - 将示例状态设置为正常
    """
    logger.info(f"启用示例: demo_id={demo_id}")
    
    demo = demo_service.enable_demo(db, demo_id)
    demo_response = DemoResponse.model_validate(demo)
    
    return SuccessResponse.success(
        data=demo_response.model_dump(),
        message="启用成功"
    )


@router.post(
    "/{demo_id}/disable",
    response_model=SuccessResponse,
    summary="禁用示例",
    description="禁用指定的示例"
)
async def disable_demo(
    demo_id: int,
    db: Session = Depends(get_db)
):
    """
    禁用示例
    
    - 将示例状态设置为禁用
    """
    logger.info(f"禁用示例: demo_id={demo_id}")
    
    demo = demo_service.disable_demo(db, demo_id)
    demo_response = DemoResponse.model_validate(demo)
    
    return SuccessResponse.success(
        data=demo_response.model_dump(),
        message="禁用成功"
    )
