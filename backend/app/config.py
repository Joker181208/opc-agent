"""
应用配置
"""
import os
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings
from dotenv import load_dotenv


# 加载 .env 文件
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path)


class Settings(BaseSettings):
    """
    应用配置
    """
    # 服务配置
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    DEBUG: bool = True

    # 数据库
    DATABASE_URL: str = "sqlite:///./data/db/opc_agent.db"

    # API Keys
    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    DEEPSEEK_API_KEY: str = ""

    # 知识库
    OBSIDIAN_VAULT_PATH: str = "./vault"
    CHROMA_PERSIST_PATH: str = "./data/chroma"

    # 文件存储
    UPLOAD_DIR: str = "./data/uploads"
    EXPORT_DIR: str = "./data/exports"
    MAX_UPLOAD_SIZE: int = 52428800  # 50MB

    # CORS
    CORS_ORIGINS_STR: str = "http://localhost:5173,http://localhost:3000"

    @property
    def CORS_ORIGINS(self) -> List[str]:
        """
        获取 CORS 源列表
        """
        return [origin.strip() for origin in self.CORS_ORIGINS_STR.split(",")]

    @property
    def BASE_DIR(self) -> Path:
        """
        获取项目根目录
        """
        return Path(__file__).parent.parent

    def resolve_path(self, path: str) -> Path:
        """
        解析相对路径为绝对路径
        """
        path_obj = Path(path)
        if path_obj.is_absolute():
            return path_obj
        return self.BASE_DIR / path_obj

    def ensure_dirs(self):
        """
        确保必要的目录存在
        """
        dirs = [
            self.resolve_path(self.UPLOAD_DIR),
            self.resolve_path(self.EXPORT_DIR),
            self.resolve_path(self.CHROMA_PERSIST_PATH),
            self.resolve_path(self.DATABASE_URL.replace("sqlite:///", "").replace("sqlite://", "")).parent,
        ]
        for d in dirs:
            d.mkdir(parents=True, exist_ok=True)

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


# 全局配置实例
settings = Settings()
