import uuid
from datetime import date
from pathlib import Path
from typing import Optional, List
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import settings
from app.models.database import get_db
from app.models.ads import AdsData
from app.modules.ads import AdsService
from app.utils.logger import get_logger
from app.utils.validators import sanitize_filename, validate_file_extension, is_valid_date

logger = get_logger(__name__)
router = APIRouter()

# 允许的上传文件类型
ALLOWED_ADS_EXTENSIONS = ['.csv', '.xlsx', '.xls']


class AnalyzeRequest(BaseModel):
    platform: str = "jvguang"
    startDate: Optional[str] = None
    endDate: Optional[str] = None


class PlanRequest(BaseModel):
    platform: str = "jvguang"
    budget: float = 1000
    goals: str = ""


@router.post("/ads/upload")
async def upload_ads_data(
    file: UploadFile = File(...),
    platform: str = Form(...),
    db: Session = Depends(get_db)
):
    """上传投流数据文件并解析入库"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名为空")

    # 校验扩展名
    if not validate_file_extension(file.filename, ALLOWED_ADS_EXTENSIONS):
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型，仅支持 {', '.join(ALLOWED_ADS_EXTENSIONS)}"
        )

    # 校验平台
    if platform not in ("jvguang", "doujia"):
        raise HTTPException(status_code=400, detail="平台必须是 jvguang 或 doujia")

    # 读取文件内容
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="文件为空")

    # 解析并入库
    service = AdsService(db)
    try:
        result = service.parse_and_store(content, file.filename, platform)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.error(f"解析失败: {e}")
        raise HTTPException(status_code=500, detail=f"解析失败: {e}")

    # 保存文件副本（带 uuid 前缀防止覆盖/逃逸）
    safe_name = sanitize_filename(file.filename)
    upload_dir = Path(settings.resolve_path(settings.UPLOAD_DIR))
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex[:8]}_{safe_name}"
    try:
        (upload_dir / stored_name).write_bytes(content)
    except Exception as e:
        logger.warning(f"保存文件副本失败: {e}")

    return {
        "success": True,
        "message": f"解析完成：成功 {result['rows']} 行，跳过 {result['skipped']} 行",
        "data": {
            "filename": file.filename,
            "storedName": stored_name,
            "platform": platform,
            **result,
        }
    }


@router.get("/ads/data")
async def get_ads_data(
    platform: Optional[str] = None,
    startDate: Optional[str] = None,
    endDate: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """获取投流数据"""
    query = db.query(AdsData)

    if platform:
        query = query.filter(AdsData.platform == platform)

    if startDate:
        if not is_valid_date(startDate):
            raise HTTPException(status_code=400, detail="startDate 格式应为 YYYY-MM-DD")
        query = query.filter(AdsData.data_date >= date.fromisoformat(startDate))
    if endDate:
        if not is_valid_date(endDate):
            raise HTTPException(status_code=400, detail="endDate 格式应为 YYYY-MM-DD")
        query = query.filter(AdsData.data_date <= date.fromisoformat(endDate))

    items = query.order_by(
        AdsData.data_date.desc()
    ).limit(limit).all()

    return {"success": True, "data": [item.to_dict() for item in items]}


@router.post("/ads/analyze")
async def analyze_ads(
    request: AnalyzeRequest,
    db: Session = Depends(get_db)
):
    """分析投流数据，返回聚合统计 + LLM 优化建议"""
    service = AdsService(db)

    # 聚合
    aggregate = service.aggregate(
        platform=request.platform,
        start_date=date.fromisoformat(request.startDate) if request.startDate else None,
        end_date=date.fromisoformat(request.endDate) if request.endDate else None,
    )

    # LLM 建议
    suggestions = await service.generate_suggestions(aggregate, request.platform)

    return {
        "success": True,
        "data": {
            "summary": aggregate["summary"],
            "byDate": aggregate["byDate"],
            "byPlan": aggregate["byPlan"],
            "suggestions": suggestions,
        }
    }


@router.post("/ads/plan")
async def generate_ads_plan(
    request: PlanRequest,
    db: Session = Depends(get_db)
):
    """生成投放计划"""
    service = AdsService(db)
    plan = await service.generate_plan(
        budget=request.budget,
        goals=request.goals,
        platform=request.platform,
    )
    return {
        "success": True,
        "data": {
            "plan": plan,
            "budget": request.budget,
            "goals": request.goals,
            "platform": request.platform,
        }
    }
