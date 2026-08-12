"""
内容生成器
"""
import re
from typing import Optional
from app.core.llm import chat_completion
from app.core.knowledge import knowledge_manager
from app.modules.content.templates import get_prompt
from app.utils.logger import get_logger

logger = get_logger(__name__)

# 匹配列表项前缀：数字编号(1. 1、 1) （1）) 或无序列表符号(- * •)
# 仅在行首匹配，避免误切标题内部的标点（如 "Dr." 或小数）
_LIST_PREFIX_RE = re.compile(
    r'^\s*(?:'
    r'\d+[.、)]'           # 1. / 1、 / 1)
    r'|[（(]\d+[）)]'       # （1） / (1)
    r'|[-*•]'              # - / * / •
    r')\s*'
)


class ContentGenerator:
    """内容生成器"""

    async def generate(
        self,
        platform: str,
        content_type: str,
        topic: str,
        use_knowledge: bool = False,
    ) -> tuple[Optional[str], Optional[list[str]]]:
        """
        生成内容

        Args:
            platform: 平台 (xiaohongshu/douyin)
            content_type: 内容类型 (idea/title/caption/script)
            topic: 主题
            use_knowledge: 是否使用知识库

        Returns:
            (生成的内容, 可选的变体列表)
        """
        logger.info(f"生成内容: {platform}/{content_type}")

        try:
            # 获取 Prompt
            prompt = get_prompt(platform, content_type, topic)

            # 知识库检索：若启用，注入相关参考资料
            if use_knowledge:
                context = knowledge_manager.build_context(topic, limit=3)
                if context:
                    prompt = (
                        "以下是从知识库检索到的参考资料，请结合这些资料创作：\n\n"
                        + context
                        + "\n\n---\n\n"
                        + prompt
                    )
                    logger.info(f"内容生成注入知识库上下文 ({len(context)} 字符)")

            # 调用 LLM
            content = await chat_completion([
                {"role": "user", "content": prompt}
            ])

            if content:
                logger.info("内容生成成功")

                # 对于 idea/title，返回变体
                variants = None
                if content_type in ["idea", "title"]:
                    variants = self._parse_variants(content)

                return content, variants

            return None, None

        except Exception as e:
            logger.error(f"内容生成失败: {e}")
            return None, None

    def _parse_variants(self, content: str) -> list[str]:
        """
        解析变体列表

        支持的前缀格式：
            1. / 1、 / 1)    数字编号
            （1） / (1)       括号编号
            - / * / •         无序列表符号

        Args:
            content: 生成的内容

        Returns:
            变体列表（已去除前缀）
        """
        lines = [line.strip() for line in content.split("\n") if line.strip()]
        variants = []

        for line in lines:
            # 用正则去除行首的列表前缀，保留正文
            clean_line = _LIST_PREFIX_RE.sub('', line).strip()
            if clean_line:
                variants.append(clean_line)

        return variants
