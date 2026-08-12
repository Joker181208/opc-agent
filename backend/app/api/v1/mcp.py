from fastapi import APIRouter

from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/mcp/servers")
async def list_mcp_servers():
    """列出 MCP 服务器（占位）"""
    return {"success": True, "data": []}


@router.get("/mcp/servers/{server_id}/tools")
async def list_server_tools(server_id: str):
    """列出服务器的工具"""
    return {"success": True, "data": []}


@router.post("/mcp/servers/{server_id}/call")
async def call_tool(server_id: str, tool_name: str, args: dict):
    """调用工具"""
    return {"success": True, "data": {}}
