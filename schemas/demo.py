"""
示例Schema定义（DTO/VO层）

对应 Java 概念:
- DemoBase/DemoCreate/DemoUpdate -> DTO (Data Transfer Object)
- DemoResponse -> VO (Value Object)
- DemoListResponse -> 分页VO

与 models/demo.py 的区别:
- models/ 是 ORM 模型，对应数据库表结构
- schemas/ 是数据传输模型，对应 API 请求/响应格式
"""
from typing import Optional
from datetime import datetime

from pydantic import Field, ConfigDict

from .common import BaseSchema, PageParams, PageResponse


class DemoBase(BaseSchema):
    """示例基础Schema（DTO/VO共用部分）"""
    name: str = Field(..., min_length=1, max_length=100, description="名称")
    description: Optional[str] = Field(default=None, max_length=500, description="描述")
    email: Optional[str] = Field(default=None, description="邮箱")
    phone: Optional[str] = Field(default=None, description="手机号")


class DemoCreate(DemoBase):
    """
    示例创建Schema（DTO）
    用于 POST 请求，定义创建时需要的字段
    """
    pass


class DemoUpdate(BaseSchema):
    """
    示例更新Schema（DTO）
    用于 PUT 请求，所有字段可选（partial update）
    """
    name: Optional[str] = Field(default=None, min_length=1, max_length=100, description="名称")
    description: Optional[str] = Field(default=None, max_length=500, description="描述")
    email: Optional[str] = Field(default=None, description="邮箱")
    phone: Optional[str] = Field(default=None, description="手机号")
    status: Optional[int] = Field(default=None, description="状态")


class DemoResponse(DemoBase):
    """
    示例响应Schema（VO）
    用于 API 响应，包含完整字段包括ID和时间戳
    """
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(description="主键ID")
    status: int = Field(description="状态: 1-正常, 0-禁用")
    created_at: Optional[datetime] = Field(default=None, description="创建时间")
    updated_at: Optional[datetime] = Field(default=None, description="更新时间")


class DemoListResponse(PageResponse[DemoResponse]):
    """
    示例列表响应Schema（分页VO）
    用于列表查询响应
    """
    pass
