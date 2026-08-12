from datetime import date
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import settings
from app.models.database import get_db
from app.models.reports import ReportHistory
from app.modules.reports import ReportService
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()


class ReportGenerateRequest(BaseModel):
    reportType: str  # weekly, monthly, custom
    startDate: str
    endDate: str
    format: str = "markdown"  # markdown, pptx


@router.post("/reports/generate")
async def generate_report(request: ReportGenerateRequest, db: Session = Depends(get_db)):
    """生成复盘报告（LLM + 数据聚合，支持 Markdown/PPTX）"""
    # 校验报告类型
    if request.reportType not in ("weekly", "monthly", "custom"):
        raise HTTPException(status_code=400, detail="reportType 必须是 weekly/monthly/custom")

    # 校验日期
    try:
        start = date.fromisoformat(request.startDate)
        end = date.fromisoformat(request.endDate)
    except ValueError:
        raise HTTPException(status_code=400, detail="日期格式应为 YYYY-MM-DD")

    if end < start:
        raise HTTPException(status_code=400, detail="结束日期不能早于开始日期")

    service = ReportService(db)

    # 生成 Markdown
    markdown = await service.generate_markdown(request.reportType, start, end)

    # 按需导出 PPTX
    file_path = None
    if request.format == "pptx":
        file_path = await service.export_pptx(markdown, request.reportType, start, end)

    # 保存记录
    record = service.save_record(
        report_type=request.reportType,
        start=start,
        end=end,
        markdown=markdown,
        file_path=file_path,
    )

    return {
        "success": True,
        "data": {
            "id": record.id,
            "markdownContent": markdown,
            "filePath": file_path,
        }
    }


@router.get("/reports/history")
async def get_report_history(limit: int = 20, db: Session = Depends(get_db)):
    """获取报告历史"""
    reports = db.query(ReportHistory).order_by(
        ReportHistory.created_at.desc()
    ).limit(limit).all()

    return {
        "success": True,
        "data": [r.to_dict() for r in reports]
    }


@router.get("/reports/{id}")
async def get_report(id: str, db: Session = Depends(get_db)):
    """获取单个报告"""
    report = db.query(ReportHistory).filter(ReportHistory.id == id).first()
    if not report:
        raise HTTPException(status_code=404, detail="未找到该报告")
    return {"success": True, "data": report.to_dict()}
