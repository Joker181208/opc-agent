import re
from pathlib import Path
from typing import Optional


def validate_api_key(api_key: Optional[str], provider: str = "anthropic") -> bool:
    """
    验证 API Key 格式

    Args:
        api_key: API Key
        provider: 提供商名称

    Returns:
        是否有效
    """
    if not api_key:
        return False

    if provider == "anthropic":
        # Anthropic Key 以 sk-ant- 开头
        return api_key.startswith("sk-ant-") and len(api_key) > 20
    elif provider == "openai":
        # OpenAI Key 通常以 sk- 开头
        return api_key.startswith("sk-") and len(api_key) > 20
    elif provider == "deepseek":
        # DeepSeek Key 通常以 sk- 开头
        return api_key.startswith("sk-") and len(api_key) > 20

    return len(api_key) > 10


def validate_vault_path(path: str) -> bool:
    """
    验证 Obsidian Vault 路径

    Args:
        path: 路径

    Returns:
        是否有效
    """
    try:
        vault_path = Path(path)
        return vault_path.exists() and vault_path.is_dir()
    except Exception:
        return False


def validate_file_extension(filename: str, allowed_extensions: list) -> bool:
    """
    验证文件扩展名

    Args:
        filename: 文件名
        allowed_extensions: 允许的扩展名列表

    Returns:
        是否有效
    """
    ext = Path(filename).suffix.lower()
    return ext in allowed_extensions


def sanitize_filename(filename: str) -> str:
    """
    清理文件名，移除非法字符

    Args:
        filename: 原始文件名

    Returns:
        清理后的文件名
    """
    # 移除或替换非法字符
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # 限制长度
    return filename[:200]


def is_valid_date(date_str: str) -> bool:
    """验证日期格式 YYYY-MM-DD"""
    try:
        from datetime import datetime
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False
