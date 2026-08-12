from datetime import date, datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.ads import AdsData
from app.models.content import ContentHistory
from app.models.chat import ChatMessage
from app.utils.logger import get_logger
from app.utils.validators import is_valid_date

logger = get_logger(__name__)
router = APIRouter()


@router.get("/analytics/summary")
async def get_summary(
    startDate: Optional[str] = None,
    endDate: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取运营数据概览（投流 + 内容 + 对话）"""
    # 日期范围
    end = date.fromisoformat(endDate) if endDate and is_valid_date(endDate) else date.today()
    start = date.fromisoformat(startDate) if startDate and is_valid_date(startDate) else end - timedelta(days=30)

    if end < start:
        raise HTTPException(status_code=400, detail="结束日期不能早于开始日期")

    # 投流数据
    ads = db.query(AdsData).filter(
        AdsData.data_date >= start,
        AdsData.data_date <= end,
    ).all()
    total_spend = sum(a.spend or 0 for a in ads)
    total_impressions = sum(a.impressions or 0 for a in ads)
    total_clicks = sum(a.clicks or 0 for a in ads)
    total_conversions = sum(a.conversions or 0 for a in ads)

    # 内容数据
    content_count = db.query(ContentHistory).filter(
        ContentHistory.created_at >= datetime.combine(start, datetime.min.time()),
        ContentHistory.created_at <= datetime.combine(end, datetime.max.time()),
    ).count()

    # 对话数据
    chat_count = db.query(ChatMessage).filter(
        ChatMessage.created_at >= datetime.combine(start, datetime.min.time()),
        ChatMessage.created_at <= datetime.combine(end, datetime.max.time()),
    ).count()

    return {
        "success": True,
        "data": {
            "totalContent": content_count,
            "totalSpend": round(float(total_spend), 2),
            "totalImpressions": total_impressions,
            "totalClicks": total_clicks,
            "totalConversions": total_conversions,
            "chatMessages": chat_count,
            "ctr": round(total_clicks / total_impressions, 4) if total_impressions else 0,
            "roi": 0,  # ROI 需要转化价值数据，暂为 0
            "period": {"start": start.isoformat(), "end": end.isoformat()},
        }
    }


@router.get("/analytics/trends")
async def get_trends(
    metric: str = "spend",
    period: str = "7d",
    db: Session = Depends(get_db)
):
    """获取投流趋势数据（按天）"""
    # 解析周期
    days = 7
    if period.endswith("d"):
        try:
            days = int(period[:-1])
        except ValueError:
            days = 7
    elif period.endswith("w"):
        try:
            days = int(period[:-1]) * 7
        except ValueError:
            days = 7
    elif period.endswith("m"):
        try:
            days = int(period[:-1]) * 30
        except ValueError:
            days = 30

    days = min(max(days, 1), 365)
    start = date.today() - timedelta(days=days - 1)
    end = date.today()

    # 查询数据
    ads = db.query(AdsData).filter(
        AdsData.data_date >= start,
        AdsData.data_date <= end,
    ).all()

    # 按天聚合
    daily: dict = {}
    for a in ads:
        key = a.data_date.isoformat()
        d = daily.setdefault(key, {
            "spend": 0, "impressions": 0, "clicks": 0, "conversions": 0
        })
        d["spend"] += a.spend or 0
        d["impressions"] += a.impressions or 0
        d["clicks"] += a.clicks or 0
        d["conversions"] += a.conversions or 0

    # 生成完整日期序列（补零）
    labels = []
    values = []
    for i in range(days):
        day = start + timedelta(days=i)
        key = day.isoformat()
        labels.append(key)
        d = daily.get(key, {"spend": 0, "impressions": 0, "clicks": 0, "conversions": 0})
        values.append(d.get(metric, d.get("spend", 0)))

    return {
        "success": True,
        "data": {
            "labels": labels,
            "values": values,
            "metric": metric,
        }
    }
