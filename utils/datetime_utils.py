"""
日期时间工具
提供日期时间相关的常用操作
"""
from datetime import datetime, timedelta, timezone
from typing import Optional, Union


def get_current_timestamp() -> int:
    """
    获取当前时间戳（秒）
    
    Returns:
        当前时间戳
    """
    return int(datetime.now().timestamp())


def get_current_timestamp_ms() -> int:
    """
    获取当前时间戳（毫秒）
    
    Returns:
        当前时间戳（毫秒）
    """
    return int(datetime.now().timestamp() * 1000)


def timestamp_to_datetime(
    timestamp: Union[int, float],
    tz: Optional[timezone] = None
) -> datetime:
    """
    时间戳转datetime
    
    Args:
        timestamp: 时间戳（秒）
        tz: 时区
    
    Returns:
        datetime对象
    """
    if tz is None:
        tz = timezone(timedelta(hours=8))  # 默认北京时间
    return datetime.fromtimestamp(timestamp, tz=tz)


def datetime_to_timestamp(dt: datetime) -> int:
    """
    datetime转时间戳
    
    Args:
        dt: datetime对象
    
    Returns:
        时间戳（秒）
    """
    return int(dt.timestamp())


def format_datetime(
    dt: Optional[datetime] = None,
    format_str: str = "%Y-%m-%d %H:%M:%S"
) -> str:
    """
    格式化日期时间
    
    Args:
        dt: datetime对象，默认当前时间
        format_str: 格式化字符串
    
    Returns:
        格式化后的日期时间字符串
    """
    if dt is None:
        dt = datetime.now()
    return dt.strftime(format_str)


def parse_datetime(
    date_str: str,
    format_str: str = "%Y-%m-%d %H:%M:%S"
) -> datetime:
    """
    解析日期时间字符串
    
    Args:
        date_str: 日期时间字符串
        format_str: 格式化字符串
    
    Returns:
        datetime对象
    """
    return datetime.strptime(date_str, format_str)


def get_date_range(
    start_date: datetime,
    end_date: datetime
) -> list[datetime]:
    """
    获取日期范围内的所有日期
    
    Args:
        start_date: 开始日期
        end_date: 结束日期
    
    Returns:
        日期列表
    """
    date_list = []
    current_date = start_date
    while current_date <= end_date:
        date_list.append(current_date)
        current_date += timedelta(days=1)
    return date_list


def is_same_day(dt1: datetime, dt2: datetime) -> bool:
    """
    判断两个日期是否是同一天
    
    Args:
        dt1: 日期时间1
        dt2: 日期时间2
    
    Returns:
        是否同一天
    """
    return dt1.year == dt2.year and dt1.month == dt2.month and dt1.day == dt2.day


def get_start_of_day(dt: Optional[datetime] = None) -> datetime:
    """
    获取一天的开始时间（00:00:00）
    
    Args:
        dt: datetime对象，默认当前时间
    
    Returns:
        一天开始时间
    """
    if dt is None:
        dt = datetime.now()
    return dt.replace(hour=0, minute=0, second=0, microsecond=0)


def get_end_of_day(dt: Optional[datetime] = None) -> datetime:
    """
    获取一天的结束时间（23:59:59）
    
    Args:
        dt: datetime对象，默认当前时间
    
    Returns:
        一天结束时间
    """
    if dt is None:
        dt = datetime.now()
    return dt.replace(hour=23, minute=59, second=59, microsecond=999999)
