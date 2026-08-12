from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

Base = declarative_base()


def get_engine():
    """获取数据库引擎"""
    # 确保数据库目录存在
    db_url = settings.DATABASE_URL
    if db_url.startswith("sqlite"):
        db_path = Path(settings.BASE_DIR / "data" / "db")
        db_path.mkdir(parents=True, exist_ok=True)

    return create_engine(
        db_url,
        connect_args={"check_same_thread": False} if db_url.startswith("sqlite") else {},
        echo=settings.DEBUG
    )


engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库"""
    from app.models import chat, content, ads, reports, config

    Base.metadata.create_all(bind=engine)
    logger.info("数据库表初始化完成")
