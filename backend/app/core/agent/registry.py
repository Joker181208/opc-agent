"""
Agent 注册表：加载 agents.yaml 角色定义，注入 systemPrompt 与工具上下文。
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

import yaml

from app.config import settings
from app.core.knowledge import knowledge_manager
from app.utils.logger import get_logger

logger = get_logger(__name__)

# agents.yaml 位置：仓库根 config/agents.yaml
AGENTS_YAML_PATH = settings.BASE_DIR.parent / "config" / "agents.yaml"

# 默认 agent（当前端传入的 agentRole 不在 agents.yaml 时回退使用）
DEFAULT_AGENT_ID = "general-assistant"


@dataclass
class Agent:
    """Agent 角色定义"""
    id: str
    name: str
    description: str
    system_prompt: str
    model: str = "deepseek-chat"
    tools: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "model": self.model,
            "tools": self.tools,
            "hasSystemPrompt": bool(self.system_prompt),
        }


class AgentRegistry:
    """Agent 注册表：从 agents.yaml 加载角色定义"""

    def __init__(self):
        self._agents: Dict[str, Agent] = {}
        self._loaded = False

    def _load(self):
        """懒加载 agents.yaml"""
        if self._loaded:
            return

        if not AGENTS_YAML_PATH.exists():
            logger.warning(f"agents.yaml 不存在: {AGENTS_YAML_PATH}")
            self._loaded = True
            return

        try:
            with open(AGENTS_YAML_PATH, encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
            agents_data = data.get("agents", {})

            for agent_id, cfg in agents_data.items():
                self._agents[agent_id] = Agent(
                    id=agent_id,
                    name=cfg.get("name", agent_id),
                    description=cfg.get("description", ""),
                    system_prompt=cfg.get("systemPrompt", "").strip(),
                    model=cfg.get("model", "deepseek-chat"),
                    tools=cfg.get("tools", []) or [],
                )

            logger.info(f"已加载 {len(self._agents)} 个 Agent: {list(self._agents.keys())}")
        except Exception as e:
            logger.error(f"加载 agents.yaml 失败: {e}")

        self._loaded = True

    def get_agent(self, agent_id: str) -> Agent:
        """获取 agent，不存在则回退到 general-assistant"""
        self._load()
        agent = self._agents.get(agent_id)
        if agent is None:
            # 兼容旧的 snake_case 写法（content_creator 等）
            agent = self._agents.get(agent_id.replace("_", "-"))
        if agent is None:
            agent = self._agents.get(DEFAULT_AGENT_ID)
        if agent is None:
            # agents.yaml 完全没加载成功时的最终兜底
            return Agent(
                id=agent_id or DEFAULT_AGENT_ID,
                name="通用助手",
                description="",
                system_prompt="你是新媒体运营 OPC 智能体的助手。",
            )
        return agent

    def list_agents(self) -> List[Agent]:
        """列出所有 agent"""
        self._load()
        return list(self._agents.values())

    def build_messages(
        self,
        agent_id: str,
        history: List[dict],
        current_message: str,
        use_knowledge: bool = False,
    ) -> List[dict]:
        """
        构建 LLM messages：system + 历史 + (知识库上下文) + 当前消息。

        Args:
            agent_id: Agent 角色标识
            history: 历史 user/assistant 消息列表 [{"role","content"}, ...]
            current_message: 当前用户消息
            use_knowledge: 是否注入知识库检索结果

        Returns:
            OpenAI/DeepSeek 兼容的 messages 列表
        """
        agent = self.get_agent(agent_id)
        messages: List[dict] = []

        # 1. system prompt
        system_content = agent.system_prompt
        if not system_content:
            system_content = f"你是{agent.name}。"

        # 2. 知识库检索注入
        if use_knowledge and "knowledge-retrieval" in agent.tools:
            context = knowledge_manager.build_context(current_message, limit=3)
            if context:
                system_content += (
                    "\n\n以下是从知识库检索到的参考资料，请结合这些资料回答用户问题：\n\n"
                    + context
                )
                logger.info(f"Agent[{agent.id}] 注入知识库上下文 ({len(context)} 字符)")

        messages.append({"role": "system", "content": system_content})

        # 3. 历史对话
        for msg in history:
            messages.append(msg)

        # 4. 当前消息（若历史末条已是当前消息则不重复）
        if not messages or messages[-1].get("content") != current_message:
            messages.append({"role": "user", "content": current_message})

        return messages


# 全局单例
agent_registry = AgentRegistry()
