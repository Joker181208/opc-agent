"""
内容创作 API
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.modules.content.service import ContentService
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/content", tags=["内容创作"])


class GenerateRequest(BaseModel):
    """生成内容请求"""
    platform: str
    contentType: str
    topic: str
    useKnowledge: bool = False


class GenerateResponse(BaseModel):
    """生成内容响应"""
    success: bool
    content: Optional[str] = None
    variants: Optional[list[str]] = None
    recordId: Optional[str] = None
    message: str = ""


class HistoryItem(BaseModel):
    """历史记录项"""
    id: str
    platform: str
    content_type: str
    input_prompt: Optional[str] = None
    output_content: str
    variants: Optional[list[str]] = None
    rating: Optional[int] = None
    created_at: str


class HistoryResponse(BaseModel):
    """历史记录响应"""
    success: bool
    data: list[HistoryItem]


@router.post("/generate", response_model=GenerateResponse)
async def generate_content(
    request: GenerateRequest,
    db: Session = Depends(get_db),
):
    """生成内容"""
    try:
        service = ContentService(db)

        content, variants, record_id = await service.generate_content(
            platform=request.platform,
            content_type=request.contentType,
            topic=request.topic,
            use_knowledge=request.useKnowledge,
        )

        if content:
            return GenerateResponse(
                success=True,
                content=content,
                variants=variants,
                recordId=record_id,
            )
        else:
            return GenerateResponse(
                success=False,
                message="内容生成失败，请检查 API Key 配置",
            )

    except Exception as e:
        logger.error(f"生成内容失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history", response_model=HistoryResponse)
async def get_history(
    platform: Optional[str] = None,
    contentType: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    """获取历史记录"""
    try:
        service = ContentService(db)
        records = service.get_history(
            platform=platform,
            content_type=contentType,
            limit=limit,
            offset=offset,
        )

        data = [
            HistoryItem(
                id=record.id,
                platform=record.platform,
                content_type=record.content_type,
                input_prompt=record.input_prompt,
                output_content=record.output_content,
                variants=record.variants,
                rating=record.rating,
                created_at=record.created_at.isoformat() if record.created_at else "",
            )
            for record in records
        ]

        return HistoryResponse(success=True, data=data)

    except Exception as e:
        logger.error(f"获取历史记录失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/history/{record_id}")
async def delete_history(
    record_id: str,
    db: Session = Depends(get_db),
):
    """删除历史记录"""
    try:
        service = ContentService(db)
        success = service.delete_record(record_id)
        return {"success": success}

    except Exception as e:
        logger.error(f"删除记录失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


class RateRequest(BaseModel):
    """评分请求"""
    rating: int = Field(..., ge=1, le=5, description="评分 1-5")


@router.post("/history/{record_id}/rate")
async def rate_history(
    record_id: str,
    request: RateRequest,
    db: Session = Depends(get_db),
):
    """评分历史记录（1-5 分）"""
    try:
        service = ContentService(db)
        record = service.rate_record(record_id, request.rating)
        if record:
            return {"success": True}
        else:
            return {"success": False, "message": "记录不存在"}

    except Exception as e:
        logger.error(f"评分失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
