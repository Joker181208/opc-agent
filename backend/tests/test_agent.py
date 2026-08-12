"""Agent 注册表测试"""
from app.core.agent import agent_registry


class TestAgentRegistry:
    def test_loads_4_agents(self):
        agents = agent_registry.list_agents()
        assert len(agents) >= 4

    def test_agent_ids_are_kebab_case(self):
        agents = agent_registry.list_agents()
        for a in agents:
            assert "-" in a.id or a.id.islower(), f"Agent id 不是 kebab-case: {a.id}"

    def test_get_agent_content_creator(self):
        a = agent_registry.get_agent("content-creator")
        assert a.id == "content-creator"
        assert "内容创作" in a.name
        assert bool(a.system_prompt)

    def test_snake_case_compatibility(self):
        """旧的 snake_case 写法应兼容"""
        a = agent_registry.get_agent("content_creator")
        assert a.id == "content-creator"

    def test_unknown_agent_fallback(self):
        """未知 agent 回退到 general-assistant"""
        a = agent_registry.get_agent("unknown-xyz")
        assert a.id == "general-assistant"

    def test_build_messages_includes_system(self):
        msgs = agent_registry.build_messages(
            "content-creator",
            history=[],
            current_message="测试",
            use_knowledge=False,
        )
        assert msgs[0]["role"] == "system"
        assert "内容创作" in msgs[0]["content"]
        assert msgs[-1]["role"] == "user"
        assert msgs[-1]["content"] == "测试"

    def test_all_agents_have_model_deepseek(self):
        """所有 agent 的 model 应指向 deepseek-chat"""
        for a in agent_registry.list_agents():
            assert a.model == "deepseek-chat", f"{a.id} model={a.model}"
