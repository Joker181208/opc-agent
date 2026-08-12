from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import settings
from app.models.database import get_db
from app.models.config import AppConfig
from app.utils.logger import get_logger
from app.utils.validators import validate_api_key

logger = get_logger(__name__)
router = APIRouter()


class ConfigUpdate(BaseModel):
    key: str
    value: Optional[str] = None
    category: Optional[str] = "general"
    is_secret: Optional[bool] = False


class ConfigResponse(BaseModel):
    success: bool
    data: Optional[dict] = None
    message: str = ""


@router.get("/config")
async def get_config(db: Session = Depends(get_db)):
    """获取所有配置"""
    configs = db.query(AppConfig).all()
    return {
        "success": True,
        "data": {
            "configs": [c.to_dict() for c in configs],
            "env": {
                "DEBUG": settings.DEBUG,
                "API_PORT": settings.API_PORT,
                "hasAnthropicKey": bool(settings.ANTHROPIC_API_KEY),
                "hasOpenAIKey": bool(settings.OPENAI_API_KEY),
                "hasDeepSeekKey": bool(settings.DEEPSEEK_API_KEY),
                "vaultPath": settings.OBSIDIAN_VAULT_PATH
            }
        }
    }


@router.post("/config")
async def update_config(config: ConfigUpdate, db: Session = Depends(get_db)):
    """更新配置"""
    try:
        existing = db.query(AppConfig).filter(AppConfig.key == config.key).first()

        if existing:
            existing.value = config.value
            existing.category = config.category or existing.category
            existing.is_secret = config.is_secret if config.is_secret is not None else existing.is_secret
        else:
            new_config = AppConfig(
                key=config.key,
                value=config.value,
                category=config.category or "general",
                is_secret=config.is_secret or False
            )
            db.add(new_config)

        db.commit()
        return {"success": True, "message": "配置更新成功"}
    except Exception as e:
        logger.error(f"更新配置失败: {e}")
        raise HTTPException(status_code=500, detail="配置更新失败")


@router.get("/config/{key}")
async def get_config_by_key(key: str, db: Session = Depends(get_db)):
    """获取单个配置"""
    config = db.query(AppConfig).filter(AppConfig.key == key).first()
    if not config:
        return {"success": True, "data": None}
    return {"success": True, "data": config.to_dict()}


@router.delete("/config/{key}")
async def delete_config(key: str, db: Session = Depends(get_db)):
    """删除配置"""
    config = db.query(AppConfig).filter(AppConfig.key == key).first()
    if config:
        db.delete(config)
        db.commit()
    return {"success": True, "message": "配置已删除"}


class APIKeyTest(BaseModel):
    provider: str
    api_key: str


@router.post("/config/test-api-key")
async def test_api_key(test_data: APIKeyTest):
    """测试 API Key"""
    provider = test_data.provider.lower()
    api_key = test_data.api_key

    if not validate_api_key(api_key, provider):
        return {"success": False, "message": "API Key 格式不正确"}

    # 简单验证格式通过
    return {"success": True, "message": "API Key 格式验证通过"}
