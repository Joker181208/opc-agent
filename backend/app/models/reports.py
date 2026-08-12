import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Date

from app.models.database import Base


class ReportHistory(Base):
    """报告历史"""
    __tablename__ = "report_history"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    report_type = Column(String, nullable=False)  # weekly, monthly, custom
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    markdown_content = Column(Text)
    file_path = Column(String)  # PPTX 文件路径
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "reportType": self.report_type,
            "startDate": self.start_date.isoformat() if self.start_date else None,
            "endDate": self.end_date.isoformat() if self.end_date else None,
            "markdownContent": self.markdown_content,
            "filePath": self.file_path,
            "createdAt": self.created_at.isoformat() if self.created_at else None
        }
