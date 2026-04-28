"""
统一响应封装
提供标准的API响应格式，包含状态码、消息、数据等信息
"""
from typing import Any, Generic, Optional, TypeVar
from enum import Enum

from pydantic import BaseModel, Field
from pydantic.generics import GenericModel


T = TypeVar("T")


class ResponseCode(str, Enum):
    """响应码枚举"""
    SUCCESS = "00000"              # 成功
    BUSINESS_ERROR = "A00001"     # 业务错误
    VALIDATION_ERROR = "A00002"    # 参数校验错误
    NOT_FOUND = "A00003"          # 资源不存在
    UNAUTHORIZED = "A00004"       # 未授权
    FORBIDDEN = "A00005"          # 禁止访问
    INTERNAL_ERROR = "B00001"     # 内部服务器错误
    SYSTEM_ERROR = "B00002"       # 系统错误


class ApiResponse(GenericModel, Generic[T]):
    """
    统一API响应格式
    
    响应结构:
    {
        "code": "00000",
        "message": "success",
        "data": {...},
        "request_id": "uuid",
        "timestamp": 1234567890
    }
    """
    code: str = Field(default=ResponseCode.SUCCESS, description="响应码")
    message: str = Field(default="success", description="响应消息")
    data: Optional[T] = Field(default=None, description="响应数据")
    request_id: Optional[str] = Field(default=None, description="请求追踪ID")
    timestamp: int = Field(default_factory=lambda: int(__import__("time").time()), description="时间戳")
    
    class Config:
        json_schema_extra = {
            "example": {
                "code": "00000",
                "message": "success",
                "data": {"id": 1, "name": "test"},
                "request_id": "550e8400-e29b-41d4-a716-446655440000",
                "timestamp": 1234567890
            }
        }


class SuccessResponse(BaseModel):
    """成功响应"""
    code: str = Field(default=ResponseCode.SUCCESS, description="响应码")
    message: str = Field(default="success", description="响应消息")
    data: Optional[Any] = Field(default=None, description="响应数据")
    request_id: Optional[str] = Field(default=None, description="请求追踪ID")
    timestamp: int = Field(default_factory=lambda: int(__import__("time").time()), description="时间戳")
    
    @classmethod
    def ok(cls, data: Any = None, message: str = "success", request_id: str = None) -> "SuccessResponse":
        """创建成功响应"""
        return cls(
            code=ResponseCode.SUCCESS,
            message=message,
            data=data,
            request_id=request_id,
            timestamp=int(__import__("time").time())
        )
    
    @classmethod
    def success(cls, data: Any = None, message: str = "操作成功", request_id: str = None) -> "SuccessResponse":
        """创建成功响应（别名）"""
        return cls.ok(data=data, message=message, request_id=request_id)


class ErrorResponse(BaseModel):
    """错误响应"""
    code: str = Field(description="错误码")
    message: str = Field(description="错误消息")
    data: Optional[Any] = Field(default=None, description="错误详情")
    request_id: Optional[str] = Field(default=None, description="请求追踪ID")
    timestamp: int = Field(default_factory=lambda: int(__import__("time").time()), description="时间戳")
    
    @classmethod
    def fail(
        cls,
        code: str = ResponseCode.BUSINESS_ERROR,
        message: str = "操作失败",
        data: Any = None,
        request_id: str = None
    ) -> "ErrorResponse":
        """创建错误响应"""
        return cls(
            code=code,
            message=message,
            data=data,
            request_id=request_id,
            timestamp=int(__import__("time").time())
        )
    
    @classmethod
    def error(
        cls,
        code: str = ResponseCode.BUSINESS_ERROR,
        message: str = "操作失败",
        data: Any = None,
        request_id: str = None
    ) -> "ErrorResponse":
        """创建错误响应（别名）"""
        return cls.fail(code=code, message=message, data=data, request_id=request_id)


class PageResult(BaseModel, Generic[T]):
    """分页结果"""
    items: list[T] = Field(description="数据列表")
    total: int = Field(description="总数")
    page: int = Field(description="当前页码")
    page_size: int = Field(description="每页条数")
    total_pages: int = Field(description="总页数")
    
    @classmethod
    def create(
        cls,
        items: list[T],
        total: int,
        page: int,
        page_size: int
    ) -> "PageResult[T]":
        """创建分页结果"""
        total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        return cls(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )


class ResponseModel:
    """响应模型工厂"""
    
    @staticmethod
    def success(data: Any = None, message: str = "操作成功") -> dict:
        """返回成功响应"""
        return SuccessResponse.success(data=data, message=message).model_dump()
    
    @staticmethod
    def error(
        code: str = ResponseCode.BUSINESS_ERROR,
        message: str = "操作失败",
        data: Any = None
    ) -> dict:
        """返回错误响应"""
        return ErrorResponse.fail(code=code, message=message, data=data).model_dump()
    
    @staticmethod
    def page(
        items: list,
        total: int,
        page: int,
        page_size: int,
        message: str = "查询成功"
    ) -> dict:
        """返回分页响应"""
        page_result = PageResult.create(
            items=items,
            total=total,
            page=page,
            page_size=page_size
        )
        return SuccessResponse.success(data=page_result.model_dump(), message=message).model_dump()
