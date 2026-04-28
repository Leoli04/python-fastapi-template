"""
数据访问层
"""
from .base import BaseDao
from .demo_dao import DemoDao

__all__ = [
    "BaseDao",
    "DemoDao",
]
