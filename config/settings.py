"""
应用配置管理
使用pydantic-settings进行配置管理，支持从.env文件读取配置
"""
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置类"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # ==================== 应用配置 ====================
    app_name: str = Field(default="FastAPI Template", description="应用名称")
    app_version: str = Field(default="1.0.0", description="应用版本")
    app_debug: bool = Field(default=True, description="调试模式")
    
    # ==================== 服务配置 ====================
    host: str = Field(default="0.0.0.0", description="服务地址")
    port: int = Field(default=8000, description="服务端口")
    
    # ==================== 数据库配置 ====================
    db_host: str = Field(default="localhost", description="数据库主机")
    db_port: int = Field(default=3306, description="数据库端口")
    db_user: str = Field(default="root", description="数据库用户名")
    db_password: str = Field(default="", description="数据库密码")
    db_name: str = Field(default="fastapi_template", description="数据库名称")
    db_pool_size: int = Field(default=10, description="连接池大小")
    db_max_overflow: int = Field(default=20, description="最大溢出连接数")
    db_echo: bool = Field(default=False, description="是否打印SQL语句")
    
    @property
    def db_url(self) -> str:
        """获取数据库连接URL"""
        return f"mysql+pymysql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
    
    @property
    def db_async_url(self) -> str:
        """获取异步数据库连接URL"""
        return f"mysql+aiomysql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
    
    # ==================== Redis配置 ====================
    redis_host: str = Field(default="localhost", description="Redis主机")
    redis_port: int = Field(default=6379, description="Redis端口")
    redis_db: int = Field(default=0, description="Redis数据库编号")
    redis_password: Optional[str] = Field(default=None, description="Redis密码")
    
    @property
    def redis_url(self) -> str:
        """获取Redis连接URL"""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
    
    # ==================== JWT配置 ====================
    jwt_secret_key: str = Field(default="dev-secret-key", description="JWT密钥")
    jwt_algorithm: str = Field(default="HS256", description="JWT算法")
    jwt_access_token_expire_minutes: int = Field(default=30, description="访问令牌过期时间(分钟)")
    
    # ==================== 日志配置 ====================
    log_level: str = Field(default="INFO", description="日志级别")
    log_format: str = Field(default="json", description="日志格式: json/text")
    
    # ==================== CORS配置 ====================
    cors_origins: list[str] = Field(
        default=["*"],
        description="允许的跨域来源"
    )
    cors_allow_credentials: bool = Field(default=True, description="是否允许携带凭证")
    cors_allow_methods: list[str] = Field(
        default=["*"],
        description="允许的HTTP方法"
    )
    cors_allow_headers: list[str] = Field(
        default=["*"],
        description="允许的HTTP头"
    )


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()


# 全局配置实例
settings = get_settings()
