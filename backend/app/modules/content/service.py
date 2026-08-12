"""
内容创作服务
"""
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.content import ContentHistory
from app.modules.content.generator import ContentGenerator
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ContentService:
    """内容创作服务"""

    def __init__(self, db: Session):
        self.db = db
        self.generator = ContentGenerator()

    async def generate_content(
        self,
        platform: str,
        content_type: str,
        topic: str,
        use_knowledge: bool = False,
    ) -> tuple[Optional[str], Optional[list[str]], Optional[str]]:
        """
        生成内容并保存到数据库

        Args:
            platform: 平台 (xiaohongshu/douyin)
            content_type: 内容类型 (idea/title/caption/script)
            topic: 主题
            use_knowledge: 是否使用知识库

        Returns:
            (生成的内容, 变体列表, 内容记录ID)
        """
        logger.info(f"生成内容: {platform}/{content_type}")

        # 调用生成器
        content, variants = await self.generator.generate(
            platform=platform,
            content_type=content_type,
            topic=topic,
            use_knowledge=use_knowledge,
        )

        if not content:
            return None, None, None

        # 保存到数据库
        record = ContentHistory(
            platform=platform,
            content_type=content_type,
            input_prompt=topic,
            output_content=content,
            variants=variants,
            created_at=datetime.utcnow(),
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)

        logger.info(f"内容已保存: {record.id}")

        return content, variants, record.id

    def get_history(
        self,
        platform: Optional[str] = None,
        content_type: Optional[str] = None,
        limit: int = 20,
        offset: int = 0,
    ) -> List[ContentHistory]:
        """
        获取历史记录

        Args:
            platform: 平台过滤
            content_type: 内容类型过滤
            limit: 返回数量
            offset: 偏移

        Returns:
            历史记录列表
        """
        query = self.db.query(ContentHistory)

        if platform:
            query = query.filter(ContentHistory.platform == platform)
        if content_type:
            query = query.filter(ContentHistory.content_type == content_type)

        records = query.order_by(
            ContentHistory.created_at.desc()
        ).limit(limit).offset(offset).all()

        return records

    def get_record(self, record_id: str) -> Optional[ContentHistory]:
        """获取单条记录"""
        return self.db.query(ContentHistory).filter(
            ContentHistory.id == record_id
        ).first()

    def delete_record(self, record_id: str) -> bool:
        """删除记录"""
        record = self.get_record(record_id)
        if record:
            self.db.delete(record)
            self.db.commit()
            logger.info(f"删除记录: {record_id}")
            return True
        return False

    def rate_record(self, record_id: str, rating: int) -> Optional[ContentHistory]:
        """评分记录（rating 必须为 1-5）"""
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            raise ValueError("rating 必须为 1-5 的整数")
        record = self.get_record(record_id)
        if record:
            record.rating = rating
            self.db.commit()
            self.db.refresh(record)
            logger.info(f"记录评分: {record_id} = {rating}")
            return record
        return None
