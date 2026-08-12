"""
Agent 编排模块：加载角色定义，注入 systemPrompt，挂载工具。
"""
from app.core.agent.registry import AgentRegistry, agent_registry, Agent

__all__ = ["AgentRegistry", "agent_registry", "Agent"]
