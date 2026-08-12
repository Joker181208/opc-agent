"""
Skill 加载器：扫描 skills/ 目录，读取每个 skill 的 skill.yaml。
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import yaml

from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

# skills 目录：仓库根 skills/
SKILLS_DIR = settings.BASE_DIR.parent / "skills"


@dataclass
class Skill:
    """Skill 定义"""
    id: str
    name: str
    description: str
    version: str = "1.0.0"
    enabled: bool = True
    path: str = ""  # skill.yaml 的相对路径

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "enabled": self.enabled,
            "path": self.path,
        }


class SkillLoader:
    """Skill 加载器：扫描并加载所有 skill 定义"""

    def __init__(self):
        self._skills: Dict[str, Skill] = {}
        self._loaded = False

    def _load(self):
        """懒加载：扫描 skills 目录"""
        if self._loaded:
            return

        if not SKILLS_DIR.exists():
            logger.warning(f"skills 目录不存在: {SKILLS_DIR}")
            self._loaded = True
            return

        for item in SKILLS_DIR.iterdir():
            if not item.is_dir():
                continue
            yaml_path = item / "skill.yaml"
            if not yaml_path.exists():
                continue

            try:
                with open(yaml_path, encoding="utf-8") as f:
                    data = yaml.safe_load(f) or {}
                skill = Skill(
                    id=data.get("id", item.name),
                    name=data.get("name", item.name),
                    description=data.get("description", ""),
                    version=data.get("version", "1.0.0"),
                    enabled=data.get("enabled", True),
                    path=str(yaml_path.relative_to(SKILLS_DIR)).replace("\\", "/"),
                )
                self._skills[skill.id] = skill
            except Exception as e:
                logger.error(f"加载 skill 失败 {item.name}: {e}")

        logger.info(f"已加载 {len(self._skills)} 个 Skill: {list(self._skills.keys())}")
        self._loaded = True

    def list_skills(self) -> List[Skill]:
        """列出所有 skill"""
        self._load()
        return list(self._skills.values())

    def get_skill(self, skill_id: str) -> Optional[Skill]:
        """获取单个 skill"""
        self._load()
        return self._skills.get(skill_id)


# 全局单例
skill_loader = SkillLoader()
