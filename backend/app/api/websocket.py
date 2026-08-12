import json
import uuid
from typing import Dict
from fastapi import WebSocket, WebSocketDisconnect

from app.api.v1.chat import _build_history_messages
from app.core.agent import agent_registry
from app.core.llm import chat_completion_stream
from app.models.database import SessionLocal
from app.models.chat import ChatMessage
from app.utils.logger import get_logger

logger = get_logger(__name__)

# 活跃连接管理
active_connections: Dict[str, WebSocket] = {}


async def chat_endpoint(websocket: WebSocket):
    """WebSocket 聊天端点（流式，支持多轮上下文 + Agent 角色 + 知识库）"""
    await websocket.accept()

    connection_id = str(uuid.uuid4())
    active_connections[connection_id] = websocket
    session_id: str = None

    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            msg_type = message.get("type", "message")

            if msg_type == "ping":
                await websocket.send_json({"type": "pong"})
                continue

            if msg_type == "message":
                session_id = message.get("sessionId", str(uuid.uuid4()))
                user_content = message.get("message", "")
                agent_role = message.get("agentRole", "general-assistant")
                use_knowledge = message.get("useKnowledge", False)

                db = SessionLocal()
                try:
                    # 先保存用户消息
                    user_msg = ChatMessage(
                        session_id=session_id,
                        agent_role=agent_role,
                        message_type="user",
                        content=user_content
                    )
                    db.add(user_msg)
                    db.commit()

                    # 构建消息：system prompt + 历史 + (知识库上下文) + 当前消息
                    history = _build_history_messages(db, session_id, user_content)
                    messages = agent_registry.build_messages(
                        agent_id=agent_role,
                        history=history,
                        current_message=user_content,
                        use_knowledge=use_knowledge,
                    )

                    # 流式响应
                    response_content = ""
                    has_error = False

                    async for chunk in chat_completion_stream(messages):
                        if chunk.is_error():
                            has_error = True
                            await websocket.send_json({
                                "type": "error",
                                "content": chunk.content
                            })
                            break
                        response_content += chunk.content
                        await websocket.send_json({
                            "type": "chunk",
                            "content": chunk.content
                        })

                    if not has_error:
                        await websocket.send_json({
                            "type": "done",
                            "sessionId": session_id
                        })

                        assistant_msg = ChatMessage(
                            session_id=session_id,
                            agent_role=agent_role,
                            message_type="assistant",
                            content=response_content
                        )
                        db.add(assistant_msg)
                        db.commit()
                finally:
                    db.close()

    except WebSocketDisconnect:
        logger.info(f"WebSocket 连接断开: {connection_id}")
    except Exception as e:
        logger.error(f"WebSocket 错误: {e}")
    finally:
        if connection_id in active_connections:
            del active_connections[connection_id]
