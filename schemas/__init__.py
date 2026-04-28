"""
数据模型层
用于定义请求和响应的数据结构
"""
from .common import BaseSchema, PageParams, PageResponse
from .demo import DemoCreate, DemoUpdate, DemoResponse, DemoListResponse

__all__ = [
    "BaseSchema",
    "PageParams",
    "PageResponse",
    "DemoCreate",
    "DemoUpdate",
    "DemoResponse",
    "DemoListResponse",
]
