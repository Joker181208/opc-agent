import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, JSON
from sqlalchemy.dialects.sqlite import JSON as SQLiteJSON

from app.models.database import Base


class ChatMessage(Base):
    """聊天消息"""
    __tablename__ = "chat_messages"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, index=True, nullable=False)
    agent_role = Column(String, nullable=False)
    message_type = Column(String, nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    message_metadata = Column("metadata", JSON().with_variant(SQLiteJSON, "sqlite"), default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "sessionId": self.session_id,
            "agentRole": self.agent_role,
            "messageType": self.message_type,
            "content": self.content,
            "metadata": self.message_metadata or {},
            "createdAt": self.created_at.isoformat() if self.created_at else None
        }
