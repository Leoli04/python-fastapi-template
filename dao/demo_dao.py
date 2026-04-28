"""
示例DAO
提供示例表的数据库操作
"""
from typing import Optional

from sqlalchemy import or_
from sqlalchemy.orm import Session

from .base import BaseDao
from models.demo import Demo
from schemas.demo import DemoCreate, DemoUpdate
from schemas.common import PageParams


class DemoDao(BaseDao[Demo]):
    """示例DAO"""
    
    def __init__(self):
        super().__init__(Demo)
    
    def get_by_id(self, db: Session, id: int) -> Optional[Demo]:
        """根据ID获取示例"""
        return db.query(Demo).filter(Demo.id == id, Demo.status == 1).first()
    
    def get_by_name(self, db: Session, name: str) -> Optional[Demo]:
        """根据名称获取示例"""
        return db.query(Demo).filter(Demo.name == name, Demo.status == 1).first()
    
    def search(
        self,
        db: Session,
        keyword: str = None,
        page_params: PageParams = None,
    ) -> tuple[list[Demo], int]:
        """
        搜索示例
        
        Args:
            db: 数据库会话
            keyword: 搜索关键词
            page_params: 分页参数
        
        Returns:
            (数据列表, 总数)
        """
        query = db.query(Demo).filter(Demo.status == 1)
        
        # 添加关键词搜索
        if keyword:
            keyword_pattern = f"%{keyword}%"
            query = query.filter(
                or_(
                    Demo.name.ilike(keyword_pattern),
                    Demo.description.ilike(keyword_pattern)
                )
            )
        
        # 获取总数
        total = query.count()
        
        # 添加排序和分页
        query = query.order_by(Demo.id.desc())
        
        if page_params:
            query = query.offset(page_params.offset).limit(page_params.limit)
        
        return query.all(), total
    
    def create_demo(self, db: Session, demo_data: DemoCreate) -> Demo:
        """
        创建示例
        
        Args:
            db: 数据库会话
            demo_data: 创建数据
        
        Returns:
            创建的示例实例
        """
        demo = Demo(
            name=demo_data.name,
            description=demo_data.description,
            email=demo_data.email,
            phone=demo_data.phone,
            status=1
        )
        return self.create(db, demo)
    
    def update_demo(self, db: Session, id: int, demo_data: DemoUpdate) -> Optional[Demo]:
        """
        更新示例
        
        Args:
            db: 数据库会话
            id: 主键ID
            demo_data: 更新数据
        
        Returns:
            更新后的示例实例
        """
        update_dict = demo_data.model_dump(exclude_unset=True)
        return self.update(db, id, update_dict)
