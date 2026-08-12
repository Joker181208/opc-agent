"""
数据模型
"""
from app.models.chat import ChatMessage
from app.models.content import ContentHistory
from app.models.ads import AdsData
from app.models.reports import ReportHistory
from app.models.config import AppConfig

__all__ = [
    "ChatMessage",
    "ContentHistory",
    "AdsData",
    "ReportHistory",
    "AppConfig",
]
