import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Integer, JSON
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON

from app.models.database import Base


class ContentHistory(Base):
    """内容创作历史"""
    __tablename__ = "content_history"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    platform = Column(String, nullable=False)  # xiaohongshu, douyin
    content_type = Column(String, nullable=False)  # idea, title, caption, script
    input_prompt = Column(Text)
    output_content = Column(Text, nullable=False)
    variants = Column(JSON().with_variant(SQLiteJSON, "sqlite"), default=list)
    rating = Column(Integer)  # 1-5
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "platform": self.platform,
            "contentType": self.content_type,
            "inputPrompt": self.input_prompt,
            "outputContent": self.output_content,
            "variants": self.variants or [],
            "rating": self.rating,
            "createdAt": self.created_at.isoformat() if self.created_at else None
        }
