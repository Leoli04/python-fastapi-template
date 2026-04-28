"""
统一异常处理
定义业务异常和系统异常，提供全局异常处理器
"""
import traceback
from typing import Any, Optional

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .response import ResponseCode, ErrorResponse
from .log import logger


class BaseException(Exception):
    """基础异常类"""
    
    def __init__(
        self,
        code: str = ResponseCode.BUSINESS_ERROR,
        message: str = "业务异常",
        data: Any = None,
        status_code: int = status.HTTP_400_BAD_REQUEST
    ):
        self.code = code
        self.message = message
        self.data = data
        self.status_code = status_code
        super().__init__(message)
    
    def to_response(self, request_id: str = None) -> ErrorResponse:
        """转换为错误响应"""
        return ErrorResponse(
            code=self.code,
            message=self.message,
            data=self.data,
            request_id=request_id
        )


class BusinessException(BaseException):
    """业务异常"""
    
    def __init__(
        self,
        message: str = "业务处理失败",
        code: str = ResponseCode.BUSINESS_ERROR,
        data: Any = None
    ):
        super().__init__(
            code=code,
            message=message,
            data=data,
            status_code=status.HTTP_400_BAD_REQUEST
        )


class ValidationException(BaseException):
    """参数校验异常"""
    
    def __init__(
        self,
        message: str = "参数校验失败",
        code: str = ResponseCode.VALIDATION_ERROR,
        data: Any = None
    ):
        super().__init__(
            code=code,
            message=message,
            data=data,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
        )


class NotFoundException(BaseException):
    """资源不存在异常"""
    
    def __init__(
        self,
        message: str = "资源不存在",
        code: str = ResponseCode.NOT_FOUND,
        data: Any = None
    ):
        super().__init__(
            code=code,
            message=message,
            data=data,
            status_code=status.HTTP_404_NOT_FOUND
        )


class UnauthorizedException(BaseException):
    """未授权异常"""
    
    def __init__(
        self,
        message: str = "未授权访问",
        code: str = ResponseCode.UNAUTHORIZED,
        data: Any = None
    ):
        super().__init__(
            code=code,
            message=message,
            data=data,
            status_code=status.HTTP_401_UNAUTHORIZED
        )


class ForbiddenException(BaseException):
    """禁止访问异常"""
    
    def __init__(
        self,
        message: str = "禁止访问",
        code: str = ResponseCode.FORBIDDEN,
        data: Any = None
    ):
        super().__init__(
            code=code,
            message=message,
            data=data,
            status_code=status.HTTP_403_FORBIDDEN
        )


class InternalServerException(BaseException):
    """内部服务器异常"""
    
    def __init__(
        self,
        message: str = "内部服务器错误",
        code: str = ResponseCode.INTERNAL_ERROR,
        data: Any = None
    ):
        super().__init__(
            code=code,
            message=message,
            data=data,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


class SystemException(BaseException):
    """系统异常"""
    
    def __init__(
        self,
        message: str = "系统异常",
        code: str = ResponseCode.SYSTEM_ERROR,
        data: Any = None
    ):
        super().__init__(
            code=code,
            message=message,
            data=data,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


async def exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    通用异常处理器
    """
    request_id = request.headers.get("X-Request-ID", "")
    
    logger.error(
        f"Unhandled exception: {str(exc)}",
        extra={
            "request_id": request_id,
            "path": str(request.url),
            "method": request.method,
            "traceback": traceback.format_exc()
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse.fail(
            code=ResponseCode.SYSTEM_ERROR,
            message="系统异常，请稍后重试",
            request_id=request_id
        ).model_dump()
    )


async def api_exception_handler(request: Request, exc: BaseException) -> JSONResponse:
    """
    自定义业务异常处理器
    """
    request_id = request.headers.get("X-Request-ID", "")
    
    logger.warning(
        f"Business exception: {exc.message}",
        extra={
            "request_id": request_id,
            "path": str(request.url),
            "method": request.method,
            "code": exc.code
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.to_response(request_id=request_id).model_dump()
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """
    HTTP异常处理器
    """
    request_id = request.headers.get("X-Request-ID", "")
    
    # 根据状态码映射错误码
    code_mapping = {
        400: ResponseCode.VALIDATION_ERROR,
        401: ResponseCode.UNAUTHORIZED,
        403: ResponseCode.FORBIDDEN,
        404: ResponseCode.NOT_FOUND,
        500: ResponseCode.INTERNAL_ERROR,
    }
    
    code = code_mapping.get(exc.status_code, ResponseCode.BUSINESS_ERROR)
    
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse.fail(
            code=code,
            message=exc.detail or "请求处理失败",
            request_id=request_id
        ).model_dump()
    )
