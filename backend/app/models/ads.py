import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, String, DateTime, Integer, Numeric, JSON, Date
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON

from app.models.database import Base


class AdsData(Base):
    """投流数据"""
    __tablename__ = "ads_data"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    platform = Column(String, nullable=False)  # jvguang, doujia
    data_date = Column(Date, nullable=False, index=True)
    plan_name = Column(String)
    spend = Column(Numeric(10, 2), default=0)
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    ctr = Column(Numeric(10, 4))
    cpc = Column(Numeric(10, 4))
    cpm = Column(Numeric(10, 4))
    roi = Column(Numeric(10, 4))
    raw_data = Column(JSON().with_variant(SQLiteJSON, "sqlite"), default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "platform": self.platform,
            "dataDate": self.data_date.isoformat() if self.data_date else None,
            "planName": self.plan_name,
            "spend": float(self.spend) if self.spend else 0,
            "impressions": self.impressions,
            "clicks": self.clicks,
            "conversions": self.conversions,
            "ctr": float(self.ctr) if self.ctr else 0,
            "cpc": float(self.cpc) if self.cpc else 0,
            "cpm": float(self.cpm) if self.cpm else 0,
            "roi": float(self.roi) if self.roi else 0,
            "rawData": self.raw_data or {},
            "createdAt": self.created_at.isoformat() if self.created_at else None
        }
