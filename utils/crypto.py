"""
加密解密工具
提供密码哈希、随机字符串生成等功能
"""
import secrets
import string
from typing import Optional

from passlib.context import CryptContext

# 密码哈希配置
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def generate_password_hash(password: str) -> str:
    """
    生成密码哈希
    
    Args:
        password: 明文密码
    
    Returns:
        密码哈希
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码
    
    Args:
        plain_password: 明文密码
        hashed_password: 哈希密码
    
    Returns:
        是否匹配
    """
    return pwd_context.verify(plain_password, hashed_password)


def generate_random_string(
    length: int = 32,
    charset: Optional[str] = None
) -> str:
    """
    生成随机字符串
    
    Args:
        length: 字符串长度
        charset: 字符集，默认使用字母和数字
    
    Returns:
        随机字符串
    """
    if charset is None:
        charset = string.ascii_letters + string.digits
    
    return ''.join(secrets.choice(charset) for _ in range(length))


def generate_token(length: int = 32) -> str:
    """
    生成安全的随机Token
    
    Args:
        length: Token长度
    
    Returns:
        安全的随机Token
    """
    return secrets.token_urlsafe(length)


def generate_verify_code(length: int = 6) -> str:
    """
    生成数字验证码
    
    Args:
        length: 验证码长度
    
    Returns:
        数字验证码
    """
    return ''.join(secrets.choice(string.digits) for _ in range(length))
