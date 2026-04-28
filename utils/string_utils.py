"""
字符串工具
提供字符串相关的常用操作
"""
import re
import html
from typing import Optional, Any


def str_to_bool(value: Any, default: bool = False) -> bool:
    """
    将字符串转换为布尔值
    
    Args:
        value: 要转换的值
        default: 默认值
    
    Returns:
        布尔值
    """
    if isinstance(value, bool):
        return value
    
    if isinstance(value, str):
        value_lower = value.lower().strip()
        if value_lower in ("true", "1", "yes", "on"):
            return True
        if value_lower in ("false", "0", "no", "off", ""):
            return False
    
    return default


def clean_html(text: str) -> str:
    """
    清理HTML标签
    
    Args:
        text: 原始文本
    
    Returns:
        清理后的文本
    """
    if not text:
        return ""
    
    # 转义HTML实体
    text = html.escape(text)
    
    # 移除HTML标签
    text = re.sub(r'<[^>]+>', '', text)
    
    # 移除多余的空白字符
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def mask_sensitive_info(
    text: str,
    info_type: str = "phone"
) -> str:
    """
    脱敏敏感信息
    
    Args:
        text: 原始文本
        info_type: 信息类型 (phone, email, id_card, bank_card)
    
    Returns:
        脱敏后的文本
    """
    if not text:
        return ""
    
    if info_type == "phone":
        # 手机号: 138****5678
        if len(text) >= 11:
            return text[:3] + "****" + text[-4:]
        return text
    
    elif info_type == "email":
        # 邮箱: t***@example.com
        if "@" in text:
            parts = text.split("@")
            if len(parts[0]) > 2:
                return parts[0][:2] + "***@" + parts[1]
            return "***@" + parts[1]
        return text
    
    elif info_type == "id_card":
        # 身份证: 110***********1234
        if len(text) >= 15:
            return text[:3] + "***********" + text[-4:]
        return text
    
    elif info_type == "bank_card":
        # 银行卡: 6222****1234
        if len(text) >= 8:
            return text[:4] + "****" + text[-4:]
        return text
    
    return text


def is_valid_email(email: str) -> bool:
    """
    验证邮箱格式
    
    Args:
        email: 邮箱地址
    
    Returns:
        是否有效
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def is_valid_phone(phone: str) -> bool:
    """
    验证手机号格式（中国大陆）
    
    Args:
        phone: 手机号
    
    Returns:
        是否有效
    """
    pattern = r'^1[3-9]\d{9}$'
    return bool(re.match(pattern, phone))


def truncate(text: str, max_length: int, suffix: str = "...") -> str:
    """
    截断字符串
    
    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 截断后缀
    
    Returns:
        截断后的文本
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def remove_special_chars(text: str, keep_chars: str = "") -> str:
    """
    移除特殊字符
    
    Args:
        text: 原始文本
        keep_chars: 保留的字符
    
    Returns:
        处理后的文本
    """
    if not text:
        return ""
    
    pattern = r'[^a-zA-Z0-9\u4e00-\u9fff' + re.escape(keep_chars) + ']'
    return re.sub(pattern, '', text)
