"""
基础Service类
提供通用的业务逻辑处理方法
"""
from typing import Any, Generic, List, Optional, Type, TypeVar

from sqlalchemy.orm import Session

from dao.base import BaseDao
from schemas.common import PageParams


ModelType = TypeVar("ModelType")
DaoType = TypeVar("DaoType")


class BaseService(Generic[ModelType, DaoType]):
    """
    基础Service类
    
    提供通用的业务逻辑处理方法，所有具体Service应继承此类
    
    用法:
        class UserService(BaseService[User, UserDao]):
            def __init__(self):
                self.dao = UserDao()
    """
    
    dao: Optional[DaoType] = None
    
    def __init__(self):
        if self.dao is None:
            raise ValueError("dao must be initialized in subclass")
    
    def get_by_id(self, db: Session, id: int) -> Optional[ModelType]:
        """
        根据ID获取记录
        
        Args:
            db: 数据库会话
            id: 主键ID
        
        Returns:
            模型实例或None
        """
        return self.dao.get_by_id(db, id)
    
    def get_one(self, db: Session, **kwargs) -> Optional[ModelType]:
        """
        根据条件获取单条记录
        
        Args:
            db: 数据库会话
            **kwargs: 查询条件
        
        Returns:
            模型实例或None
        """
        return self.dao.get_one(db, **kwargs)
    
    def get_all(self, db: Session, **kwargs) -> List[ModelType]:
        """
        根据条件获取所有记录
        
        Args:
            db: 数据库会话
            **kwargs: 查询条件
        
        Returns:
            模型实例列表
        """
        return self.dao.get_all(db, **kwargs)
    
    def get_list(
        self,
        db: Session,
        page_params: Optional[PageParams] = None,
        order_by: Optional[List[str]] = None,
        **kwargs
    ) -> tuple[List[ModelType], int]:
        """
        获取分页列表
        
        Args:
            db: 数据库会话
            page_params: 分页参数
            order_by: 排序字段列表
            **kwargs: 查询条件
        
        Returns:
            (数据列表, 总数)
        """
        return self.dao.get_list(db, page_params, order_by, **kwargs)
    
    def create(self, db: Session, obj: ModelType) -> ModelType:
        """
        创建记录
        
        Args:
            db: 数据库会话
            obj: 模型实例
        
        Returns:
            创建的模型实例
        """
        return self.dao.create(db, obj)
    
    def update(self, db: Session, id: int, obj_dict: dict) -> Optional[ModelType]:
        """
        更新记录
        
        Args:
            db: 数据库会话
            id: 主键ID
            obj_dict: 要更新的字段字典
        
        Returns:
            更新后的模型实例或None
        """
        return self.dao.update(db, id, obj_dict)
    
    def delete(self, db: Session, id: int) -> bool:
        """
        删除记录
        
        Args:
            db: 数据库会话
            id: 主键ID
        
        Returns:
            是否删除成功
        """
        return self.dao.delete(db, id)
    
    def exists(self, db: Session, **kwargs) -> bool:
        """
        判断记录是否存在
        
        Args:
            db: 数据库会话
            **kwargs: 查询条件
        
        Returns:
            是否存在
        """
        return self.dao.exists(db, **kwargs)
    
    def count(self, db: Session, **kwargs) -> int:
        """
        统计数量
        
        Args:
            db: 数据库会话
            **kwargs: 查询条件
        
        Returns:
            数量
        """
        return self.dao.count(db, **kwargs)
    
    def paginate(
        self,
        db: Session,
        page: int = 1,
        page_size: int = 10,
        **kwargs
    ) -> tuple[List[ModelType], int]:
        """
        分页查询
        
        Args:
            db: 数据库会话
            page: 页码
            page_size: 每页条数
            **kwargs: 查询条件
        
        Returns:
            (数据列表, 总数)
        """
        return self.dao.paginate(db, page, page_size, **kwargs)
