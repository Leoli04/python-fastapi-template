"""
示例服务
提供示例相关的业务逻辑处理
"""
from typing import Optional

from sqlalchemy.orm import Session

from .base import BaseService
from dao.demo_dao import DemoDao
from models.demo import Demo
from schemas.demo import DemoCreate, DemoUpdate
from schemas.common import PageParams
from core.exceptions import NotFoundException, BusinessException


class DemoService(BaseService[Demo, DemoDao]):
    """示例服务"""
    
    def __init__(self):
        self.dao = DemoDao()
        super().__init__()
    
    def get_demo(self, db: Session, id: int) -> Demo:
        """
        获取示例详情
        
        Args:
            db: 数据库会话
            id: 主键ID
        
        Returns:
            示例实例
        
        Raises:
            NotFoundException: 示例不存在
        """
        demo = self.dao.get_by_id(db, id)
        if not demo:
            raise NotFoundException(message=f"示例不存在, ID: {id}")
        return demo
    
    def create_demo(self, db: Session, demo_data: DemoCreate) -> Demo:
        """
        创建示例
        
        Args:
            db: 数据库会话
            demo_data: 创建数据
        
        Returns:
            创建的示例实例
        
        Raises:
            BusinessException: 示例已存在
        """
        # 检查名称是否已存在
        existing = self.dao.get_by_name(db, demo_data.name)
        if existing:
            raise BusinessException(message=f"示例名称已存在: {demo_data.name}")
        
        return self.dao.create_demo(db, demo_data)
    
    def update_demo(self, db: Session, id: int, demo_data: DemoUpdate) -> Demo:
        """
        更新示例
        
        Args:
            db: 数据库会话
            id: 主键ID
            demo_data: 更新数据
        
        Returns:
            更新后的示例实例
        
        Raises:
            NotFoundException: 示例不存在
            BusinessException: 示例名称已存在
        """
        # 检查示例是否存在
        existing = self.get_demo(db, id)
        
        # 如果更新了名称，检查是否与其他示例重名
        if demo_data.name and demo_data.name != existing.name:
            name_exists = self.dao.get_by_name(db, demo_data.name)
            if name_exists and name_exists.id != id:
                raise BusinessException(message=f"示例名称已存在: {demo_data.name}")
        
        return self.dao.update_demo(db, id, demo_data)
    
    def delete_demo(self, db: Session, id: int) -> bool:
        """
        删除示例
        
        Args:
            db: 数据库会话
            id: 主键ID
        
        Returns:
            是否删除成功
        
        Raises:
            NotFoundException: 示例不存在
        """
        # 检查示例是否存在
        self.get_demo(db, id)
        
        # 执行删除
        return self.dao.delete(db, id)
    
    def search_demo(
        self,
        db: Session,
        keyword: str = None,
        page: int = 1,
        page_size: int = 10
    ) -> tuple[list[Demo], int]:
        """
        搜索示例
        
        Args:
            db: 数据库会话
            keyword: 搜索关键词
            page: 页码
            page_size: 每页条数
        
        Returns:
            (数据列表, 总数)
        """
        page_params = PageParams(page=page, page_size=page_size)
        return self.dao.search(db, keyword=keyword, page_params=page_params)
    
    def enable_demo(self, db: Session, id: int) -> Demo:
        """
        启用示例
        
        Args:
            db: 数据库会话
            id: 主键ID
        
        Returns:
            更新后的示例实例
        """
        demo = self.get_demo(db, id)
        return self.update(db, id, {"status": 1})
    
    def disable_demo(self, db: Session, id: int) -> Demo:
        """
        禁用示例
        
        Args:
            db: 数据库会话
            id: 主键ID
        
        Returns:
            更新后的示例实例
        """
        demo = self.get_demo(db, id)
        return self.update(db, id, {"status": 0})
