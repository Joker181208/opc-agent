from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.config import settings
from app.core.knowledge import knowledge_manager
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


def _resolve_vault_path(path: str = "") -> Path:
    """
    将用户传入的相对路径解析为 vault 内的绝对路径，并校验不越界。

    禁止 ..、绝对路径等逃逸 vault 目录的输入。
    """
    vault_path = Path(settings.resolve_path(settings.OBSIDIAN_VAULT_PATH)).resolve()

    if not path:
        return vault_path

    target_path = (vault_path / path).resolve()
    # 边界校验：目标路径必须在 vault 目录内
    if vault_path not in target_path.parents and target_path != vault_path:
        raise HTTPException(status_code=403, detail="非法路径：禁止访问 vault 外的文件")
    return target_path


@router.get("/knowledge/files")
async def list_files(path: str = ""):
    """列出知识库文件"""
    vault_path = Path(settings.resolve_path(settings.OBSIDIAN_VAULT_PATH)).resolve()

    if not vault_path.exists():
        return {"success": True, "data": [], "message": "Vault 路径不存在"}

    target_path = _resolve_vault_path(path)
    if not target_path.exists():
        return {"success": True, "data": []}

    files = []
    for item in target_path.iterdir():
        if item.name.startswith('.'):
            continue
        files.append({
            "name": item.name,
            "path": str(item.relative_to(vault_path)),
            "isDir": item.is_dir(),
            "modified": item.stat().st_mtime
        })

    return {"success": True, "data": files}


@router.get("/knowledge/read")
async def read_file(path: str):
    """读取文件内容"""
    if not path:
        raise HTTPException(status_code=400, detail="path 参数不能为空")

    vault_path = Path(settings.resolve_path(settings.OBSIDIAN_VAULT_PATH)).resolve()
    file_path = _resolve_vault_path(path)

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="文件不存在")

    # 仅允许读取普通文件，禁止读取目录/特殊文件
    if not file_path.is_file():
        raise HTTPException(status_code=400, detail="目标不是文件")

    try:
        content = file_path.read_text(encoding='utf-8')
    except UnicodeDecodeError:
        raise HTTPException(status_code=422, detail="无法解码文件（非 UTF-8 文本）")
    except Exception as e:
        logger.error(f"读取知识库文件失败: {file_path} - {e}")
        raise HTTPException(status_code=500, detail="读取失败")

    return {"success": True, "data": {"content": content, "path": str(file_path.relative_to(vault_path))}}


class SearchRequest(BaseModel):
    query: str
    limit: int = 5


@router.post("/knowledge/search")
async def search_knowledge(request: SearchRequest):
    """向量检索知识库，返回最相关的文档块"""
    if not request.query.strip():
        return {"success": True, "data": []}

    results = knowledge_manager.search(request.query, limit=request.limit)
    return {"success": True, "data": results, "query": request.query}


@router.post("/knowledge/sync")
async def sync_knowledge():
    """全量同步 Obsidian Vault，建立/更新向量索引"""
    try:
        result = knowledge_manager.sync()
        return {"success": True, "data": result}
    except Exception as e:
        logger.error(f"知识库同步失败: {e}")
        raise HTTPException(status_code=500, detail=f"同步失败: {e}")


@router.get("/knowledge/stats")
async def knowledge_stats():
    """获取知识库统计信息"""
    return {"success": True, "data": knowledge_manager.get_stats()}
