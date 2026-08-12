"""知识库 TF-IDF 检索测试"""
import pytest
from app.core.knowledge.manager import KnowledgeManager, _tokenize


class TestTokenize:
    def test_chinese_bigram(self):
        tokens = _tokenize("小红书运营")
        assert "小红" in tokens
        assert "红书" in tokens
        assert "书运" in tokens
        assert "运营" in tokens

    def test_english_word(self):
        tokens = _tokenize("hello world")
        assert "hello" in tokens
        assert "world" in tokens

    def test_mixed(self):
        tokens = _tokenize("小红书 content creation")
        assert "小红" in tokens
        assert "content" in tokens

    def test_empty(self):
        assert _tokenize("") == []

    def test_single_char(self):
        tokens = _tokenize("好")
        assert "好" in tokens


class TestKnowledgeManager:
    """测试 KnowledgeManager 的检索逻辑（不依赖真实 vault 文件）"""

    def test_search_empty_query(self):
        km = KnowledgeManager()
        km._index = {"chunks": [], "df": {}, "doc_count": 0}
        assert km.search("") == []

    def test_search_no_chunks(self):
        km = KnowledgeManager()
        km._index = {"chunks": [], "df": {}, "doc_count": 0}
        assert km.search("测试") == []

    def test_build_context_empty(self):
        km = KnowledgeManager()
        km._index = {"chunks": [], "df": {}, "doc_count": 0}
        assert km.build_context("测试") == ""

    def test_get_stats_empty(self):
        km = KnowledgeManager()
        km._index = {"chunks": [], "df": {}, "doc_count": 0}
        stats = km.get_stats()
        assert stats["total_chunks"] == 0
        assert stats["total_files"] == 0
