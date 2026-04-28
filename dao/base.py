"""
基础DAO类
提供通用的数据库操作方法
"""
from typing import Any, Generic, List, Optional, Type, TypeVar

from sqlalchemy import func, select, update, delete
from sqlalchemy.orm import Session

from config.database import Base
from schemas.common import PageParams


ModelType = TypeVar("ModelType", bound=Base)


class BaseDao(Generic[ModelType]):
    """
    基础DAO类
    
    提供通用的CRUD操作方法，所有具体的DAO应继承此类
    
    用法:
        class UserDao(BaseDao[User]):
            def __init__(self):
                super().__init__(User)
    """
    
    def __init__(self, model: Type[ModelType]):
        """
        初始化DAO
        
        Args:
            model: ORM模型类
        """
        self.model = model
    
    def get_by_id(self, db: Session, id: int) -> Optional[ModelType]:
        """
        根据ID获取单条记录
        
        Args:
            db: 数据库会话
            id: 主键ID
        
        Returns:
            模型实例或None
        """
        return db.query(self.model).filter(self.model.id == id).first()
    
    def get_one(self, db: Session, **kwargs) -> Optional[ModelType]:
        """
        根据条件获取单条记录
        
        Args:
            db: 数据库会话
            **kwargs: 查询条件
        
        Returns:
            模型实例或None
        """
        query = db.query(self.model)
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return query.first()
    
    def get_all(self, db: Session, **kwargs) -> List[ModelType]:
        """
        根据条件获取所有匹配的记录
        
        Args:
            db: 数据库会话
            **kwargs: 查询条件
        
        Returns:
            模型实例列表
        """
        query = db.query(self.model)
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return query.all()
    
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
            order_by: 排序字段列表，如 ["-created_at", "id"]
            **kwargs: 查询条件
        
        Returns:
            (数据列表, 总数)
        """
        query = db.query(self.model)
        
        # 添加查询条件
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        
        # 获取总数
        total = query.count()
        
        # 添加排序
        if order_by:
            for field in order_by:
                if field.startswith("-"):
                    field_name = field[1:]
                    if hasattr(self.model, field_name):
                        query = query.order_by(getattr(self.model, field_name).desc())
                else:
                    if hasattr(self.model, field):
                        query = query.order_by(getattr(self.model, field).asc())
        else:
            # 默认按ID降序
            if hasattr(self.model, "id"):
                query = query.order_by(self.model.id.desc())
        
        # 添加分页
        if page_params:
            query = query.offset(page_params.offset).limit(page_params.limit)
        
        return query.all(), total
    
    def create(self, db: Session, obj: ModelType) -> ModelType:
        """
        创建记录
        
        Args:
            db: 数据库会话
            obj: 模型实例
        
        Returns:
            创建的模型实例
        """
        db.add(obj)
        db.flush()
        db.refresh(obj)
        return obj
    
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
        update_data = {k: v for k, v in obj_dict.items() if v is not None}
        if not update_data:
            return self.get_by_id(db, id)
        
        result = db.query(self.model).filter(self.model.id == id).update(update_data, synchronize_session=False)
        if result > 0:
            db.flush()
            return self.get_by_id(db, id)
        return None
    
    def delete(self, db: Session, id: int) -> bool:
        """
        删除记录
        
        Args:
            db: 数据库会话
            id: 主键ID
        
        Returns:
            是否删除成功
        """
        result = db.query(self.model).filter(self.model.id == id).delete(synchronize_session=False)
        return result > 0
    
    def exists(self, db: Session, **kwargs) -> bool:
        """
        判断记录是否存在
        
        Args:
            db: 数据库会话
            **kwargs: 查询条件
        
        Returns:
            是否存在
        """
        query = db.query(self.model)
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return db.query(query.exists()).scalar()
    
    def count(self, db: Session, **kwargs) -> int:
        """
        统计数量
        
        Args:
            db: 数据库会话
            **kwargs: 查询条件
        
        Returns:
            数量
        """
        query = db.query(self.model)
        for key, value in kwargs.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        return query.count()
    
    def bulk_create(self, db: Session, objs: List[ModelType]) -> List[ModelType]:
        """
        批量创建
        
        Args:
            db: 数据库会话
            objs: 模型实例列表
        
        Returns:
            创建的模型实例列表
        """
        db.add_all(objs)
        db.flush()
        for obj in objs:
            db.refresh(obj)
        return objs
    
    def paginate(
        self,
        db: Session,
        page: int = 1,
        page_size: int = 10,
        **kwargs
    ) -> tuple[List[ModelType], int]:
        """
        分页查询（简单封装）
        
        Args:
            db: 数据库会话
            page: 页码
            page_size: 每页条数
            **kwargs: 查询条件
        
        Returns:
            (数据列表, 总数)
        """
        page_params = PageParams(page=page, page_size=page_size)
        return self.get_list(db, page_params=page_params, **kwargs)
