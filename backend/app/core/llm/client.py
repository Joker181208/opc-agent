"""
LLM 客户端
支持 DeepSeek（OpenAI 兼容接口）
"""
from dataclasses import dataclass
from typing import AsyncIterator, List, Optional

from openai import AsyncOpenAI

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

# DeepSeek 使用 OpenAI 兼容接口
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_CHAT_MODEL = "deepseek-chat"


@dataclass
class StreamChunk:
    """
    流式输出片段。

    type:
      - "content": 正常模型输出
      - "error":   调用过程中的错误，调用方应作为错误信号处理而非展示为正文
    """
    type: str
    content: str

    def is_error(self) -> bool:
        return self.type == "error"


def _get_deepseek_client() -> Optional[AsyncOpenAI]:
    """获取 DeepSeek 客户端"""
    if not settings.DEEPSEEK_API_KEY:
        return None
    return AsyncOpenAI(
        api_key=settings.DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL,
    )


async def chat_completion(
    messages: List[dict],
    model: str = DEEPSEEK_CHAT_MODEL,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
) -> Optional[str]:
    """
    非流式聊天补全

    Args:
        messages: 消息列表，格式 [{"role": "user", "content": "..."}, ...]
        model: 模型名称
        temperature: 温度
        max_tokens: 最大 token 数

    Returns:
        模型回复文本，失败返回 None
    """
    client = _get_deepseek_client()
    if not client:
        logger.warning("DeepSeek API Key 未配置")
        return None

    try:
        response = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"DeepSeek 调用失败: {e}")
        return None


async def chat_completion_stream(
    messages: List[dict],
    model: str = DEEPSEEK_CHAT_MODEL,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
) -> AsyncIterator[StreamChunk]:
    """
    流式聊天补全

    Yields:
        StreamChunk：type 为 "content"（模型正文）或 "error"（调用错误）。
        调用方可据此区分错误与正文，避免把错误信息当成模型回复展示给用户。
    """
    client = _get_deepseek_client()
    if not client:
        logger.warning("DeepSeek API Key 未配置")
        yield StreamChunk(type="error", content="DeepSeek API Key 未配置，请在设置中填写。")
        return

    try:
        stream = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        async for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                yield StreamChunk(type="content", content=content)
    except Exception as e:
        logger.error(f"DeepSeek 流式调用失败: {e}")
        yield StreamChunk(type="error", content=f"调用失败: {e}")
