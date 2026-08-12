"""
新媒体运营 OPC Agent - 后端入口
"""
import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from app.config import settings
from app.utils.logger import get_logger
from app.models.database import init_db

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    """
    logger.info("正在初始化...")

    # 确保目录存在
    settings.ensure_dirs()

    # 初始化数据库
    init_db()

    logger.info("OPC Agent 后端服务启动成功!")
    yield
    logger.info("OPC Agent 后端服务已停止")


# 创建 FastAPI 应用
app = FastAPI(
    title="新媒体运营 OPC Agent",
    description="一个专为新媒体运营打造的 AI 助手系统",
    version="1.0.0",
    lifespan=lifespan
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务
export_dir = settings.resolve_path(settings.EXPORT_DIR)
if export_dir.exists():
    app.mount("/exports", StaticFiles(directory=str(export_dir)), name="exports")


# 健康检查
@app.get("/health")
async def health_check():
    """
    健康检查接口
    """
    return {
        "status": "ok",
        "service": "opc-agent-backend",
        "version": "1.0.0"
    }


# 注册 API 路由
from app.api.v1.config import router as config_router
from app.api.v1.chat import router as chat_router
from app.api.v1.content import router as content_router
from app.api.v1.ads import router as ads_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.reports import router as reports_router
from app.api.v1.knowledge import router as knowledge_router
from app.api.v1.skills import router as skills_router
from app.api.v1.mcp import router as mcp_router

app.include_router(config_router, prefix="/api/v1", tags=["配置"])
app.include_router(chat_router, prefix="/api/v1", tags=["聊天"])
app.include_router(content_router, prefix="/api/v1", tags=["内容创作"])
app.include_router(ads_router, prefix="/api/v1", tags=["投流分析"])
app.include_router(analytics_router, prefix="/api/v1", tags=["数据分析"])
app.include_router(reports_router, prefix="/api/v1", tags=["复盘报告"])
app.include_router(knowledge_router, prefix="/api/v1", tags=["知识库"])
app.include_router(skills_router, prefix="/api/v1", tags=["Skills"])
app.include_router(mcp_router, prefix="/api/v1", tags=["MCP"])


# WebSocket 支持：注册真实的流式聊天端点（来自 app/api/websocket.py）
from app.api.websocket import chat_endpoint as _chat_endpoint

app.websocket("/ws/chat")(_chat_endpoint)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG
    )
