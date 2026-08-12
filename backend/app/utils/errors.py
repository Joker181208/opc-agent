from typing import Optional

from fastapi import HTTPException, status


class OPCAgentError(Exception):
    """基础异常类"""
    pass


class ConfigError(OPCAgentError):
    """配置错误"""
    pass


class LLMError(OPCAgentError):
    """LLM 调用错误"""
    pass


class FileError(OPCAgentError):
    """文件操作错误"""
    pass


class DataError(OPCAgentError):
    """数据错误"""
    pass


def create_http_error(
    status_code: int,
    detail: str,
    error_code: Optional[str] = None
) -> HTTPException:
    """创建 HTTP 异常"""
    return HTTPException(
        status_code=status_code,
        detail={
            "message": detail,
            "code": error_code or f"ERROR_{status_code}"
        }
    )


def not_found_error(detail: str = "资源未找到") -> HTTPException:
    """404 错误"""
    return create_http_error(status.HTTP_404_NOT_FOUND, detail, "NOT_FOUND")


def bad_request_error(detail: str = "请求参数错误") -> HTTPException:
    """400 错误"""
    return create_http_error(status.HTTP_400_BAD_REQUEST, detail, "BAD_REQUEST")


def unauthorized_error(detail: str = "未授权") -> HTTPException:
    """401 错误"""
    return create_http_error(status.HTTP_401_UNAUTHORIZED, detail, "UNAUTHORIZED")


def internal_error(detail: str = "服务器内部错误") -> HTTPException:
    """500 错误"""
    return create_http_error(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail,
        "INTERNAL_ERROR"
    )
