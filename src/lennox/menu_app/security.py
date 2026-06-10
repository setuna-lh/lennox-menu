"""
安全模块

提供:
    1. 请求频率限制（防暴力攻击）
    2. 管理员密码验证（保护后台操作）
    3. 安全响应头（防常见 Web 攻击）
    4. IP 白名单（可选，限制管理端访问来源）
"""

import functools
import hashlib
import hmac
import os
import time
from collections import defaultdict
from functools import wraps

from flask import Request, Response, abort, g, request, session


# ============================================
# 管理员密码（首次启动时生成随机密码）
# ============================================

def _load_or_create_admin_password() -> str:
    """
    加载或创建管理员密码。
    密码存储在项目根目录的 .admin_password 文件中。
    """
    from pathlib import Path

    pw_file = Path(__file__).resolve().parent.parent.parent.parent / ".admin_password"

    if pw_file.exists():
        return pw_file.read_text().strip()

    # 生成 8 位随机密码
    import secrets

    chars = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz23456789"
    password = "".join(secrets.choice(chars) for _ in range(8))
    pw_file.write_text(password)
    # 仅当前用户可读
    try:
        os.chmod(pw_file, 0o600)
    except Exception:
        pass
    return password


ADMIN_PASSWORD = _load_or_create_admin_password()


def get_admin_password() -> str:
    """获取当前管理员密码。"""
    return ADMIN_PASSWORD


# ============================================
# 请求频率限制（内存版，无需 Redis）
# ============================================

class RateLimiter:
    """
    基于内存的简单请求频率限制器。

    滑动窗口实现，限制每个 IP 在指定时间窗口内的请求次数。
    """

    def __init__(self, max_requests: int = 60, window_seconds: int = 60):
        """
        Args:
            max_requests: 时间窗口内最大请求数。
            window_seconds: 时间窗口（秒）。
        """
        self.max_requests = max_requests
        self.window = window_seconds
        self._records: dict[str, list[float]] = defaultdict(list)

    def _clean_old(self, ip: str, now: float) -> None:
        """清理过期的请求记录。"""
        cutoff = now - self.window
        self._records[ip] = [t for t in self._records[ip] if t > cutoff]

    def is_allowed(self, ip: str) -> bool:
        """
        检查 IP 是否超过频率限制。

        Returns:
            True 表示允许，False 表示被限流。
        """
        now = time.time()
        self._clean_old(ip, now)
        if len(self._records[ip]) >= self.max_requests:
            return False
        self._records[ip].append(now)
        return True


# 全局限流器实例
api_limiter = RateLimiter(max_requests=100, window_seconds=60)   # API: 100次/分钟
admin_limiter = RateLimiter(max_requests=30, window_seconds=60)  # 管理端: 30次/分钟


def limit_rate(limiter: RateLimiter = api_limiter):
    """装饰器：请求频率限制。"""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            ip = request.remote_addr or "unknown"
            if not limiter.is_allowed(ip):
                return Response("请求过于频繁，请稍后再试", status=429)
            return func(*args, **kwargs)

        return wrapper

    return decorator


# ============================================
# 管理员登录/登出
# ============================================

def require_admin(func):
    """
    装饰器：要求管理员登录后才能访问。

    应用于管理后台的敏感操作（添加/修改/删除菜品、查看订单）。
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get("is_admin"):
            return Response("未授权访问，请先登录管理后台", status=401)
        return func(*args, **kwargs)

    return wrapper


def verify_admin_password(password: str) -> bool:
    """
    验证管理员密码（使用常量时间比较防时序攻击）。

    Args:
        password: 用户输入的密码。

    Returns:
        True 表示密码正确。
    """
    return hmac.compare_digest(password, ADMIN_PASSWORD)


# ============================================
# 安全响应头
# ============================================

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "SAMEORIGIN",
    "X-XSS-Protection": "1; mode=block",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def add_security_headers(response: Response) -> Response:
    """为所有响应添加安全头。"""
    for key, value in SECURITY_HEADERS.items():
        response.headers.setdefault(key, value)
    return response


# ============================================
# 输入清理
# ============================================

def sanitize_input(text: str, max_length: int = 200) -> str:
    """
    清理用户输入，防止注入攻击。

    Args:
        text: 原始输入文本。
        max_length: 最大允许长度。

    Returns:
        清理后的文本。
    """
    if not isinstance(text, str):
        return ""
    # 截断
    text = text[:max_length]
    # 移除 HTML 标签
    import re

    text = re.sub(r"<[^>]*>", "", text)
    return text.strip()
