"""内容创作模板 + 变体解析测试"""
import pytest
from app.modules.content.templates import get_prompt, PROMPT_TEMPLATES
from app.modules.content.generator import ContentGenerator, _LIST_PREFIX_RE


class TestTemplates:
    def test_all_8_combinations_exist(self):
        """8 种平台×类型组合全部有模板"""
        combos = [
            ("xiaohongshu", "idea"), ("xiaohongshu", "title"),
            ("xiaohongshu", "caption"), ("xiaohongshu", "script"),
            ("douyin", "idea"), ("douyin", "title"),
            ("douyin", "caption"), ("douyin", "script"),
        ]
        for platform, content_type in combos:
            key = f"{platform}_{content_type}"
            assert key in PROMPT_TEMPLATES, f"缺少模板: {key}"

    def test_get_prompt_fills_topic(self):
        prompt = get_prompt("xiaohongshu", "title", "测试主题")
        assert "测试主题" in prompt

    def test_get_prompt_invalid_raises(self):
        with pytest.raises(ValueError):
            get_prompt("invalid", "invalid", "topic")


class TestParseVariants:
    def setup_method(self):
        self.gen = ContentGenerator()

    def test_dot_number(self):
        result = self.gen._parse_variants("1. 第一条\n2. 第二条")
        assert result == ["第一条", "第二条"]

    def test_chinese_number(self):
        result = self.gen._parse_variants("1、第一条\n2、第二条")
        assert result == ["第一条", "第二条"]

    def test_paren_number(self):
        result = self.gen._parse_variants("1) 第一条\n2) 第二条")
        assert result == ["第一条", "第二条"]

    def test_chinese_paren(self):
        result = self.gen._parse_variants("（1）第一条\n（2）第二条")
        assert result == ["第一条", "第二条"]

    def test_bullet(self):
        result = self.gen._parse_variants("- 第一条\n* 第二条\n• 第三条")
        assert result == ["第一条", "第二条", "第三条"]

    def test_no_mangle_decimal(self):
        """含小数点的标题不应被误切"""
        result = self.gen._parse_variants("这个标题含 3.5 小数")
        assert result == ["这个标题含 3.5 小数"]

    def test_no_mangle_abbreviation(self):
        """Dr. 等缩写不应被误切"""
        result = self.gen._parse_variants("Dr. Wong 的建议")
        assert result == ["Dr. Wong 的建议"]

    def test_empty(self):
        assert self.gen._parse_variants("") == []

    def test_whitespace_only(self):
        assert self.gen._parse_variants("   \n  \n  ") == []
