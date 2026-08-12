from typing import Optional, List
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.llm import chat_completion
from app.core.agent import agent_registry
from app.models.database import get_db
from app.models.chat import ChatMessage
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter()

# 最多回溯的历史轮数，防止上下文过长
MAX_HISTORY_TURNS = 20


def _build_history_messages(
    db: Session, session_id: str, current_message: str
) -> List[dict]:
    """
    构建历史消息列表（不含 system prompt）。

    从数据库加载该 session 的历史 user/assistant 消息（按时间正序）。
    system prompt 和知识库上下文由 agent_registry.build_messages 注入。
    """
    history = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .filter(ChatMessage.message_type.in_(["user", "assistant"]))
        .order_by(ChatMessage.created_at.asc())
        .all()
    )

    if len(history) > MAX_HISTORY_TURNS:
        history = history[-MAX_HISTORY_TURNS:]

    messages: List[dict] = []
    for msg in history:
        role = "assistant" if msg.message_type == "assistant" else "user"
        messages.append({"role": role, "content": msg.content})

    return messages


class ChatRequest(BaseModel):
    sessionId: Optional[str] = None
    agentRole: str = "content_creator"
    message: str
    useKnowledge: bool = False


class ChatResponse(BaseModel):
    success: bool
    content: Optional[str] = None
    sessionId: Optional[str] = None
    metadata: Optional[dict] = None
    message: str = ""


@router.get("/chat/sessions")
async def get_sessions(db: Session = Depends(get_db)):
    """获取所有会话（按最新消息倒序）"""
    # 用子查询取每个 session 的最新消息 id，避免把全部消息读进内存去重
    latest_ids = (
        db.query(func.max(ChatMessage.id).label("max_id"))
        .group_by(ChatMessage.session_id)
        .subquery()
    )

    latest_messages = (
        db.query(ChatMessage)
        .join(latest_ids, ChatMessage.id == latest_ids.c.max_id)
        .order_by(ChatMessage.created_at.desc())
        .all()
    )

    sessions = [
        {
            "sessionId": msg.session_id,
            "agentRole": msg.agent_role,
            "lastMessage": msg.content[:100] + "..." if len(msg.content) > 100 else msg.content,
            "lastUpdated": msg.created_at.isoformat() if msg.created_at else None
        }
        for msg in latest_messages
    ]

    return {"success": True, "data": sessions}


@router.get("/chat/sessions/{session_id}")
async def get_session_messages(session_id: str, db: Session = Depends(get_db)):
    """获取单个会话的所有消息"""
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.created_at.asc()).all()

    return {
        "success": True,
        "data": [m.to_dict() for m in messages]
    }


@router.delete("/chat/sessions/{session_id}")
async def delete_session(session_id: str, db: Session = Depends(get_db)):
    """删除会话"""
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).all()

    for msg in messages:
        db.delete(msg)

    db.commit()
    return {"success": True, "message": "会话已删除"}


@router.get("/chat/agents")
async def list_agents():
    """列出所有可用的 Agent 角色"""
    agents = agent_registry.list_agents()
    return {"success": True, "data": [a.to_dict() for a in agents]}


@router.post("/chat")
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """聊天接口（非流式，支持多轮上下文 + Agent 角色 + 知识库）"""
    import uuid
    session_id = request.sessionId or str(uuid.uuid4())

    # 保存用户消息
    user_msg = ChatMessage(
        session_id=session_id,
        agent_role=request.agentRole,
        message_type="user",
        content=request.message
    )
    db.add(user_msg)
    db.commit()

    # 构建消息：system prompt + 历史 + (知识库上下文) + 当前消息
    history = _build_history_messages(db, session_id, request.message)
    messages = agent_registry.build_messages(
        agent_id=request.agentRole,
        history=history,
        current_message=request.message,
        use_knowledge=request.useKnowledge,
    )
    response_content = await chat_completion(messages)

    if response_content is None:
        response_content = "DeepSeek 调用失败，请检查 API Key 配置。"

    # 保存助手消息
    assistant_msg = ChatMessage(
        session_id=session_id,
        agent_role=request.agentRole,
        message_type="assistant",
        content=response_content
    )
    db.add(assistant_msg)

    db.commit()

    return {
        "success": True,
        "content": response_content,
        "sessionId": session_id
    }
