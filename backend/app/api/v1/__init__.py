"""
API v1 路由
"""
from app.api.v1.config import router as config_router
from app.api.v1.chat import router as chat_router
from app.api.v1.content import router as content_router
from app.api.v1.ads import router as ads_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.reports import router as reports_router
from app.api.v1.knowledge import router as knowledge_router
from app.api.v1.skills import router as skills_router
from app.api.v1.mcp import router as mcp_router

__all__ = [
    "config_router",
    "chat_router",
    "content_router",
    "ads_router",
    "analytics_router",
    "reports_router",
    "knowledge_router",
    "skills_router",
    "mcp_router",
]
