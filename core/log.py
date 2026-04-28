"""
日志配置
提供结构化日志输出，支持JSON和TEXT两种格式
"""
import sys
import logging
from datetime import datetime
from typing import Optional

from config.settings import settings


class JsonFormatter(logging.Formatter):
    """JSON日志格式化器"""
    
    def __init__(self):
        super().__init__()
    
    def format(self, record: logging.LogRecord) -> str:
        import json
        from uuid import uuid4
        
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # 添加额外字段
        if hasattr(record, "request_id"):
            log_data["request_id"] = record.request_id
        
        if hasattr(record, "user_id"):
            log_data["user_id"] = record.user_id
        
        # 添加异常信息
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        # 添加额外数据
        if hasattr(record, "extra_data"):
            log_data["data"] = record.extra_data
        
        return json.dumps(log_data, ensure_ascii=False)


class TextFormatter(logging.Formatter):
    """文本日志格式化器"""
    
    def __init__(self):
        super().__init__(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s:%(module)s:%(funcName)s:%(lineno)d | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )


def setup_logging() -> None:
    """设置日志配置"""
    # 获取根日志器
    root_logger = logging.getLogger()
    
    # 设置日志级别
    log_level = getattr(logging, settings.log_level.upper(), logging.INFO)
    root_logger.setLevel(log_level)
    
    # 清除现有处理器
    root_logger.handlers.clear()
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    
    # 设置格式化器
    if settings.log_format.lower() == "json":
        formatter = JsonFormatter()
    else:
        formatter = TextFormatter()
    
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # 设置第三方库日志级别
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)


class Logger:
    """日志包装器，提供更方便的日志记录接口"""
    
    def __init__(self, name: str):
        self._logger = logging.getLogger(name)
    
    def _log(
        self,
        level: int,
        message: str,
        request_id: Optional[str] = None,
        user_id: Optional[str] = None,
        extra_data: Optional[dict] = None,
        exc_info: bool = False,
        **kwargs
    ) -> None:
        """内部日志记录方法"""
        extra = {}
        if request_id:
            extra["request_id"] = request_id
        if user_id:
            extra["user_id"] = user_id
        if extra_data:
            extra["extra_data"] = extra_data
        if kwargs:
            extra.update(kwargs)
        
        self._logger.log(level, message, extra=extra if extra else None, exc_info=exc_info)
    
    def debug(self, message: str, **kwargs) -> None:
        self._log(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs) -> None:
        self._log(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs) -> None:
        self._log(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, exc_info: bool = True, **kwargs) -> None:
        self._log(logging.ERROR, message, exc_info=exc_info, **kwargs)
    
    def critical(self, message: str, exc_info: bool = True, **kwargs) -> None:
        self._log(logging.CRITICAL, message, exc_info=exc_info, **kwargs)


# 创建日志实例
logger = Logger("app")
