"""
数据库配置
提供SQLAlchemy数据库连接管理

注意：此处使用 FastAPI 的 Depends 依赖注入机制
这与 Java Spring Boot 的 @Autowired 注解在本质上完全相同：
- Java: AOP 拦截 + 构造函数注入
- Python: 装饰器模式 + 函数参数注入

框架底层都是 IoC（控制反转）容器管理依赖生命周期
"""
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker, declarative_base
from sqlalchemy.pool import QueuePool

from .settings import settings


# 创建同步数据库引擎
engine = create_engine(
    settings.db_url,
    poolclass=QueuePool,
    pool_size=settings.db_pool_size,
    max_overflow=settings.db_max_overflow,
    pool_pre_ping=True,  # 连接前ping一下
    pool_recycle=3600,   # 一小时回收连接
    echo=settings.db_echo,
)

# 创建Session工厂
DatabaseSession = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# 创建ORM基类
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    获取数据库会话的依赖注入函数
    
    用法:
        @app.get("/users")
        def get_users(db: Session = Depends(get_db)):
            ...
    """
    db = DatabaseSession()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_context() -> Generator[Session, None, None]:
    """
    获取数据库会话的上下文管理器
    适用于非 FastAPI 场景（如脚本、定时任务）
    
    用法:
        with get_db_context() as db:
            db.query(User).all()
    """
    db = DatabaseSession()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


class DatabaseManager:
    """数据库会话管理器"""
    
    @staticmethod
    def get_session() -> Session:
        """
        获取新的数据库会话
        注意：使用后需要手动关闭
        
        建议使用 Depends(get_db) 或 get_db_context()
        """
        return DatabaseSession()


# SQL执行前日志钩子（可选，用于调试）
@event.listens_for(engine, "before_cursor_execute")
def receive_before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    """打印SQL语句"""
    if settings.app_debug:
        print(f"\n{'='*60}")
        print(f"SQL: {statement}")
        if parameters:
            print(f"Parameters: {parameters}")
        print(f"{'='*60}\n")
