from fastapi import APIRouter, HTTPException

from app.core.skills import skill_loader
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/skills")
async def list_skills():
    """列出所有 Skill"""
    skills = skill_loader.list_skills()
    return {"success": True, "data": [s.to_dict() for s in skills]}


# 注意：固定路径 /skills/logs 必须声明在动态路径 /skills/{skill_id} 之前，
# 否则 FastAPI 按声明顺序匹配时，"logs" 会被当作 skill_id 拦截，导致日志接口不可达。
@router.get("/skills/logs")
async def get_skill_logs(limit: int = 100):
    """获取 Skill 调用日志"""
    return {"success": True, "data": []}


@router.get("/skills/{skill_id}")
async def get_skill(skill_id: str):
    """获取单个 Skill 详情"""
    skill = skill_loader.get_skill(skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail=f"Skill 不存在: {skill_id}")
    return {"success": True, "data": skill.to_dict()}
