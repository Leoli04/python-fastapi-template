"""
示例模型（Entity/DO层）

对应 Java 概念:
- Demo -> Entity / DO (Data Object)

与 schemas/demo.py 的区别:
- models/ 是 ORM 模型，对应数据库表结构
- schemas/ 是数据传输模型，对应 API 请求/响应格式

数据库表结构通过 Alembic 迁移工具管理
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime

from config.database import Base


class Demo(Base):
    """
    示例表 (Entity)
    
    对应数据库表: sys_demo
    
    注意：表结构的变更应通过 Alembic 迁移工具管理，不建议直接在代码中修改
    """
    
    __tablename__ = "sys_demo"
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment="主键ID")
    name = Column(String(100), nullable=False, comment="名称")
    description = Column(String(500), nullable=True, comment="描述")
    email = Column(String(100), nullable=True, comment="邮箱")
    phone = Column(String(20), nullable=True, comment="手机号")
    status = Column(Integer, default=1, comment="状态: 1-正常, 0-禁用")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    
    def __repr__(self):
        return f"<Demo(id={self.id}, name='{self.name}', status={self.status})>"
