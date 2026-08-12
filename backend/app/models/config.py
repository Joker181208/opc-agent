import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, JSON
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON

from app.models.database import Base


class AppConfig(Base):
    """应用配置"""
    __tablename__ = "app_config"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    key = Column(String, unique=True, nullable=False, index=True)
    value = Column(JSON().with_variant(SQLiteJSON, "sqlite"))
    category = Column(String, default="general")
    is_secret = Column(Boolean, default=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "key": self.key,
            "value": "***" if self.is_secret else self.value,
            "category": self.category,
            "isSecret": self.is_secret,
            "updatedAt": self.updated_at.isoformat() if self.updated_at else None
        }
