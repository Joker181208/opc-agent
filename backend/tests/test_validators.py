"""validators 测试"""
from app.utils.validators import (
    validate_api_key,
    validate_vault_path,
    validate_file_extension,
    sanitize_filename,
    is_valid_date,
)


class TestValidateApiKey:
    def test_anthropic_valid(self):
        assert validate_api_key("sk-ant-test123456789012345", "anthropic") is True

    def test_anthropic_no_prefix(self):
        assert validate_api_key("test12345678901234567890", "anthropic") is False

    def test_anthropic_short(self):
        assert validate_api_key("sk-ant-short", "anthropic") is False

    def test_openai_valid(self):
        assert validate_api_key("sk-test123456789012345", "openai") is True

    def test_deepseek_valid(self):
        assert validate_api_key("sk-test123456789012345", "deepseek") is True

    def test_empty(self):
        assert validate_api_key("", "anthropic") is False
        assert validate_api_key(None, "anthropic") is False


class TestSanitizeFilename:
    def test_removes_path_separators(self):
        assert "/" not in sanitize_filename("../../etc/passwd")
        assert "\\" not in sanitize_filename("..\\..\\secret")

    def test_truncates(self):
        assert len(sanitize_filename("a" * 300)) == 200

    def test_keeps_normal(self):
        assert sanitize_filename("data.csv") == "data.csv"


class TestIsValidDate:
    def test_valid(self):
        assert is_valid_date("2026-08-12") is True

    def test_invalid_format(self):
        assert is_valid_date("2026/08/12") is False

    def test_invalid_date(self):
        assert is_valid_date("2026-13-45") is False

    def test_empty(self):
        assert is_valid_date("") is False


class TestValidateFileExtension:
    def test_allowed(self):
        assert validate_file_extension("data.csv", [".csv", ".xlsx"]) is True

    def test_not_allowed(self):
        assert validate_file_extension("data.pdf", [".csv", ".xlsx"]) is False

    def test_case_insensitive(self):
        assert validate_file_extension("data.CSV", [".csv"]) is True
